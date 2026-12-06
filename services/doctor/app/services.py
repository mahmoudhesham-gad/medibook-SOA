from datetime import datetime

import errors
from models import Doctor, Slot, db
from schemas import DoctorResponse, SlotResponse


def list_doctors(specialty=None):
    cleaned = specialty.strip() if isinstance(specialty, str) else None
    stmt = db.select(Doctor).order_by(Doctor.doctor_id)
    if cleaned:
        stmt = stmt.where(db.func.lower(Doctor.specialty) == cleaned.lower())
    return [DoctorResponse.model_validate(d) for d in db.session.scalars(stmt)]


def get_doctor(doctor_id):
    doctor = db.session.get(Doctor, doctor_id)
    if not doctor:
        raise errors.NotFoundError(f"Doctor {doctor_id} not found")
    return DoctorResponse.model_validate(doctor)


def list_doctor_slots(doctor_id, slot_date=None):
    get_doctor(doctor_id)  # 404 if doctor does not exist

    parsed_date = None
    if slot_date is not None and slot_date.strip():
        date_str = slot_date.strip()
        try:
            parsed_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            raise errors.ValidationError("date must be in YYYY-MM-DD format")

    stmt = (
        db.select(Slot)
        .where(Slot.doctor_id == doctor_id, Slot.status == "AVAILABLE")
        .order_by(Slot.slot_date.asc(), Slot.start_time.asc())
    )
    if parsed_date is not None:
        stmt = stmt.where(Slot.slot_date == parsed_date)
    return [SlotResponse.model_validate(s) for s in db.session.scalars(stmt)]


def get_slot(slot_id):
    slot = db.session.get(Slot, slot_id)
    if not slot:
        raise errors.NotFoundError(f"Slot {slot_id} not found")
    return SlotResponse.model_validate(slot)


def reserve_slot(slot_id):
    result = db.session.execute(
        db.update(Slot)
        .where(Slot.slot_id == slot_id, Slot.status == "AVAILABLE")
        .values(status="BOOKED")
    )
    db.session.commit()
    db.session.expire_all()

    if result.rowcount == 0:
        if not db.session.get(Slot, slot_id):
            raise errors.NotFoundError(f"Slot {slot_id} not found")
        raise errors.SlotNotAvailableError(f"Slot {slot_id} is already booked")

    return get_slot(slot_id)


def release_slot(slot_id):
    result = db.session.execute(
        db.update(Slot)
        .where(Slot.slot_id == slot_id, Slot.status == "BOOKED")
        .values(status="AVAILABLE")
    )
    db.session.commit()
    db.session.expire_all()

    if result.rowcount == 0:
        if not db.session.get(Slot, slot_id):
            raise errors.NotFoundError(f"Slot {slot_id} not found")
        raise errors.InvalidStatusError(f"Slot {slot_id} is not booked")

    return get_slot(slot_id)
