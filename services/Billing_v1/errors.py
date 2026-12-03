import mysql.connector
from flask import jsonify
from pydantic import ValidationError
from werkzeug.exceptions import HTTPException


class ApiError(Exception):

    def __init__(self, status, code, message):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def error_response(status, code, message):
    return jsonify({"error": {"code": code, "message": message}}), status


def _validation_message(e):
    parts = []
    for err in e.errors():
        field = ".".join(str(x) for x in err["loc"])
        parts.append(f"{field}: {err['msg']}" if field else err["msg"])
    return "; ".join(parts)


def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def handle_api_error(e):
        return error_response(e.status, e.code, e.message)

    @app.errorhandler(ValidationError)
    def handle_validation_error(e):
        return error_response(400, "VALIDATION_ERROR", _validation_message(e))

    @app.errorhandler(HTTPException)
    def handle_http_error(e):
        code = {400: "VALIDATION_ERROR", 404: "NOT_FOUND"}.get(e.code, e.name.upper().replace(" ", "_"))
        return error_response(e.code, code, e.description)

    @app.errorhandler(mysql.connector.Error)
    def handle_db_error(e):
        app.logger.exception(e)
        return error_response(503, "SERVICE_UNAVAILABLE", "Billing database is unavailable")

    @app.errorhandler(Exception)
    def handle_unexpected(e):
        app.logger.exception(e)
        return error_response(500, "INTERNAL_ERROR", "Unexpected error in billing service")
