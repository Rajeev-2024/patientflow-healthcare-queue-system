from datetime import date

import mysql.connector
from fastapi import APIRouter, Depends, HTTPException, status
from app.websockets.manager import manager
from app.core.deps import require_role
from app.db.connection import get_db
from app.schemas.queue import QueueItemOut, TokenCreate, TokenOut
from app.services.appointments import lock_doctor
from app.services.queue import (
    doctor_is_busy,
    find_next_waiting_token,
    get_doctor_by_user,
    get_or_create_queue,
    log_token_event,
    next_token_number,
)

router = APIRouter(prefix="/queue", tags=["Queue"])


@router.post("/tokens", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def generate_token(
    data: TokenCreate,
    current_user: dict = Depends(require_role("admin", "reception")),
    connection=Depends(get_db),
):
    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT patient_id FROM patients WHERE patient_id = %s AND clinic_id = %s",
            (data.patient_id, current_user["clinic_id"]),
        )
        if cursor.fetchone() is None:
            raise HTTPException(status_code=404, detail="Patient not found")

        cursor.execute(
            "SELECT department_id FROM departments "
            "WHERE department_id = %s AND clinic_id = %s AND is_active = TRUE",
            (data.department_id, current_user["clinic_id"]),
        )
        if cursor.fetchone() is None:
            raise HTTPException(status_code=404, detail="Department not found")

        if data.appointment_id is not None:
            cursor.execute(
                "SELECT a.status, a.patient_id, a.slot_start, d.department_id "
                "FROM appointments a "
                "JOIN doctors d ON d.doctor_id = a.doctor_id "
                "WHERE a.appointment_id = %s AND a.clinic_id = %s FOR UPDATE",
                (data.appointment_id, current_user["clinic_id"]),
            )
            appointment = cursor.fetchone()

            if appointment is None:
                raise HTTPException(status_code=404, detail="Appointment not found")
            if appointment["patient_id"] != data.patient_id:
                raise HTTPException(status_code=400, detail="Appointment belongs to a different patient")
            if appointment["department_id"] != data.department_id:
                raise HTTPException(status_code=400, detail="Appointment is for a different department")
            if appointment["status"] != "CheckedIn":
                raise HTTPException(status_code=409, detail="Appointment must be checked in first")
            if appointment["slot_start"].date() != date.today():
                raise HTTPException(status_code=400, detail="Appointment is not for today")

            cursor.execute(
                "SELECT token_id FROM tokens WHERE appointment_id = %s",
                (data.appointment_id,),
            )
            if cursor.fetchone() is not None:
                raise HTTPException(status_code=409, detail="Appointment already has a token")

        queue = get_or_create_queue(cursor, data.department_id, date.today())
        if queue["status"] != "Active":
            raise HTTPException(status_code=409, detail="Queue is not active")

        cursor.execute(
            "SELECT token_id FROM tokens "
            "WHERE queue_id = %s AND patient_id = %s "
            "AND status IN ('Waiting', 'Called', 'Serving') "
            "LIMIT 1 FOR UPDATE",
            (queue["queue_id"], data.patient_id),
        )
        if cursor.fetchone() is not None:
            raise HTTPException(status_code=409, detail="Patient already has an active token")

        token_number = next_token_number(cursor, queue["queue_id"])

        cursor.execute(
            "INSERT INTO tokens (queue_id, patient_id, appointment_id, token_number, priority) "
            "VALUES (%s, %s, %s, %s, %s)",
            (queue["queue_id"], data.patient_id, data.appointment_id, token_number, data.priority),
        )
        new_id = cursor.lastrowid

        log_token_event(cursor, new_id, current_user["user_id"], None, "Waiting", "Token generated")
        connection.commit()
        manager.notify()

        cursor.execute("SELECT * FROM tokens WHERE token_id = %s", (new_id,))
        token = cursor.fetchone()
        cursor.close()
    except HTTPException:
        connection.rollback()
        raise
    except mysql.connector.Error:
        connection.rollback()
        raise HTTPException(status_code=503, detail="Could not generate token")

    return token

