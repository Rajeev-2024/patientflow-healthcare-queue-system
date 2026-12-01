from pydantic import BaseModel
from datetime import datetime

class DoctorOut(BaseModel):
    doctor_id: int
    department_id: int
    full_name: str
    specialization: str | None = None
    room_name: str | None = None
    department_name: str

class SlotOut(BaseModel):
    slot_start: datetime
    slot_end: datetime