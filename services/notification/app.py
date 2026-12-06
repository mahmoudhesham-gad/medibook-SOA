from routes import bp
from flask import Flask, app, jsonify

from config import Config
from errors import register_error_handlers
from extensions import db, migrate


def create_app(config_object=Config):
    app = Flask(__name__)

    app.config.from_object(config_object)

    db.init_app(app)
    migrate.init_app(app, db)

    register_error_handlers(app)
    app.register_blueprint(bp)
    @app.get("/health")
    def health():
        return jsonify({
            "service": Config.SERVICE_NAME,
            "status": "UP"
        })

    return app


app = create_app()


if __name__ == "__main__":
    app.run(port=Config.PORT, debug=True)