@router.post("/call-next", response_model=TokenOut)
def call_next(
    current_user: dict = Depends(require_role("doctor")),
    connection=Depends(get_db),
):
    try:
        cursor = connection.cursor(dictionary=True)

        doctor = get_doctor_by_user(cursor, current_user["user_id"])
        if doctor is None:
            raise HTTPException(status_code=404, detail="Doctor profile not found")

        lock_doctor(cursor, doctor["doctor_id"], current_user["clinic_id"])

        if doctor_is_busy(cursor, doctor["doctor_id"]):
            raise HTTPException(status_code=409, detail="Finish the current patient first")

        cursor.execute(
            "SELECT queue_id, status FROM queues "
            "WHERE department_id = %s AND queue_date = %s",
            (doctor["department_id"], date.today()),
        )
        queue = cursor.fetchone()
        if queue is None or queue["status"] != "Active":
            raise HTTPException(status_code=404, detail="No active queue today")

        token = find_next_waiting_token(cursor, queue["queue_id"], doctor["doctor_id"])
        if token is None:
            raise HTTPException(status_code=404, detail="No patients are waiting")

        cursor.execute(
            "UPDATE tokens SET status = 'Called', doctor_id = %s, called_at = NOW() "
            "WHERE token_id = %s AND status = 'Waiting'",
            (doctor["doctor_id"], token["token_id"]),
        )
        if cursor.rowcount != 1:
            raise HTTPException(status_code=409, detail="That token was just taken, try again")

        log_token_event(
            cursor, token["token_id"], current_user["user_id"],
            "Waiting", "Called", "Called by doctor",
        )
        connection.commit()
        manager.notify()

        cursor.execute("SELECT * FROM tokens WHERE token_id = %s", (token["token_id"],))
        called = cursor.fetchone()
        cursor.close()
    except HTTPException:
        connection.rollback()
        raise
    except mysql.connector.Error as error:
        connection.rollback()
        print("CALL-NEXT ERROR:", error, flush=True)
        raise HTTPException(status_code=503, detail="Could not call next patient")

    return called



@router.post("/{token_id}/start", response_model=TokenOut)
def start_serving(
    token_id: int,
    current_user: dict = Depends(require_role("doctor")),
    connection=Depends(get_db),
):
    try:
        cursor = connection.cursor(dictionary=True)

        doctor = get_doctor_by_user(cursor, current_user["user_id"])
        if doctor is None:
            raise HTTPException(status_code=404, detail="Doctor profile not found")

        cursor.execute(
            "SELECT token_id, status FROM tokens "
            "WHERE token_id = %s AND doctor_id = %s FOR UPDATE",
            (token_id, doctor["doctor_id"]),
        )
        token = cursor.fetchone()
        if token is None:
            raise HTTPException(status_code=404, detail="Token not found for this doctor")
        if token["status"] != "Called":
            raise HTTPException(
                status_code=409,
                detail=f"Token is {token['status']}, only a Called token can be started",
            )

        cursor.execute(
            "UPDATE tokens SET status = 'Serving', serving_at = NOW() "
            "WHERE token_id = %s AND status = 'Called'",
            (token_id,),
        )
        if cursor.rowcount != 1:
            raise HTTPException(status_code=409, detail="Token status just changed, try again")

        log_token_event(
            cursor, token_id, current_user["user_id"],
            "Called", "Serving", "Doctor started the visit",
        )
        connection.commit()
        manager.notify()

        cursor.execute("SELECT * FROM tokens WHERE token_id = %s", (token_id,))
        serving = cursor.fetchone()
        cursor.close()
    except HTTPException:
        connection.rollback()
        raise
    except mysql.connector.Error:
        connection.rollback()
        raise HTTPException(status_code=503, detail="Could not start the visit")

    return serving

