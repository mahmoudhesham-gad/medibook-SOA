from flask import jsonify
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import HTTPException


class AppError(Exception):
    def __init__(self, message, status_code=500, code="INTERNAL_ERROR"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code


class ValidationError(AppError):
    def __init__(self, message, code="VALIDATION_ERROR"):
        super().__init__(message, 400, code)


class NotFoundError(AppError):
    def __init__(self, message, code="NOT_FOUND"):
        super().__init__(message, 404, code)


class ServiceUnavailableError(AppError):
    def __init__(self, message, code="SERVICE_UNAVAILABLE"):
        super().__init__(message, 503, code)


def register_error_handlers(app):

    @app.errorhandler(AppError)
    def handle_app_error(error):
        return jsonify({
            "error": {
                "code": error.code,
                "message": error.message
            }
        }), error.status_code

    @app.errorhandler(SQLAlchemyError)
    def handle_db_error(error):
        return jsonify({
            "error": {
                "code": "SERVICE_UNAVAILABLE",
                "message": "Notification database is unavailable"
            }
        }), 503

    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        codes = {
            400: "VALIDATION_ERROR",
            404: "NOT_FOUND",
            405: "METHOD_NOT_ALLOWED",
        }
        return jsonify({
            "error": {
                "code": codes.get(error.code, "HTTP_ERROR"),
                "message": error.description
            }
        }), error.code

    @app.errorhandler(500)
    def handle_internal_error(error):
        return jsonify({
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An unexpected error occurred"
            }
        }), 500
