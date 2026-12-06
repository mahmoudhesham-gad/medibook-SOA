from datetime import date, datetime, time, timedelta
from typing import Optional

from pydantic import BaseModel, ConfigDict, field_validator


class DoctorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    doctor_id: int
    name: str
    specialty: str
    consultation_fee: float
    room: Optional[str] = None

    @field_validator("consultation_fee", mode="before")
    @classmethod
    def _format_fee(cls, value):
        return round(float(value), 2)


class SlotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slot_id: int
    doctor_id: int
    slot_date: str
    start_time: str
    status: str

    @field_validator("slot_date", mode="before")
    @classmethod
    def _format_date(cls, value):
        if isinstance(value, datetime):
            return value.date().isoformat()
        if isinstance(value, date):
            return value.isoformat()
        return str(value)

    @field_validator("start_time", mode="before")
    @classmethod
    def _format_time(cls, value):
        if isinstance(value, timedelta):
            return (datetime.min + value).strftime("%H:%M")
        if isinstance(value, time):
            return value.strftime("%H:%M")
        return str(value)[:5]
