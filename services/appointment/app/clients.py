import requests

from config import Config
from errors import (
    ConflictError,
    NotFoundError,
    ServiceUnavailableError,
)


def _request(method, url, service, json=None):
    try:
        return requests.request(
            method,
            url,
            json=json,
            timeout=Config.REQUEST_TIMEOUT,
        )
    except requests.RequestException:
        raise ServiceUnavailableError(f"{service} service is unavailable")


def _handle(response, service):
    if response.status_code == 404:
        data = _json(response)
        raise NotFoundError(
            data.get("error", {}).get("message", f"{service} resource not found")
        )
    if response.status_code == 409:
        data = _json(response)
        error = data.get("error", {})
        raise ConflictError(
            error.get("message", "Resource status conflict"),
            code=error.get("code", "CONFLICT"),
        )


def _json(response):
    try:
        return response.json()
    except (requests.exceptions.JSONDecodeError, ValueError):
        return {}


def get_patient(patient_id):
    response = _request(
        "GET",
        f"{Config.PATIENT_URL}/api/patients/{patient_id}",
        "Patient",
    )
    _handle(response, "Patient")
    if response.status_code != 200:
        raise ServiceUnavailableError("Patient service returned an error")
    return _json(response)


def get_slot(slot_id):
    response = _request(
        "GET",
        f"{Config.DOCTOR_URL}/api/slots/{slot_id}",
        "Doctor",
    )
    _handle(response, "Doctor")
    if response.status_code != 200:
        raise ServiceUnavailableError("Doctor service returned an error")
    return _json(response)


def get_doctor(doctor_id):
    response = _request(
        "GET",
        f"{Config.DOCTOR_URL}/api/doctors/{doctor_id}",
        "Doctor",
    )
    _handle(response, "Doctor")
    if response.status_code != 200:
        raise ServiceUnavailableError("Doctor service returned an error")
    return _json(response)


def reserve_slot(slot_id):
    response = _request(
        "PUT",
        f"{Config.DOCTOR_URL}/api/slots/{slot_id}/reserve",
        "Doctor",
    )
    _handle(response, "Doctor")
    if response.status_code != 200:
        raise ServiceUnavailableError("Doctor service returned an error")
    return _json(response)


def release_slot(slot_id):
    response = _request(
        "PUT",
        f"{Config.DOCTOR_URL}/api/slots/{slot_id}/release",
        "Doctor",
    )
    _handle(response, "Doctor")
    if response.status_code != 200:
        raise ServiceUnavailableError("Doctor service returned an error")
    return _json(response)


def create_invoice(payload):
    response = _request(
        "POST",
        f"{Config.BILLING_URL}/api/billing/invoices",
        "Billing",
        json=payload,
    )
    _handle(response, "Billing")
    if response.status_code != 201:
        raise ServiceUnavailableError("Billing service returned an error")
    return _json(response)


def cancel_invoice(appointment_id):
    response = _request(
        "PUT",
        f"{Config.BILLING_URL}/api/billing/invoices/{appointment_id}/cancel",
        "Billing",
    )
    _handle(response, "Billing")
    if response.status_code != 200:
        raise ServiceUnavailableError("Billing service returned an error")
    return _json(response)


def send_notification(appointment_id, notification_type):
    response = _request(
        "POST",
        f"{Config.NOTIFICATION_URL}/api/notifications/send",
        "Notification",
        json={"appointment_id": appointment_id, "type": notification_type},
    )
    _handle(response, "Notification")
    if response.status_code != 201:
        raise ServiceUnavailableError("Notification service returned an error")
    return _json(response)


def add_visit(patient_id):
    response = _request(
        "PUT",
        f"{Config.PATIENT_URL}/api/patients/{patient_id}/visits",
        "Patient",
    )
    _handle(response, "Patient")
    if response.status_code != 200:
        raise ServiceUnavailableError("Patient service returned an error")
    return _json(response)
