from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash
from models import db

import clients
import errors
from models import Patient
from schemas import PatientResponse

MYSQL_DUPLICATE_ENTRY = 1062


def register_patient(req):
    if req.insurance_plan_code:
        clients.get_plan(req.insurance_plan_code)  # 400 if unknown, 503 if down

    patient = Patient(
        name=req.name,
        email=req.email,
        phone=req.phone,
        password_hash=generate_password_hash(req.password),
        insurance_plan_code=req.insurance_plan_code,
    )
    db.session.add(patient)
    try:
        db.session.commit()
    except IntegrityError as e:
        db.session.rollback()
        if getattr(e.orig, "errno", None) == MYSQL_DUPLICATE_ENTRY:
            raise errors.EmailExistsError("Email already registered")
        raise
    return PatientResponse.model_validate(patient)


def login_patient(req):
    patient = db.session.execute(
        db.select(Patient).filter_by(email=req.email)
    ).scalar_one_or_none()
    if not patient or not check_password_hash(patient.password_hash, req.password):
        raise errors.InvalidCredentialsError("Wrong email or password")
    return {"patient_id": patient.patient_id, "name": patient.name}


def get_patient(patient_id):
    patient = db.session.get(Patient, patient_id)
    if not patient:
        raise errors.NotFoundError(f"Patient {patient_id} not found")
    return PatientResponse.model_validate(patient)


def get_patient_with_appointments(patient_id):
    profile = get_patient(patient_id).model_dump()  # 404 first
    profile["appointments"] = clients.list_appointments(patient_id)  # 503 if down
    return profile


def add_visit(patient_id):
    result = db.session.execute(
        db.update(Patient)
        .where(Patient.patient_id == patient_id)
        .values(completed_visits=Patient.completed_visits + 1)
    )
    db.session.commit()
    if result.rowcount == 0:
        raise errors.NotFoundError(f"Patient {patient_id} not found")
    return get_patient(patient_id)
