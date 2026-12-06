from typing import Annotated, Optional

from pydantic import BaseModel, ConfigDict, Field, StrictInt, field_validator

PositiveId = Annotated[StrictInt, Field(gt=0)]


class QuoteRequest(BaseModel):
    patient_id: PositiveId
    doctor_id: PositiveId


class InvoiceRequest(BaseModel):
    appointment_id: PositiveId
    patient_id: PositiveId
    doctor_id: PositiveId


class PlanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    plan_code: str
    plan_name: str
    coverage_percent: float
    max_coverage: float


class QuoteResponse(BaseModel):
    patient_id: int
    doctor_id: int
    consultation_fee: float
    loyalty_discount: float
    insurance_plan: Optional[str] = None
    insurance_covered: float
    booking_fee: float
    total: float


class InvoiceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    invoice_id: int
    appointment_id: int
    patient_id: int
    consultation_fee: float
    loyalty_discount: float
    insurance_covered: float
    booking_fee: float
    total: float
    status: str
    created_at: Optional[str] = None

    @field_validator("created_at", mode="before")
    @classmethod
    def _format_created_at(cls, v):
        return v.isoformat(sep=" ") if v else None
