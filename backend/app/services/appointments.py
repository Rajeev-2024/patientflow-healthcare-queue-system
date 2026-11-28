from datetime import date, datetime, timedelta


def generate_slots(day: date, start_time: timedelta, end_time: timedelta, slot_minutes: int):
    midnight = datetime.combine(day, datetime.min.time())
    slot_start = midnight + start_time
    block_end = midnight + end_time
    step = timedelta(minutes=slot_minutes)

    slots = []
    while slot_start + step <= block_end:
        slots.append((slot_start, slot_start + step))
        slot_start = slot_start + step

    return slots


def find_slot_end(cursor, doctor_id: int, slot_start: datetime):
    cursor.execute(
        "SELECT start_time, end_time, slot_minutes FROM doctor_schedules "
        "WHERE doctor_id = %s AND weekday = %s",
        (doctor_id, slot_start.weekday()),
    )
    schedules = cursor.fetchall()

    for row in schedules:
        pairs = generate_slots(
            slot_start.date(), row["start_time"], row["end_time"], row["slot_minutes"]
        )
        for start, end in pairs:
            if start == slot_start:
                return end

    return None

def lock_doctor(cursor, doctor_id: int, clinic_id: int) -> bool:
    cursor.execute(
        "SELECT d.doctor_id FROM doctors d "
        "JOIN users u ON u.user_id = d.user_id "
        "WHERE d.doctor_id = %s AND u.clinic_id = %s AND d.is_active = TRUE",
        (doctor_id, clinic_id),
    )
    doctor = cursor.fetchone()
    if doctor is None:
        return False

    cursor.execute(
        "SELECT doctor_id FROM doctors WHERE doctor_id = %s FOR UPDATE",
        (doctor_id,),
    )
    cursor.fetchone()
    return True

def is_slot_taken(cursor, doctor_id: int, slot_start: datetime) -> bool:
    cursor.execute(
        "SELECT appointment_id FROM appointments "
        "WHERE doctor_id = %s AND slot_start = %s "
        "AND status NOT IN ('Cancelled', 'NoShow') "
        "LIMIT 1 FOR UPDATE",
        (doctor_id, slot_start),
    )
    return cursor.fetchone() is not None