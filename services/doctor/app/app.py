from datetime import date, time

from flask import Flask, jsonify

from config import Config
from errors import register_error_handlers
from models import Doctor, Slot, db
from routes import bp


def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)
    app.url_map.strict_slashes = False

    db.init_app(app)

    app.register_blueprint(bp)
    register_error_handlers(app)

    @app.get("/health")
    def health():
        return jsonify({"service": Config.SERVICE_NAME, "status": "UP"})

    return app


def _init_local_sqlite(flask_app):
    uri = flask_app.config.get("SQLALCHEMY_DATABASE_URI", "")
    if not uri.startswith("sqlite:///"):
        return
    with flask_app.app_context():
        db.create_all()
        if db.session.query(Doctor).count() == 0:
            doctors = [
                Doctor(name="Dr. Mona Khaled", specialty="Cardiology", consultation_fee=600.00, room="A-101"),
                Doctor(name="Dr. Hany Fawzy", specialty="ENT", consultation_fee=350.00, room="A-102"),
                Doctor(name="Dr. Salma Adel", specialty="Dermatology", consultation_fee=400.00, room="B-201"),
                Doctor(name="Dr. Omar Nabil", specialty="Pediatrics", consultation_fee=300.00, room="B-202"),
                Doctor(name="Dr. Laila Samir", specialty="Dentistry", consultation_fee=250.00, room="C-301"),
            ]
            db.session.add_all(doctors)
            db.session.flush()
            slot_times = [
                (date(2026, 12, 27), time(10, 0)),
                (date(2026, 12, 27), time(10, 30)),
                (date(2026, 12, 28), time(11, 0)),
                (date(2026, 12, 28), time(11, 30)),
            ]
            for doc in doctors:
                for slot_date, start_time in slot_times:
                    db.session.add(Slot(doctor_id=doc.doctor_id, slot_date=slot_date, start_time=start_time))
            db.session.commit()


app = create_app()


if __name__ == "__main__":
    _init_local_sqlite(app)
    app.run(host="0.0.0.0", port=Config.PORT, debug=False)
