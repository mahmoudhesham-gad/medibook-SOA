import requests

import config
import db
import pricing
from errors import ApiError
from schemas import InvoiceResponse, PlanResponse, QuoteResponse


# ---- calls to other services ----------------------------------------------
def _call_service(base_url, path, label):
    """GET another service. Maps failures to 404 / 503, never crashes."""
    try:
        resp = requests.get(base_url + path, timeout=config.REQUEST_TIMEOUT)
    except requests.exceptions.RequestException:
        raise ApiError(503, "SERVICE_UNAVAILABLE", f"{label} service is unavailable")

    if resp.status_code == 404:
        raise ApiError(404, "NOT_FOUND", f"{label} not found")
    if resp.status_code != 200:
        raise ApiError(503, "SERVICE_UNAVAILABLE", f"{label} service returned an error")
    try:
        return resp.json()
    except ValueError:
        raise ApiError(503, "SERVICE_UNAVAILABLE", f"{label} service returned invalid data")


# ---- price (shared by quote and invoice) ----------------------------------
def _build_price(patient_id, doctor_id):
    doctor = _call_service(config.DOCTOR_SERVICE_URL, f"/api/doctors/{doctor_id}", "Doctor")
    patient = _call_service(config.PATIENT_SERVICE_URL, f"/api/patients/{patient_id}", "Patient")

    try:
        fee = pricing.money(doctor["consultation_fee"])
        completed_visits = int(patient.get("completed_visits") or 0)
    except (KeyError, ValueError, TypeError):
        raise ApiError(503, "SERVICE_UNAVAILABLE", "A dependent service returned incomplete data")

    plan = None
    plan_code = patient.get("insurance_plan_code")
    if plan_code:
        plan = db.fetch_plan(plan_code)
        if plan is None:
            raise ApiError(404, "NOT_FOUND", f"Insurance plan {plan_code} not found")

    price = pricing.calculate_price(fee, completed_visits, plan)
    price["patient_id"] = patient_id
    price["doctor_id"] = doctor_id
    price["insurance_plan"] = plan["plan_code"] if plan else None
    return price


# ---- what the service offers ----------------------------------------------
def get_plan(plan_code):
    plan = db.fetch_plan(plan_code)
    if plan is None:
        raise ApiError(404, "NOT_FOUND", f"Insurance plan {plan_code} not found")
    return PlanResponse.from_row(plan)


def get_quote(patient_id, doctor_id):
    return QuoteResponse.from_price(_build_price(patient_id, doctor_id))


def create_invoice(appointment_id, patient_id, doctor_id):
    if db.fetch_invoice(appointment_id):
        raise ApiError(409, "INVOICE_EXISTS", f"Appointment {appointment_id} already has an invoice")

    price = _build_price(patient_id, doctor_id)
    return InvoiceResponse.from_row(db.insert_invoice(appointment_id, patient_id, price))


def get_invoice(appointment_id):
    row = db.fetch_invoice(appointment_id)
    if row is None:
        raise ApiError(404, "NOT_FOUND", f"No invoice for appointment {appointment_id}")
    return InvoiceResponse.from_row(row)


def cancel_invoice(appointment_id):
    row = db.fetch_invoice(appointment_id)
    if row is None:
        raise ApiError(404, "NOT_FOUND", f"No invoice for appointment {appointment_id}")
    if row["status"] != "ISSUED":
        raise ApiError(409, "INVALID_STATUS", f"Invoice is already {row['status']}")

    if db.mark_invoice_cancelled(appointment_id) == 0:
        raise ApiError(409, "INVALID_STATUS", "Invoice is no longer ISSUED")
    return InvoiceResponse.from_row(db.fetch_invoice(appointment_id))
