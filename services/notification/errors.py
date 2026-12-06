
from flask import jsonify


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

    @app.errorhandler(404)
    def handle_not_found(error):
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": "Resource not found"
            }
        }), 404

    @app.errorhandler(500)
    def handle_internal_error(error):
        return jsonify({
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An unexpected error occurred"
            }
        }), 500
