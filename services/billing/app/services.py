from sqlalchemy.exc import IntegrityError

import clients
import errors
import pricing
from models import InsurancePlan, Invoice, db
from schemas import InvoiceResponse, PlanResponse, QuoteResponse

MYSQL_DUPLICATE_ENTRY = 1062


def _build_price(patient_id, doctor_id):
    doctor = clients.get_doctor(doctor_id)
    patient = clients.get_patient(patient_id)

    try:
        fee = pricing.money(doctor["consultation_fee"])
        completed_visits = int(patient.get("completed_visits") or 0)
    except (KeyError, ValueError, TypeError):
        raise errors.ServiceUnavailableError("A dependent service returned incomplete data")

    plan = None
    plan_code = patient.get("insurance_plan_code")
    if plan_code:
        plan = db.session.get(InsurancePlan, plan_code)
        if plan is None:
            raise errors.NotFoundError(f"Insurance plan {plan_code} not found")

    price = pricing.calculate_price(fee, completed_visits, plan)
    price["patient_id"] = patient_id
    price["doctor_id"] = doctor_id
    price["insurance_plan"] = plan.plan_code if plan else None
    return price


def _get_invoice_or_404(appointment_id):
    invoice = db.session.execute(
        db.select(Invoice).filter_by(appointment_id=appointment_id)
    ).scalar_one_or_none()
    if invoice is None:
        raise errors.NotFoundError(f"No invoice for appointment {appointment_id}")
    return invoice


def get_plan(plan_code):
    plan = db.session.get(InsurancePlan, plan_code)
    if plan is None:
        raise errors.NotFoundError(f"Insurance plan {plan_code} not found")
    return PlanResponse.model_validate(plan)


def get_quote(patient_id, doctor_id):
    return QuoteResponse.model_validate(_build_price(patient_id, doctor_id))


def create_invoice(appointment_id, patient_id, doctor_id):
    exists = db.session.execute(
        db.select(Invoice.invoice_id).filter_by(appointment_id=appointment_id)
    ).first()
    if exists:
        raise errors.InvoiceExistsError(f"Appointment {appointment_id} already has an invoice")

    price = _build_price(patient_id, doctor_id)
    invoice = Invoice(
        appointment_id=appointment_id,
        patient_id=patient_id,
        consultation_fee=price["consultation_fee"],
        loyalty_discount=price["loyalty_discount"],
        insurance_covered=price["insurance_covered"],
        booking_fee=price["booking_fee"],
        total=price["total"],
    )
    db.session.add(invoice)
    try:
        db.session.commit()
    except IntegrityError as e:
        db.session.rollback()
        if getattr(e.orig, "errno", None) == MYSQL_DUPLICATE_ENTRY:
            raise errors.InvoiceExistsError(f"Appointment {appointment_id} already has an invoice")
        raise
    return InvoiceResponse.model_validate(invoice)


def get_invoice(appointment_id):
    return InvoiceResponse.model_validate(_get_invoice_or_404(appointment_id))


def cancel_invoice(appointment_id):
    invoice = _get_invoice_or_404(appointment_id)
    if invoice.status != "ISSUED":
        raise errors.InvalidStatusError(f"Invoice is already {invoice.status}")

    result = db.session.execute(
        db.update(Invoice)
        .where(Invoice.appointment_id == appointment_id, Invoice.status == "ISSUED")
        .values(status="CANCELLED")
    )
    db.session.commit()
    if result.rowcount == 0:
        raise errors.InvalidStatusError("Invoice is no longer ISSUED")
    return get_invoice(appointment_id)
