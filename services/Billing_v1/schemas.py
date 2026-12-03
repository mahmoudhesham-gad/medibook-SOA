from dataclasses import dataclass
from typing import Annotated, Optional

from pydantic import BaseModel, Field, StrictInt

PositiveId = Annotated[StrictInt, Field(gt=0)]


# ---- requests --------------------------------------------------------------
class QuoteRequest(BaseModel):
    patient_id: PositiveId
    doctor_id: PositiveId


class InvoiceRequest(BaseModel):
    appointment_id: PositiveId
    patient_id: PositiveId
    doctor_id: PositiveId


# ---- responses -------------------------------------------------------------
@dataclass(frozen=True)
class PlanResponse:
    plan_code: str
    plan_name: str
    coverage_percent: float
    max_coverage: float

    @staticmethod
    def from_row(row: dict) -> "PlanResponse":
        return PlanResponse(
            plan_code=row["plan_code"],
            plan_name=row["plan_name"],
            coverage_percent=float(row["coverage_percent"]),
            max_coverage=float(row["max_coverage"]),
        )


@dataclass(frozen=True)
class QuoteResponse:
    patient_id: int
    doctor_id: int
    consultation_fee: float
    loyalty_discount: float
    insurance_plan: Optional[str]
    insurance_covered: float
    booking_fee: float
    total: float

    @staticmethod
    def from_price(price: dict) -> "QuoteResponse":
        return QuoteResponse(
            patient_id=price["patient_id"],
            doctor_id=price["doctor_id"],
            consultation_fee=float(price["consultation_fee"]),
            loyalty_discount=float(price["loyalty_discount"]),
            insurance_plan=price.get("insurance_plan"),
            insurance_covered=float(price["insurance_covered"]),
            booking_fee=float(price["booking_fee"]),
            total=float(price["total"]),
        )


@dataclass(frozen=True)
class InvoiceResponse:
    invoice_id: int
    appointment_id: int
    patient_id: int
    consultation_fee: float
    loyalty_discount: float
    insurance_covered: float
    booking_fee: float
    total: float
    status: str
    created_at: Optional[str]

    @staticmethod
    def from_row(row: dict) -> "InvoiceResponse":
        created = row.get("created_at")
        return InvoiceResponse(
            invoice_id=row["invoice_id"],
            appointment_id=row["appointment_id"],
            patient_id=row["patient_id"],
            consultation_fee=float(row["consultation_fee"]),
            loyalty_discount=float(row["loyalty_discount"]),
            insurance_covered=float(row["insurance_covered"]),
            booking_fee=float(row["booking_fee"]),
            total=float(row["total"]),
            status=row["status"],
            created_at=created.isoformat(sep=" ") if created else None,
        )
