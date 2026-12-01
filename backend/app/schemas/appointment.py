from datetime import datetime

from pydantic import BaseModel


class AppointmentCreate(BaseModel):
    patient_id: int
    doctor_id: int
    slot_start: datetime
    reason: str | None = None

class AppointmentOut(BaseModel):
    appointment_id: int
    clinic_id: int
    patient_id: int
    doctor_id: int
    slot_start: datetime
    slot_end: datetime
    status: str
    reason: str | None = None
    created_at: datetime

class AppointmentListOut(BaseModel):
    appointment_id: int
    patient_id: int
    patient_name: str
    doctor_id: int
    department_id: int
    doctor_name: str
    slot_start: datetime
    slot_end: datetime
    status: str
    reason: str | None = None