import mysql.connector
from fastapi import APIRouter, Depends, HTTPException, status
from datetime import date, datetime, timedelta

from app.core.deps import require_role
from app.db.connection import get_db
from app.schemas.appointment import AppointmentCreate, AppointmentListOut, AppointmentOut
from app.services.appointments import find_slot_end, is_slot_taken, lock_doctor

router = APIRouter(prefix="/appointments", tags=["Appointments"])


@router.post("", response_model=AppointmentOut, status_code=status.HTTP_201_CREATED)
def create_appointment(
    data: AppointmentCreate,
    current_user: dict = Depends(require_role("admin", "reception")),
    connection=Depends(get_db),
):
    try:
        if data.slot_start.replace(tzinfo=None) < datetime.now():
            raise HTTPException(status_code=400, detail="Cannot book a time that has already passed")
        
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT patient_id FROM patients WHERE patient_id = %s AND clinic_id = %s",
            (data.patient_id, current_user["clinic_id"]),
        )
        if cursor.fetchone() is None:
            raise HTTPException(status_code=404, detail="Patient not found")

        if not lock_doctor(cursor, data.doctor_id, current_user["clinic_id"]):
            raise HTTPException(status_code=404, detail="Doctor not found")

        slot_end = find_slot_end(cursor, data.doctor_id, data.slot_start)
        if slot_end is None:
            raise HTTPException(status_code=400, detail="Not a valid slot for this doctor")

        if is_slot_taken(cursor, data.doctor_id, data.slot_start):
            raise HTTPException(status_code=409, detail="Slot already booked")

        cursor.execute(
            "INSERT INTO appointments "
            "(clinic_id, patient_id, doctor_id, slot_start, slot_end, reason, created_by) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (
                current_user["clinic_id"],
                data.patient_id,
                data.doctor_id,
                data.slot_start,
                slot_end,
                data.reason,
                current_user["user_id"],
            ),
        )
        new_id = cursor.lastrowid
        connection.commit()

        cursor.execute("SELECT * FROM appointments WHERE appointment_id = %s", (new_id,))
        appointment = cursor.fetchone()
        cursor.close()
    except HTTPException:
        connection.rollback()
        raise
    except mysql.connector.Error:
        connection.rollback()
        raise HTTPException(status_code=503, detail="Could not book appointment")

    return appointment


@router.patch("/{appointment_id}/cancel", response_model=AppointmentOut)
def cancel_appointment(
    appointment_id: int,
    current_user: dict = Depends(require_role("admin", "reception")),
    connection=Depends(get_db),
):
    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM appointments "
            "WHERE appointment_id = %s AND clinic_id = %s FOR UPDATE",
            (appointment_id, current_user["clinic_id"]),
        )
        appointment = cursor.fetchone()

        if appointment is None:
            raise HTTPException(status_code=404, detail="Appointment not found")
        if appointment["status"] != "Booked":
            raise HTTPException(
                status_code=409,
                detail=f"Cannot cancel an appointment that is {appointment['status']}",
            )
        cursor.execute(
            "UPDATE appointments SET status = 'Cancelled' WHERE appointment_id = %s",
            (appointment_id,),
        )
        connection.commit()

        cursor.execute(
            "SELECT * FROM appointments WHERE appointment_id = %s",
            (appointment_id,),
        )
        appointment = cursor.fetchone()
        cursor.close()
    except HTTPException:
        connection.rollback()
        raise
    except mysql.connector.Error:
        connection.rollback()
        raise HTTPException(status_code=503, detail="Could not cancel appointment")

    return appointment


@router.get("", response_model=list[AppointmentListOut])
def list_appointments(
    day: date,
    doctor_id: int | None = None,
    current_user: dict = Depends(require_role("admin", "reception", "doctor")),
    connection=Depends(get_db),
):
    day_start = datetime.combine(day, datetime.min.time())
    day_end = day_start + timedelta(days=1)

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT a.appointment_id, a.patient_id, p.full_name AS patient_name, "
            "a.doctor_id, d.department_id, u.full_name AS doctor_name, "
            "a.slot_start, a.slot_end, a.status, a.reason "
            "FROM appointments a "
            "JOIN patients p ON p.patient_id = a.patient_id "
            "JOIN doctors d ON d.doctor_id = a.doctor_id "
            "JOIN users u ON u.user_id = d.user_id "
            "WHERE a.clinic_id = %s AND a.slot_start >= %s AND a.slot_start < %s "
            "AND (%s IS NULL OR a.doctor_id=%s)"
            "ORDER BY a.slot_start",
            (current_user["clinic_id"], day_start, day_end, doctor_id, doctor_id),
        )
        appointments = cursor.fetchall()
        cursor.close()
    except mysql.connector.Error:
        raise HTTPException(status_code=503, detail="Could not fetch appointments")

    return appointments


@router.patch("/{appointment_id}/check-in", response_model=AppointmentOut)
def check_in_appointment(
    appointment_id: int,
    current_user: dict = Depends(require_role("admin", "reception")),
    connection=Depends(get_db),
):
    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM appointments "
            "WHERE appointment_id = %s AND clinic_id = %s FOR UPDATE",
            (appointment_id, current_user["clinic_id"]),
        )
        appointment = cursor.fetchone()

        if appointment is None:
            raise HTTPException(status_code=404, detail="Appointment not found")

        if appointment["status"] != "Booked":
            raise HTTPException(
                status_code=409,
                detail=f"Cannot check in an appointment that is {appointment['status']}",
            )

        cursor.execute(
            "UPDATE appointments SET status = 'CheckedIn' WHERE appointment_id = %s",
            (appointment_id,),
        )
        connection.commit()

        cursor.execute(
            "SELECT * FROM appointments WHERE appointment_id = %s",
            (appointment_id,),
        )
        appointment = cursor.fetchone()
        cursor.close()
    except HTTPException:
        connection.rollback()
        raise
    except mysql.connector.Error:
        connection.rollback()
        raise HTTPException(status_code=503, detail="Could not check in appointment")

    return appointment