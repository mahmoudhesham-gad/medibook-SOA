
import clients

from config import Config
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

    db.session.add_all([email_notification, sms_notification])
    db.session.commit()

    return {"logged": 2}


def build_messages(patient, doctor, slot, notification_type,
                   appointment_id, invoice=None):

    appointment_date = slot["slot_date"]
    appointment_time = slot["start_time"]
    doctor_name = doctor["name"]
    room = doctor.get("room") or "Not specified"

    actions = {
        "CONFIRMED": "confirmed",
        "CANCELLED": "cancelled",
        "COMPLETED": "completed",
        "RESCHEDULED": "rescheduled"
    }

    action = actions[notification_type]

    amount_text = ""
    if invoice is not None:
        amount = float(invoice["total"])
        amount_text = f" Amount due: {amount:.2f} EGP."

    email_subject = (
        f"[{Config.CLINIC_NAME}] Appointment #{appointment_id} {action}"
    )

    email_message = (
        f"EMAIL TO: {patient['email']}\n"
        f"Subject: {email_subject}\n"
        f"Body: Dear {patient['name']}, your appointment with "
        f"{doctor_name} ({doctor['specialty']}) is on "
        f"{appointment_date} at {appointment_time}, room {room}."
        f"{amount_text}"
    )

    sms_message = (
        f"SMS TO: {patient['phone']} | {Config.CLINIC_NAME}: "
        f"Appt #{appointment_id} {action} "
        f"{appointment_date} {appointment_time}."
    )

    if invoice is not None:
        sms_message += f" Pay {amount:.2f} EGP."

    return email_message, sms_message


def send_notification(appointment_id, notification_type):

    # 1. Get appointment
    appointment = clients.get_appointment(appointment_id)

    patient_id = appointment["patient_id"]
    doctor_id = appointment["doctor_id"]
    slot_id = appointment["slot_id"]

    # 2. Get patient
    patient = clients.get_patient(patient_id)

    # 3. Get doctor and slot
    doctor = clients.get_doctor(doctor_id)
    slot = clients.get_slot(slot_id)

    # 4. Get invoice only for confirmed appointments
    invoice = None
    if notification_type == "CONFIRMED":
        invoice = clients.get_invoice(appointment_id)

    # 5. Build messages
    email_message, sms_message = build_messages(
        patient,
        doctor,
        slot,
        notification_type,
        appointment_id,
        invoice
    )

    # 6. Simulate sending
    print(email_message)
    print(sms_message)

    # 7. Save both notifications
    return save_notifications(
        appointment_id,
        patient_id,
        notification_type,
        email_message,
        sms_message
    )
