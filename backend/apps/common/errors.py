from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_handler


class Conflict(APIException):
    status_code = 409
    default_code = "conflict"
    default_detail = "The record has already been modified. Reload and retry."


class CoverageError(APIException):
    status_code = 400
    default_code = "missing_coverage"

    def __init__(self, detail):
        self.detail = detail


def exception_handler(exc, context):
    if isinstance(exc, DjangoValidationError):
        return Response({"error": {"code": "validation_error", "details": exc.messages}}, status=400)
    if isinstance(exc, IntegrityError):
        return Response({"error": {"code": "conflict", "details":
                        "A database constraint prevented this change. Reload and check ranges or uniqueness."}},
                        status=409)
    response = drf_handler(exc, context)
    if response is not None:
        response.data = {"error": {"code": getattr(exc, "default_code", "request_error"),
                                   "details": response.data}}
    return response
