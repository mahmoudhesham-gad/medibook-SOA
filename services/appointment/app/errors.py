from flask import current_app, jsonify
from pydantic import ValidationError as PydanticValidationError
from sqlalchemy.exc import OperationalError
from werkzeug.exceptions import HTTPException


class AppError(Exception):
    status = 500
    code = "INTERNAL_ERROR"

    def __init__(self, message, code=None):
        super().__init__(message)
        self.message = message
        if code:
            self.code = code


class ValidationError(AppError):
    status, code = 400, "VALIDATION_ERROR"


class NotFoundError(AppError):
    status, code = 404, "NOT_FOUND"


class ConflictError(AppError):
    status, code = 409, "CONFLICT"


class ServiceUnavailableError(AppError):
    status, code = 503, "SERVICE_UNAVAILABLE"


def _body(code, message):
    return {"error": {"code": code, "message": message}}


def build_error_response(e):
    if isinstance(e, AppError):
        return jsonify(_body(e.code, e.message)), e.status

    if isinstance(e, PydanticValidationError):
        message = "; ".join(
            f"{'.'.join(str(part) for part in err['loc'])}: {err['msg']}"
            for err in e.errors()
        )
        return jsonify(_body("VALIDATION_ERROR", message)), 400

    if isinstance(e, OperationalError):
        current_app.logger.error(e)
        return jsonify(_body("SERVICE_UNAVAILABLE", "Database is unavailable")), 503

    if isinstance(e, HTTPException):
        codes = {
            400: "VALIDATION_ERROR",
            404: "NOT_FOUND",
            405: "METHOD_NOT_ALLOWED",
        }
        return jsonify(_body(codes.get(e.code, "HTTP_ERROR"), e.description)), e.code

    current_app.logger.exception(e)
    return jsonify(_body("INTERNAL_ERROR", "Unexpected server error")), 500


def register_error_handlers(app):
    for exc in (
        AppError,
        PydanticValidationError,
        OperationalError,
        HTTPException,
        Exception,
    ):
        app.register_error_handler(exc, build_error_response)
