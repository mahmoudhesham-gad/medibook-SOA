from flask import Flask, jsonify

from config import Config
from errors import register_error_handlers
from models import db
from resources import AppointmentApi, register_resources



def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)
    
    db.init_app(app)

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
    app.run(host="0.0.0.0", port=Config.PORT, debug=False)
