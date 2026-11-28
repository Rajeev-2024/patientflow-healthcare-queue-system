import mysql.connector
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.deps import require_role
from app.db.connection import get_db
from app.schemas.appointment import AppointmentCreate, AppointmentOut
from app.services.appointments import find_slot_end, is_slot_taken, lock_doctor

router = APIRouter(prefix="/appointments", tags=["Appointments"])


@router.post("", response_model=AppointmentOut, status_code=status.HTTP_201_CREATED)
def create_appointment(
    data: AppointmentCreate,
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