
import os


class Config:
    SERVICE_NAME = "notification"
    PORT = 5005

    REQUEST_TIMEOUT = 3

    PATIENT_URL = os.getenv("PATIENT_URL", "http://localhost:5004")
    DOCTOR_URL = os.getenv("DOCTOR_URL", "http://localhost:5002")
    APPOINTMENT_URL = os.getenv("APPOINTMENT_URL", "http://localhost:5001")
    BILLING_URL = os.getenv("BILLING_URL", "http://localhost:5003")

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://root:@localhost/clinic_system"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
