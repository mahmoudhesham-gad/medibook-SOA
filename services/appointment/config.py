import os
from urllib.parse import quote_plus

from dotenv import load_dotenv


load_dotenv()


def _database_uri():
    if os.getenv("DATABASE_URL"):
        return os.getenv("DATABASE_URL")
    user = quote_plus(os.getenv("DB_USER", "clinic_user"))
    password = quote_plus(os.getenv("DB_PASSWORD", ""))
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "3306")
    name = os.getenv("DB_NAME", "clinic_system")
    return f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{name}"


class Config:
    SERVICE_NAME = "appointment"
    PORT = int(os.getenv("PORT", "5001"))
    TEAM_NUMBER = int(os.getenv("TEAM_NUMBER", "0"))

    SQLALCHEMY_DATABASE_URI = _database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    DOCTOR_URL = os.getenv("DOCTOR_URL", "http://localhost:5002")
    PATIENT_URL = os.getenv("PATIENT_URL", "http://localhost:5004")
    BILLING_URL = os.getenv("BILLING_URL", "http://localhost:5003")
    NOTIFICATION_URL = os.getenv("NOTIFICATION_URL", "http://localhost:5005")
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "3"))
