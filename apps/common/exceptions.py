import logging
import traceback

from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import APIException, NotFound, PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler


logger = logging.getLogger(__name__)


def normalize_error_detail(data):
    if isinstance(data, list):
        return {
            "detail": data,
        }

    if isinstance(data, dict):
        return data

    return {
        "detail": str(data),
    }


def custom_exception_handler(exc, context):
    if isinstance(exc, DjangoValidationError):
        exc = ValidationError(exc.message_dict if hasattr(exc, "message_dict") else exc.messages)

    if isinstance(exc, Http404):
        exc = NotFound()

    response = exception_handler(exc, context)

    if response is None:
        logger.error(
            "Unhandled exception in API view: %s\n%s",
            exc,
            traceback.format_exc(),
        )

        return Response(
            {
                "success": False,
                "error": {
                    "code": "server_error",
                    "detail": str(exc),
                },
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    error_code = "error"

    if isinstance(exc, ValidationError):
        error_code = "validation_error"
    elif isinstance(exc, PermissionDenied):
        error_code = "permission_denied"
    elif isinstance(exc, NotFound):
        error_code = "not_found"
    elif isinstance(exc, APIException):
        error_code = getattr(exc, "default_code", "api_error")

    response.data = {
        "success": False,
        "error": {
            "code": error_code,
            "detail": normalize_error_detail(response.data),
        },
    }

    return response