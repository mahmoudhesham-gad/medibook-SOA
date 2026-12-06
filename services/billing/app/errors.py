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


class NotFoundError(AppError):
    code = 404
    name = "NOT_FOUND"


class InvoiceExistsError(AppError):
    code = 409
    name = "INVOICE_EXISTS"


class InvalidStatusError(AppError):
    code = 409
    name = "INVALID_STATUS"


class ServiceUnavailableError(AppError):
    code = 503
    name = "SERVICE_UNAVAILABLE"


def _error_response(status, code, message):
    return jsonify({"error": {"code": code, "message": message}}), status


def _validation_message(err: PydanticValidationError):
    parts = []
    for e in err.errors():
        field = ".".join(str(x) for x in e["loc"])
        parts.append(f"{field}: {e['msg']}" if field else e["msg"])
    return "; ".join(parts)


def register_error_handlers(app):
    @app.errorhandler(PydanticValidationError)
    def handle_validation_error(err: PydanticValidationError):
        return _error_response(400, "VALIDATION_ERROR", _validation_message(err))

    @app.errorhandler(HTTPException)
    def handle_http_exception(err: HTTPException):
        if isinstance(err, AppError):
            code = err.name
        else:  # werkzeug's own errors (unknown route, bad method, ...)
            code = {400: "VALIDATION_ERROR", 404: "NOT_FOUND"}.get(
                err.code, err.name.upper().replace(" ", "_")
            )
        return _error_response(err.code, code, err.description)

    @app.errorhandler(SQLAlchemyError)
    def handle_db_error(err: SQLAlchemyError):
        app.logger.exception(f"Database error: {err}")
        return _error_response(503, "SERVICE_UNAVAILABLE", "Billing database is unavailable")

    @app.errorhandler(Exception)
    def handle_unexpected_error(err: Exception):
        app.logger.exception(f"Unhandled error: {err}")
        return _error_response(500, "INTERNAL_ERROR", "Unexpected error in billing service")
