from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class LoginIn(BaseModel):
    username: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class PatientIn(BaseModel):
    full_name: str = Field(min_length=1, max_length=128)
    dob: date
    sex: str = Field(pattern="^[MF]$")


class PatientOut(PatientIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class AppointmentIn(BaseModel):
    patient_id: int
    start_at: datetime
    reason: str = ""


class AppointmentOut(AppointmentIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str


class MeasurementIn(BaseModel):
    source: str = Field(pattern="^(lab|wearable|genetic|epigenetic)$")
    marker: str
    value: float
    unit: str = ""
    taken_at: datetime


class MeasurementOut(MeasurementIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    patient_id: int


class ReportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    patient_id: int
    created_at: datetime
    content: dict
    summary: str
