import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SERVICE_NAME = "notification"
    PORT = int(os.getenv("PORT", "5005"))

    TEAM_NUMBER = int(os.getenv("TEAM_NUMBER", "27"))
    CLINIC_NAME = f"MediBook-{TEAM_NUMBER}"

    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "3"))

    PATIENT_URL = os.getenv("PATIENT_URL", "http://localhost:5004")
    DOCTOR_URL = os.getenv("DOCTOR_URL", "http://localhost:5002")
    APPOINTMENT_URL = os.getenv("APPOINTMENT_URL", "http://localhost:5001")
    BILLING_URL = os.getenv("BILLING_URL", "http://localhost:5003")

    SQLALCHEMY_DATABASE_URI = os.getenv(
    "SQLALCHEMY_DATABASE_URI",
    "sqlite:///notifications.db"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False