import requests

from config import Config
from errors import ServiceUnavailableError, ValidationError


def get_plan(plan_code):
    """Billing: GET /api/billing/plans/{plan_code}. Unknown plan -> 400 (per spec)."""
    try:
        response = requests.get(f"{Config.BILLING_URL}/api/billing/plans/{plan_code}", timeout=Config.REQUEST_TIMEOUT)
    except requests.exceptions.RequestException:
        raise ServiceUnavailableError("Billing service is unavailable")

    if response.status_code == 404:
        raise ValidationError(f"Insurance plan '{plan_code}' not found")
    if response.status_code != 200:
        raise ServiceUnavailableError("Billing service returned an error")
    return response.json()


def list_appointments(patient_id):
    """Appointment: GET /api/appointments?patient_id=..."""
    try:
        response = requests.get(f"{Config.APPOINTMENT_URL}/api/appointments", params={"patient_id": patient_id}, timeout=Config.REQUEST_TIMEOUT)
    except requests.exceptions.RequestException:
        raise ServiceUnavailableError("Appointment service is unavailable")

    if response.status_code != 200:
        raise ServiceUnavailableError("Appointment service returned an error")
    return response.json()
