from flask import jsonify
from pydantic import ValidationError as PydanticValidationError
from sqlalchemy.exc import SQLAlchemyError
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


def _body(code, message):
    return jsonify({"error": {"code": code, "message": message}})


def register_error_handlers(app):
    @app.errorhandler(PydanticValidationError)
    def handle_validation(err):
        msg = "; ".join(f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}" for e in err.errors())
        return _body("VALIDATION_ERROR", msg), 400

    @app.errorhandler(SQLAlchemyError)
    def handle_db_down(err):
        app.logger.error(err)
        return _body("SERVICE_UNAVAILABLE", "Patient database is unavailable"), 503

    @app.errorhandler(HTTPException)
    def handle_http_exception(err: HTTPException):
        STATUS_CODES = {400: "VALIDATION_ERROR", 404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED", 415: "VALIDATION_ERROR"}
        code = err.name if isinstance(err, AppError) else STATUS_CODES.get(err.code, "HTTP_ERROR")
        return _body(code, err.description), err.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(err: Exception):
        app.logger.exception(f"Unhandled error: {err}")
        return jsonify({
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected internal server error occurred."
            }
        }), 500