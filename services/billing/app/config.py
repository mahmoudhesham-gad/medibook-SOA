import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    SERVICE_NAME = "billing"
    PORT = int(os.getenv("PORT", "5003"))
    TEAM_NUMBER = int(os.getenv("TEAM_NUMBER", "27"))

    # ---- Billing rules (derived from the team number) ----------------------
    CLINIC_NAME = f"MediBook-{TEAM_NUMBER}"
    BOOKING_FEE = 20 + TEAM_NUMBER                      # 47 EGP, never covered by insurance
    LOYALTY_THRESHOLD = 3 + (TEAM_NUMBER % 3)           # 3 completed visits
    LOYALTY_DISCOUNT_PERCENT = 10

    # ---- Database ----------------------------------------------------------
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "SQLALCHEMY_DATABASE_URI",
        "sqlite:///billing.db",
    )

    # ---- Other services (called with requests) -----------------------------
    DOCTOR_URL = os.getenv("DOCTOR_URL", "http://localhost:5002")
    PATIENT_URL = os.getenv("PATIENT_URL", "http://localhost:5004")
    REQUEST_TIMEOUT = 3
