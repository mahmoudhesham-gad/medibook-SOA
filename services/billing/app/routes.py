from flask import Blueprint, jsonify, request

import services
from schemas import InvoiceRequest, QuoteRequest

bp = Blueprint("billing", __name__, url_prefix="/api/billing")


@bp.get("/plans/<plan_code>")
def get_plan(plan_code):
    return jsonify(services.get_plan(plan_code).model_dump()), 200


@bp.post("/quote")
def quote():
    req = QuoteRequest.model_validate(request.get_json(silent=True))
    return jsonify(services.get_quote(req.patient_id, req.doctor_id).model_dump()), 200


@bp.post("/invoices")
def create_invoice():
    req = InvoiceRequest.model_validate(request.get_json(silent=True))
    invoice = services.create_invoice(req.appointment_id, req.patient_id, req.doctor_id)
    return jsonify(invoice.model_dump()), 201


@bp.get("/invoices/<int:appointment_id>")
def get_invoice(appointment_id):
    return jsonify(services.get_invoice(appointment_id).model_dump()), 200


@bp.put("/invoices/<int:appointment_id>/cancel")
def cancel_invoice(appointment_id):
    return jsonify(services.cancel_invoice(appointment_id).model_dump()), 200
