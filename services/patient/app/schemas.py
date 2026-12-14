from typing import Annotated, Optional

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
)


def _strip_lower(v):
    return v.strip().lower() if isinstance(v, str) else v


def _empty_to_none(v):
    if isinstance(v, str):
        v = v.strip()
        return v or None
    return v


class RegisterRequest(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    email: Annotated[EmailStr, BeforeValidator(_strip_lower)]
    phone: Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^01\d{9}$")]
    password: Annotated[str, Field(min_length=6, max_length=128)]
    insurance_plan_code: Annotated[Optional[str], BeforeValidator(_empty_to_none)] = None


class LoginRequest(BaseModel):
    email: Annotated[EmailStr, BeforeValidator(_strip_lower)]
    password: Annotated[str, Field(min_length=1, max_length=128)]


class PatientResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    patient_id: int
    name: str
    email: str
    phone: str
    insurance_plan_code: Optional[str] = None
    completed_visits: int
