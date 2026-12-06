
from typing import Literal

from pydantic import BaseModel, Field


NotificationType = Literal[
    "CONFIRMED",
    "CANCELLED",
    "COMPLETED",
    "RESCHEDULED"
]


class SendNotificationRequest(BaseModel):
    appointment_id: int = Field(gt=0)
    type: NotificationType


class NotificationQuery(BaseModel):
    patient_id: int = Field(gt=0)
