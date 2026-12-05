
from extensions import db
from models import Notification


def list_notifications(patient_id):
    notifications = (
        Notification.query
        .filter_by(patient_id=patient_id)
        .order_by(Notification.sent_at.desc())
        .all()
    )

    return [
        {
            "notification_id": n.notification_id,
            "appointment_id": n.appointment_id,
            "patient_id": n.patient_id,
            "channel": n.channel,
            "type": n.type,
            "message": n.message,
            "sent_at": n.sent_at.isoformat() if n.sent_at else None
        }
        for n in notifications
    ]


def save_notifications(appointment_id, patient_id, notification_type,
                       email_message, sms_message):

    email_notification = Notification(
        appointment_id=appointment_id,
        patient_id=patient_id,
        channel="EMAIL",
        type=notification_type,
        message=email_message
    )

    sms_notification = Notification(
        appointment_id=appointment_id,
        patient_id=patient_id,
        channel="SMS",
        type=notification_type,
        message=sms_message
    )

    db.session.add_all([
        email_notification,
        sms_notification
    ])

    db.session.commit()

    return {"logged": 2}


def build_messages(patient, doctor, slot, notification_type):
    appointment_date = slot["slot_date"]
    appointment_time = slot["start_time"]

    actions = {
        "CONFIRMED": "has been confirmed",
        "CANCELLED": "has been cancelled",
        "COMPLETED": "has been completed",
        "RESCHEDULED": "has been rescheduled"
    }

    action = actions[notification_type]

    email_message = (
        f"Hello {patient['name']}, "
        f"your appointment with Dr. {doctor['name']} "
        f"({doctor['specialty']}) {action} "
        f"for {appointment_date} at {appointment_time}. "
        f"Room: {doctor.get('room') or 'Not specified'}."
    )

    sms_message = (
        f"Hi {patient['name']}, your appointment with "
        f"Dr. {doctor['name']} {action} "
        f"for {appointment_date} at {appointment_time}."
    )

    return email_message, sms_message
