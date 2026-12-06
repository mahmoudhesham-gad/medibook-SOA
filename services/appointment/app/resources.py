from flask import request
from flask_restful import Api, Resource

from . import services
from errors import build_error_response
from schemas import AppointmentQuery, BookRequest


class AppointmentApi(Api):
    def handle_error(self, e):
        return build_error_response(e)


class BookResource(Resource):
    def post(self):
        req = BookRequest.model_validate(request.get_json(silent=True))
        return services.book_appointment(req), 201


class AppointmentResource(Resource):
    def get(self, appointment_id):
        return services.get_appointment(appointment_id), 200


class AppointmentCollectionResource(Resource):
    def get(self):
        query = AppointmentQuery.model_validate(request.args.to_dict(flat=True))
        return services.list_appointments(query), 200


class CancelResource(Resource):
    def put(self, appointment_id):
        return services.cancel_appointment(appointment_id), 200


class CompleteResource(Resource):
    def put(self, appointment_id):
        return services.complete_appointment(appointment_id), 200


def register_resources(api):
    prefix = "/api/appointments"
    api.add_resource(BookResource, f"{prefix}/book")
    api.add_resource(AppointmentCollectionResource, prefix)
    api.add_resource(AppointmentResource, f"{prefix}/<int:appointment_id>")
    api.add_resource(CancelResource, f"{prefix}/<int:appointment_id>/cancel")
    api.add_resource(CompleteResource, f"{prefix}/<int:appointment_id>/complete")