@router.post("/{token_id}/complete", response_model=TokenOut)
def complete_visit(
    token_id: int,
    current_user: dict = Depends(require_role("doctor")),
    connection=Depends(get_db),
):
    try:
        cursor = connection.cursor(dictionary=True)

        doctor = get_doctor_by_user(cursor, current_user["user_id"])
        if doctor is None:
            raise HTTPException(status_code=404, detail="Doctor profile not found")

        cursor.execute(
            "SELECT token_id, status, appointment_id FROM tokens "
            "WHERE token_id = %s AND doctor_id = %s FOR UPDATE",
            (token_id, doctor["doctor_id"]),
        )
        token = cursor.fetchone()
        if token is None:
            raise HTTPException(status_code=404, detail="Token not found for this doctor")
        if token["status"] != "Serving":
            raise HTTPException(
                status_code=409,
                detail=f"Token is {token['status']}, only a Serving token can be completed",
            )

        cursor.execute(
            "UPDATE tokens SET status = 'Completed', completed_at = NOW() "
            "WHERE token_id = %s AND status = 'Serving'",
            (token_id,),
        )
        if cursor.rowcount != 1:
            raise HTTPException(status_code=409, detail="Token status just changed, try again")

        if token["appointment_id"] is not None:
            cursor.execute(
                "UPDATE appointments SET status = 'Completed' WHERE appointment_id = %s",
                (token["appointment_id"],),
            )

        log_token_event(
            cursor, token_id, current_user["user_id"],
            "Serving", "Completed", "Doctor finished the visit",
        )
        connection.commit()
        manager.notify()

        cursor.execute("SELECT * FROM tokens WHERE token_id = %s", (token_id,))
        done = cursor.fetchone()
        cursor.close()
    except HTTPException:
        connection.rollback()
        raise
    except mysql.connector.Error:
        connection.rollback()
        raise HTTPException(status_code=503, detail="Could not complete the visit")

    return done


@router.post("/{token_id}/skip", response_model=TokenOut)
def skip_token(
    token_id: int,
    current_user: dict = Depends(require_role("doctor")),
    connection=Depends(get_db),
):
    try:
        cursor = connection.cursor(dictionary=True)

        doctor = get_doctor_by_user(cursor, current_user["user_id"])
        if doctor is None:
            raise HTTPException(status_code=404, detail="Doctor profile not found")

        cursor.execute(
            "SELECT token_id, status FROM tokens "
            "WHERE token_id = %s AND doctor_id = %s FOR UPDATE",
            (token_id, doctor["doctor_id"]),
        )
        token = cursor.fetchone()
        if token is None:
            raise HTTPException(status_code=404, detail="Token not found for this doctor")
        if token["status"] != "Called":
            raise HTTPException(
                status_code=409,
                detail=f"Token is {token['status']}, only a Called token can be skipped",
            )

        cursor.execute(
            "UPDATE tokens SET status = 'Skipped' "
            "WHERE token_id = %s AND status = 'Called'",
            (token_id,),
        )
        if cursor.rowcount != 1:
            raise HTTPException(status_code=409, detail="Token status just changed, try again")

        log_token_event(
            cursor, token_id, current_user["user_id"],
            "Called", "Skipped", "Patient did not come when called",
        )
        connection.commit()
        manager.notify()

        cursor.execute("SELECT * FROM tokens WHERE token_id = %s", (token_id,))
        skipped = cursor.fetchone()
        cursor.close()
    except HTTPException:
        connection.rollback()
        raise
    except mysql.connector.Error:
        connection.rollback()
        raise HTTPException(status_code=503, detail="Could not skip the token")

    return skipped


@router.get("/waiting", response_model=list[QueueItemOut])
def waiting_list(
    department_id: int | None=None,
    current_user: dict = Depends(require_role("admin", "reception", "doctor")),
    connection=Depends(get_db),
):
    try:
        cursor = connection.cursor(dictionary=True)
        if department_id is None:
            doctor = get_doctor_by_user(cursor, current_user["user_id"])
            if doctor is None:
                raise HTTPException(status_code=400, detail="department_id is required")
            department_id = doctor["department_id"]
        cursor.execute(
            "SELECT t.token_id, t.token_number, p.full_name AS patient_name, "
            "t.priority, t.status, t.joined_at "
            "FROM tokens t "
            "JOIN queues q ON q.queue_id = t.queue_id "
            "JOIN departments d ON d.department_id = q.department_id "
            "JOIN patients p ON p.patient_id = t.patient_id "
            "WHERE q.department_id = %s AND q.queue_date = %s AND d.clinic_id = %s "
            "AND t.status IN ('Serving', 'Called', 'Waiting') "
            "ORDER BY FIELD(t.status, 'Serving', 'Called', 'Waiting'), "
            "t.priority DESC, t.token_number ASC",
            (department_id, date.today(), current_user["clinic_id"]),
        )
        rows = cursor.fetchall()
        cursor.close()
    except mysql.connector.Error:
        raise HTTPException(status_code=503, detail="Could not load the queue")

    return rows