from datetime import date as Date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from typing_extensions import Annotated


PositiveInt = Annotated[int, Field(gt=0)]
Reason = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=255),
]


class BookRequest(BaseModel):
    patient_id: PositiveInt
    doctor_id: PositiveInt
    slot_id: PositiveInt
    reason: Reason


class RescheduleRequest(BaseModel):
    new_slot_id: PositiveInt


class AppointmentQuery(BaseModel):
    patient_id: Optional[PositiveInt] = None
    doctor_id: Optional[PositiveInt] = None
    date: Optional[Date] = None


class AppointmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    appointment_id: int
    patient_id: int
    doctor_id: int
    slot_id: int
    reason: Optional[str] = None
    status: str
