from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel


class PatientCreate(BaseModel):
    full_name: str
    phone: str
    date_of_birth: date | None = None
    gender: Literal["Male", "Female", "Other"] | None = None
    address: str | None = None
    emergency_contact: str | None = None


class PatientOut(BaseModel):
    patient_id: int
    clinic_id: int
    full_name: str
    phone: str
    date_of_birth: date | None = None
    gender: str | None = None
    address: str | None = None
    emergency_contact: str | None = None
    created_at: datetime