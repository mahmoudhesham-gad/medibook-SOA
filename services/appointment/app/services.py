from sqlalchemy.exc import SQLAlchemyError

import clients
from errors import (
    ConflictError,
    NotFoundError,
    ServiceUnavailableError,
    ValidationError,
)
from models import db
from models import Appointment
from schemas import AppointmentResponse


def _appointment_dict(appointment):
    return {
        "appointment_id": appointment.appointment_id,
        "patient_id": appointment.patient_id,
        "doctor_id": appointment.doctor_id,
        "slot_id": appointment.slot_id,
        "reason": appointment.reason,
        "status": appointment.status,
        "created_at": (
            appointment.created_at.isoformat() if appointment.created_at else None
        ),
        "updated_at": (
            appointment.updated_at.isoformat() if appointment.updated_at else None
        ),
    }


def book_appointment(req):
    clients.get_patient(req.patient_id)

    slot = clients.get_slot(req.slot_id)
    if slot["doctor_id"] != req.doctor_id:
        raise ValidationError("The selected slot belongs to a different doctor")

    doctor = clients.get_doctor(req.doctor_id)
    clients.reserve_slot(req.slot_id)

    appointment = Appointment(
        patient_id=req.patient_id,
        doctor_id=req.doctor_id,
        slot_id=req.slot_id,
        reason=req.reason,
        status="CONFIRMED",
    )
    db.session.add(appointment)
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        try:
            clients.release_slot(req.slot_id)
        except Exception:
            pass
        raise ServiceUnavailableError("Database operation failed")

    try:
        invoice = clients.create_invoice(
            {
                "appointment_id": appointment.appointment_id,
                "patient_id": req.patient_id,
                "doctor_id": req.doctor_id,
            }
        )
    except Exception:
        db.session.rollback()
        try:
            clients.release_slot(req.slot_id)
        except Exception:
            pass
        appointment.status = "CANCELLED"
        db.session.commit()
        raise ServiceUnavailableError("Billing service unavailable")

    notification = "SENT"
    try:
        clients.send_notification(appointment.appointment_id, "CONFIRMED")
    except Exception:
        # Notification failure is not a booking failure; the booked slot and invoice remain valid.
        notification = "FAILED"

    return {
        "appointment_id": appointment.appointment_id,
        "status": "CONFIRMED",
        "doctor": {
            "doctor_id": doctor["doctor_id"],
            "name": doctor["name"],
            "room": doctor["room"],
        },
        "slot": {
            "slot_id": slot["slot_id"],
            "slot_date": slot["slot_date"],
            "start_time": slot["start_time"],
        },
        "invoice": {
            "total": invoice["total"],
            "insurance_covered": invoice["insurance_covered"],
            "booking_fee": invoice["booking_fee"],
        },
        "notification": notification,
    }


def get_appointment(appointment_id):
    appointment = db.session.get(Appointment, appointment_id)
    if not appointment:
        raise NotFoundError(f"Appointment {appointment_id} not found")
    return _appointment_dict(appointment)


def list_appointments(query):
    if query.patient_id:
        appointments = db.session.execute(
            db.select(Appointment)
            .where(Appointment.patient_id == query.patient_id)
            .order_by(Appointment.created_at.desc(), Appointment.appointment_id.desc())
        ).scalars().all()
        return [_appointment_dict(item) for item in appointments]

    if query.doctor_id and query.date:
        appointments = db.session.execute(
            db.select(Appointment)
            .where(Appointment.doctor_id == query.doctor_id)
            .order_by(Appointment.created_at.desc(), Appointment.appointment_id.desc())
        ).scalars().all()

        result = []
        for appointment in appointments:
            try:
                slot = clients.get_slot(appointment.slot_id)
            except NotFoundError:
                continue
            if slot["slot_date"] == query.date.isoformat():
                result.append(_appointment_dict(appointment))
        return result

    raise ValidationError(
        "patient_id is required unless doctor_id and date are both provided"
    )


def cancel_appointment(appointment_id):
    appointment = db.session.get(Appointment, appointment_id)
    if not appointment:
        raise NotFoundError(f"Appointment {appointment_id} not found")
    if appointment.status != "CONFIRMED":
        raise ConflictError(
            "Only CONFIRMED appointments can be cancelled",
            code="INVALID_STATUS",
        )

    appointment.status = "CANCELLED"
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise ServiceUnavailableError("Database operation failed")

    try:
        clients.release_slot(appointment.slot_id)
    except Exception:
        appointment.status = "CONFIRMED"
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
        # Release failure is a cross-service failure, so rollback the local status.
        raise ServiceUnavailableError("Doctor service could not release the slot")

    try:
        clients.cancel_invoice(appointment.appointment_id)
    except Exception:
        try:
            clients.reserve_slot(appointment.slot_id)
        except Exception:
            pass
        appointment.status = "CONFIRMED"
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
        # Restore the appointment and slot before returning 503 when billing cancellation fails.
        raise ServiceUnavailableError("Billing service could not cancel the invoice")

    try:
        clients.send_notification(appointment.appointment_id, "CANCELLED")
    except Exception:
        # Notification failure does not undo an otherwise successful cancellation.
        pass

    return _appointment_dict(appointment)


def complete_appointment(appointment_id):
    appointment = db.session.get(Appointment, appointment_id)
    if not appointment:
        raise NotFoundError(f"Appointment {appointment_id} not found")
    if appointment.status != "CONFIRMED":
        raise ConflictError(
            "Only CONFIRMED appointments can be completed",
            code="INVALID_STATUS",
        )

    try:
        appointment.status = "COMPLETED"
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise ServiceUnavailableError("Database operation failed")

    try:
        clients.add_visit(appointment.patient_id)
    except Exception:
        appointment.status = "CONFIRMED"
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
        raise ServiceUnavailableError("Patient service could not record the visit")

    try:
        clients.send_notification(appointment.appointment_id, "COMPLETED")
    except Exception:
        pass

    return _appointment_dict(appointment)


def reschedule_appointment(appointment_id, req):
    appointment = db.session.get(Appointment, appointment_id)
    if not appointment:
        raise NotFoundError(f"Appointment {appointment_id} not found")
    if appointment.status != "CONFIRMED":
        raise ConflictError(
            "Only CONFIRMED appointments can be rescheduled",
            code="INVALID_STATUS",
        )

    old_slot_id = appointment.slot_id
    new_slot = clients.get_slot(req.new_slot_id)
    if new_slot["doctor_id"] != appointment.doctor_id:
        raise ValidationError("The new slot must belong to the same doctor")

    # Reserve the new slot first to avoid leaving the appointment without a slot.
    clients.reserve_slot(req.new_slot_id)

    try:
        clients.release_slot(old_slot_id)
    except Exception:
        try:
            clients.release_slot(req.new_slot_id)
        except Exception:
            pass
        raise ServiceUnavailableError("Doctor service could not release the old slot")

    try:
        appointment.slot_id = req.new_slot_id
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        try:
            clients.release_slot(req.new_slot_id)
        except Exception:
            pass
        try:
            clients.reserve_slot(old_slot_id)
        except Exception:
            pass
        raise ServiceUnavailableError("Database operation failed")

    try:
        clients.send_notification(appointment.appointment_id, "RESCHEDULED")
    except Exception:
        # Notification failure does not undo an otherwise successful reschedule.
        pass

    return _appointment_dict(appointment)
