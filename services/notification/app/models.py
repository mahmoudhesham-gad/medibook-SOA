from sqlalchemy import func
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Notification(db.Model):
    __tablename__ = "notification_log"

    notification_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    appointment_id = db.Column(db.Integer, nullable=False)
    patient_id = db.Column(db.Integer, nullable=False)

    channel = db.Column(
        db.Enum("EMAIL", "SMS"),
        nullable=False
    )

    type = db.Column(db.String(30), nullable=False)
    message = db.Column(db.Text, nullable=False)

    sent_at = db.Column(
        db.TIMESTAMP,
        server_default=func.current_timestamp()
    )
