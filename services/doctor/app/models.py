from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Doctor(db.Model):
    __tablename__ = "doctors"

    doctor_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    specialty = db.Column(db.String(50), nullable=False)
    consultation_fee = db.Column(db.Numeric(10, 2), nullable=False)
    room = db.Column(db.String(20), nullable=True)


class Slot(db.Model):
    __tablename__ = "slots"
    __table_args__ = (
        db.UniqueConstraint("doctor_id", "slot_date", "start_time", name="uq_doctor_slot"),
    )

    slot_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.doctor_id"), nullable=False)
    slot_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    status = db.Column(
        db.Enum("AVAILABLE", "BOOKED", name="slot_status"),
        nullable=False,
        default="AVAILABLE",
        server_default="AVAILABLE",
    )
