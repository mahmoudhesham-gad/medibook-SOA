import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()

class Config:
    SERVICE_NAME = "patient"
    PORT = int(os.getenv("PORT", "5004"))
    TEAM_NUMBER = int(os.getenv("TEAM_NUMBER", "27"))

    SQLALCHEMY_DATABASE_URI = os.getenv("SQLALCHEMY_DATABASE_URI", "sqlite:///patients.db")

    BILLING_URL = os.getenv("BILLING_URL", "http://localhost:5003")
    APPOINTMENT_URL = os.getenv("APPOINTMENT_URL", "http://localhost:5001")
    REQUEST_TIMEOUT = 3
