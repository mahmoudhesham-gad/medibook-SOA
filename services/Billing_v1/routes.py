from dataclasses import asdict

from flask import Blueprint, jsonify, request

import config
import service
from schemas import InvoiceRequest, QuoteRequest

bp = Blueprint("billing", __name__)


@bp.get("/health")
def health():
    return jsonify({"service": config.SERVICE_NAME, "status": "UP"})


@bp.get("/api/billing/plans/<plan_code>")
def get_plan(plan_code):
    return jsonify(asdict(service.get_plan(plan_code)))


@bp.post("/api/billing/quote")
def quote():
    data = QuoteRequest.model_validate(request.get_json(silent=True))
    return jsonify(asdict(service.get_quote(data.patient_id, data.doctor_id)))


@bp.post("/api/billing/invoices")
def create_invoice():
    data = InvoiceRequest.model_validate(request.get_json(silent=True))
    invoice = service.create_invoice(data.appointment_id, data.patient_id, data.doctor_id)
    return jsonify(asdict(invoice)), 201


@bp.get("/api/billing/invoices/<int:appointment_id>")
def get_invoice(appointment_id):
    return jsonify(asdict(service.get_invoice(appointment_id)))


@bp.put("/api/billing/invoices/<int:appointment_id>/cancel")
def cancel_invoice(appointment_id):
    return jsonify(asdict(service.cancel_invoice(appointment_id)))
