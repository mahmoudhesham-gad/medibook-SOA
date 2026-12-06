import os
from urllib.parse import quote_plus

from dotenv import load_dotenv

load_dotenv()


def _build_database_uri():
    uri = os.getenv("SQLALCHEMY_DATABASE_URI") or os.getenv("DATABASE_URL")
    if uri:
        return uri

    db_host = os.getenv("DB_HOST")
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_name = os.getenv("DB_NAME")
    if any(v is not None for v in (db_host, db_user, db_password, db_name)):
        host = db_host or "localhost"
        port = os.getenv("DB_PORT", "3306")
        user = quote_plus(db_user or "clinic_user")
        password = quote_plus(db_password or "")
        name = db_name or "clinic_system"
        return f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{name}"

    return "sqlite:///doctor.db"


class Config:
    SERVICE_NAME = "doctor"
    PORT = int(os.getenv("PORT", "5002"))
    TEAM_NUMBER = int(os.getenv("TEAM_NUMBER", "27"))
    CLINIC_NAME = f"MediBook-{TEAM_NUMBER}"

    SQLALCHEMY_DATABASE_URI = _build_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
