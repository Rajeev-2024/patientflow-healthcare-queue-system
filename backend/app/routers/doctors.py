import mysql.connector
from fastapi import APIRouter, Depends, HTTPException

from datetime import date, datetime, timedelta
from app.core.deps import require_role
from app.db.connection import get_db
from app.schemas.doctor import DoctorOut, SlotOut
from app.services.appointments import generate_slots



router = APIRouter(prefix="/doctors", tags=["Doctors"])


@router.get("", response_model=list[DoctorOut])
def list_doctors(
    current_user: dict = Depends(require_role("admin", "reception", "doctor")),
    connection=Depends(get_db),
):
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT d.doctor_id, u.full_name, d.specialization, d.room_name, "
            "d.department_id, dep.name AS department_name "
            "FROM doctors d "
            "JOIN users u ON u.user_id = d.user_id "
            "JOIN departments dep ON dep.department_id = d.department_id "
            "WHERE u.clinic_id = %s AND d.is_active = TRUE "
            "ORDER BY u.full_name",
            (current_user["clinic_id"],),
        )
        doctors = cursor.fetchall()
        cursor.close()
    except mysql.connector.Error:
        raise HTTPException(status_code=503, detail="Could not fetch doctors")

    return doctors


@router.get("/{doctor_id}/slots", response_model=list[SlotOut])
def get_doctor_slots(
    doctor_id: int,
    day: date,
    current_user: dict = Depends(require_role("admin", "reception", "doctor")),
    connection=Depends(get_db),
):
    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT d.doctor_id FROM doctors d "
            "JOIN users u ON u.user_id = d.user_id "
            "WHERE d.doctor_id = %s AND u.clinic_id = %s AND d.is_active = TRUE",
            (doctor_id, current_user["clinic_id"]),
        )
        doctor = cursor.fetchone()
        if doctor is None:
            cursor.close()
            raise HTTPException(status_code=404, detail="Doctor not found")

        cursor.execute(
            "SELECT start_time, end_time, slot_minutes FROM doctor_schedules "
            "WHERE doctor_id = %s AND weekday = %s "
            "ORDER BY start_time",
            (doctor_id, day.weekday()),
        )
        schedules = cursor.fetchall()
        day_start = datetime.combine(day, datetime.min.time())
        day_end = day_start + timedelta(days=1)
        cursor.execute(
            "SELECT slot_start FROM appointments "
            "WHERE doctor_id = %s AND slot_start >= %s AND slot_start < %s "
            "AND status NOT IN ('Cancelled', 'NoShow')",
            (doctor_id, day_start, day_end),
        )
        booked = cursor.fetchall()
        booked_starts = {row["slot_start"] for row in booked}
        cursor.close()
    except mysql.connector.Error:
        raise HTTPException(status_code=503, detail="Could not fetch slots")

    all_slots = []
    for row in schedules:
        pairs = generate_slots(day, row["start_time"], row["end_time"], row["slot_minutes"])
        for slot_start, slot_end in pairs:
            if slot_start in booked_starts:
                continue
            all_slots.append({"slot_start": slot_start, "slot_end": slot_end})

    return all_slots