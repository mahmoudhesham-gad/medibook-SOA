import os
from urllib.parse import quote_plus

from dotenv import load_dotenv


load_dotenv()



class Config:
    SERVICE_NAME = "appointment"
    PORT = int(os.getenv("PORT", "5001"))
    TEAM_NUMBER = int(os.getenv("TEAM_NUMBER", "27"))

    SQLALCHEMY_DATABASE_URI = os.getenv("SQLALCHEMY_DATABASE_URI", "sqlite:///appointments.db")

    DOCTOR_URL = os.getenv("DOCTOR_URL", "http://localhost:5002")
    PATIENT_URL = os.getenv("PATIENT_URL", "http://localhost:5004")
    BILLING_URL = os.getenv("BILLING_URL", "http://localhost:5003")
    NOTIFICATION_URL = os.getenv("NOTIFICATION_URL", "http://localhost:5005")
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "3"))
