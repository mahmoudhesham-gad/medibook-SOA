import requests

from config import Config
from errors import NotFoundError, ServiceUnavailableError



def get_doctor(doctor_id):
    """Doctor: GET /api/doctors/{doctor_id}"""
    try:
        response = requests.get(
            f"{Config.DOCTOR_URL}/api/doctors/{doctor_id}",
            timeout=Config.REQUEST_TIMEOUT,
        )
    except requests.exceptions.RequestException:
        raise ServiceUnavailableError("Doctor service is unavailable")

    if response.status_code == 404:
        raise NotFoundError(f"Doctor not found")
    if response.status_code != 200:
        raise ServiceUnavailableError(f"Doctor service returned an error")

    try:
        return response.json()
    except ValueError:
        raise ServiceUnavailableError(f"Doctor service returned invalid data")


def get_patient(patient_id):
    try:
        response = requests.get(
            f"{Config.PATIENT_URL}/api/patients/{patient_id}",
            timeout=Config.REQUEST_TIMEOUT,
        )
    except requests.exceptions.RequestException:
        raise ServiceUnavailableError("Patient service is unavailable")

    if response.status_code == 404:
        raise NotFoundError(f"Patient not found")
    if response.status_code != 200:
        raise ServiceUnavailableError(f"Patient service returned an error")

    try:
        return response.json()
    except ValueError:
        raise ServiceUnavailableError(f"Patient service returned invalid data")
