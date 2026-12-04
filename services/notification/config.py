import os


class Config:
    SERVICE_NAME = "notification"
    PORT = 5005

    REQUEST_TIMEOUT = 3

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://root:@localhost/clinic_system"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
