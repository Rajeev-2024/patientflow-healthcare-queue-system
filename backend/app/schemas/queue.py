from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class TokenCreate(BaseModel):
    patient_id: int
    department_id: int
    appointment_id: int | None = None
    priority: Literal["Normal", "Senior", "Emergency"] = "Normal"


class TokenOut(BaseModel):
    token_id: int
    queue_id: int
    patient_id: int
    appointment_id: int | None = None
    doctor_id: int | None = None
    token_number: int
    priority: str
    status: str
    joined_at: datetime

class QueueItemOut(BaseModel):
    token_id: int
    token_number: int
    patient_name: str
    priority: str
    status: str
    joined_at: datetime

class MyTokenOut(BaseModel):
    token_number: int
    status: str
    priority: str
    people_ahead: int
    doctor_name: str | None = None
    room_name: str | None = None