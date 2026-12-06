
from flask import Blueprint, jsonify, request
from pydantic import ValidationError as PydanticValidationError

from . import services
from errors import ValidationError as AppValidationError
from schemas import NotificationQuery, SendNotificationRequest

bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")


@bp.get("")
def list_notifications():
    try:
        query = NotificationQuery.model_validate({
            "patient_id": request.args.get("patient_id")
        })
    except PydanticValidationError:
        raise AppValidationError("A valid patient_id is required")

    notifications = services.list_notifications(query.patient_id)

    return jsonify(notifications), 200



@bp.post("/send")
def send_notification():
    try:
        req = SendNotificationRequest.model_validate(
            request.get_json(silent=True)
        )
    except PydanticValidationError:
        raise AppValidationError(
            "Invalid appointment_id or notification type"
        )

    result = services.send_notification(
        req.appointment_id,
        req.type
    )

    return jsonify(result), 201
