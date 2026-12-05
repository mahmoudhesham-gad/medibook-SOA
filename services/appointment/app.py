from flask import Flask, jsonify

from config import Config
from errors import register_error_handlers
from extensions import db, migrate
from resources import AppointmentApi, register_resources


def _only_appointments_table(obj, name, type_, reflected, compare_to):
    """Shared DB: migrations manage only the appointments table."""
    if type_ == "table":
        return name == "appointments"
    return True


def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    import models  # noqa: F401

    migrate.init_app(
        app,
        db,
        include_object=_only_appointments_table,
        version_table="alembic_version_appointment",
    )

    register_resources(AppointmentApi(app))
    register_error_handlers(app)

    @app.get("/health")
    def health():
        return jsonify(
            {"service": Config.SERVICE_NAME, "status": "UP"}
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(port=Config.PORT, debug=True)
