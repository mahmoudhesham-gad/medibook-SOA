import requests

from config import Config
from errors import NotFoundError, ServiceUnavailableError


def _get(url, service):
    try:
        response = requests.get(
            url,
            timeout=Config.REQUEST_TIMEOUT
        )
    except requests.RequestException:
        raise ServiceUnavailableError(
            f"{service} service is unavailable"
        )

    return response


def get_patient(patient_id):
    response = _get(
        f"{Config.PATIENT_URL}/api/patients/{patient_id}",
        "Patient"
    )

    if response.status_code == 404:
        raise NotFoundError("Patient not found")

    if response.status_code != 200:
        raise ServiceUnavailableError(
            "Patient service returned an error"
        )

    return response.json()


def get_doctor(doctor_id):
    response = _get(
        f"{Config.DOCTOR_URL}/api/doctors/{doctor_id}",
        "Doctor"
    )

    if response.status_code == 404:
        raise NotFoundError("Doctor not found")

    if response.status_code != 200:
        raise ServiceUnavailableError(
            "Doctor service returned an error"
        )

    return response.json()


def get_slot(slot_id):
    response = _get(
        f"{Config.DOCTOR_URL}/api/slots/{slot_id}",
        "Doctor"
    )

    if response.status_code == 404:
        raise NotFoundError("Slot not found")

    if response.status_code != 200:
        raise ServiceUnavailableError(
            "Doctor service returned an error"
        )

    return response.json()


def get_invoice(appointment_id):
    response = _get(
        f"{Config.BILLING_URL}/api/billing/invoices/{appointment_id}",
        "Billing"
    )

    if response.status_code == 404:
        raise NotFoundError("Invoice not found")

    if response.status_code != 200:
        raise ServiceUnavailableError(
            "Billing service returned an error"
        )

    return response.json()


def get_appointment(appointment_id):
    response = _get(
        f"{Config.APPOINTMENT_URL}/api/appointments/{appointment_id}",
        "Appointment"
    )

    if response.status_code == 404:
        raise NotFoundError("Appointment not found")

    if response.status_code != 200:
        raise ServiceUnavailableError(
            "Appointment service returned an error"
        )

    return response.json()
