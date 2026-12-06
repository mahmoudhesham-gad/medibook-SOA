from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class InsurancePlan(db.Model):
    __tablename__ = "insurance_plans"

    plan_code = db.Column(db.String(20), primary_key=True)
    plan_name = db.Column(db.String(100), nullable=False)
    coverage_percent = db.Column(db.Numeric(5, 2), nullable=False)
    max_coverage = db.Column(db.Numeric(10, 2), nullable=False)


class Invoice(db.Model):
    __tablename__ = "invoices"

    invoice_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    appointment_id = db.Column(db.Integer, nullable=False, unique=True)
    patient_id = db.Column(db.Integer, nullable=False)
    consultation_fee = db.Column(db.Numeric(10, 2), nullable=False)
    loyalty_discount = db.Column(db.Numeric(10, 2), nullable=False)
    insurance_covered = db.Column(db.Numeric(10, 2), nullable=False)
    booking_fee = db.Column(db.Numeric(10, 2), nullable=False)
    total = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(
        db.Enum("ISSUED", "CANCELLED", name="invoice_status"),
        nullable=False,
        default="ISSUED",
        server_default="ISSUED",
    )
    created_at = db.Column(db.TIMESTAMP, server_default=db.func.current_timestamp())
