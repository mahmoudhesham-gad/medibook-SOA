TEAM_NUMBER = 27

CLINIC_NAME = f"MediBook-{TEAM_NUMBER}"
BOOKING_FEE = 20 + TEAM_NUMBER                      # 47 EGP, never covered by insurance
LOYALTY_THRESHOLD = 3 + (TEAM_NUMBER % 3)           # 3 completed visits
LOYALTY_DISCOUNT_PERCENT = 10                       

# ---- Service ---------------------------------------------------------------
SERVICE_NAME = "billing"
PORT = 5003

# ---- Other services (called with requests, timeout=3) ----------------------
DOCTOR_SERVICE_URL = "http://localhost:5002"
PATIENT_SERVICE_URL = "http://localhost:5004"
REQUEST_TIMEOUT = 3

# ---- Database --------------------------------------------------------------
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "clinic_user",
    "password": "",
    "database": "clinic_system",
}
