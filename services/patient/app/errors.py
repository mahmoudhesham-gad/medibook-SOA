from flask import jsonify
from werkzeug.exceptions import HTTPException


class AppError(HTTPException):
    code = 400
    name = "ERROR"

    def __init__(self, message: str):
        super().__init__(description=message)


class ValidationError(AppError):
    code = 400
    name = "VALIDATION_ERROR"


class InvalidCredentialsError(AppError):
    code = 401
    name = "INVALID_CREDENTIALS"


class NotFoundError(AppError):
    code = 404
    name = "NOT_FOUND"


class SlotNotAvailableError(AppError):
    code = 409
    name = "SLOT_NOT_AVAILABLE"


class EmailExistsError(AppError):
    code = 409
    name = "EMAIL_EXISTS"


class InvalidStatusError(AppError):
    code = 409
    name = "INVALID_STATUS"


class ServiceUnavailableError(AppError):
    code = 503
    name = "SERVICE_UNAVAILABLE"


def register_error_handlers(app):
    @app.errorhandler(HTTPException)
    def handle_http_exception(err: HTTPException):
        return jsonify({
            "error": {
                "code": err.name,
                "message": err.description
            }
        }), err.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(err: Exception):
        app.logger.exception(f"Unhandled error: {err}")
        return jsonify({
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected internal server error occurred."
            }
        }), 500