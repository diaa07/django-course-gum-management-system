from django.conf import settings
from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import Http404
from django.utils.translation import gettext as _
from rest_framework import exceptions
from rest_framework.response import Response
from rest_framework.serializers import as_serializer_error
from rest_framework.views import exception_handler as drf_exception_handler


class ApplicationError(Exception):
    status_code = 400
    default_code = "error"
    default_detail = "The request could not be completed."

    def __init__(self, message=None, code=None, **details):
        self.message = str(message or self.default_detail)
        self.code = code or self.default_code
        self.details = details
        super().__init__(self.message)


class BadRequestError(ApplicationError):
    status_code = 400
    default_code = "bad_request"


class PaymentRequiredError(ApplicationError):
    status_code = 402
    default_code = "payment_required"


class ForbiddenError(ApplicationError):
    status_code = 403
    default_code = "forbidden"
    default_detail = "You are not allowed to do this."


class NotFoundError(ApplicationError):
    status_code = 404
    default_code = "not_found"
    default_detail = "Not found."


class ConflictError(ApplicationError):
    status_code = 409
    default_code = "conflict"
    default_detail = "The request conflicts with the current state."


class UnprocessableError(ApplicationError):
    status_code = 422
    default_code = "unprocessable"


def get_object_or_not_found(queryset, message="Not found.", **lookup):
    obj = queryset.filter(**lookup).first()
    if obj is None:
        raise NotFoundError(message)
    return obj


def error_payload(*, message, code, fields=None, details=None):
    return {"message": message, "errors": {"code": code, "fields": fields or {}, "details": details or {}}}


def error_response(*, status_code, message, code, details=None, headers=None):
    response = Response(error_payload(message=message, code=code,
                        details=details), status=status_code, headers=headers)
    response.exception = True
    return response


def _first_code(codes):
    if isinstance(codes, dict):
        return _first_code(next(iter(codes.values()), "error"))
    if isinstance(codes, list):
        return _first_code(codes[0]) if codes else "error"
    return codes


def envelope_exception_handler(exc, context):
    if isinstance(exc, DjangoValidationError):
        exc = exceptions.ValidationError(as_serializer_error(exc))

    if isinstance(exc, Http404):
        exc = NotFoundError(
            str(exc)
            if str(exc) and "matches the given query" not in str(exc)
            else "Not found."
        )

    elif isinstance(exc, DjangoPermissionDenied):
        exc = exceptions.PermissionDenied()

    if isinstance(exc, ApplicationError):
        return error_response(
            status_code=exc.status_code,
            message=exc.message,
            code=exc.code,
            details=exc.details,
        )

    response = drf_exception_handler(exc, context)
    if response is None:
        if settings.DEBUG:
            return None

        return error_response(
            status_code=500,
            message=_("An unexpected error occurred. Please try again later."),
            code="server_error",
        )

    if isinstance(exc, exceptions.ValidationError):
        fields = exc.detail if isinstance(exc.detail, dict) else {
            "non_field_errors": exc.detail}
        response.data = error_payload(
            message=_("The request has invalid fields."),
            code="validation_error",
            fields=fields,
        )
        return response

    detail, code = exc.detail, _first_code(exc.get_codes())
    if isinstance(detail, dict):
        code = detail.get("code", code)
        detail = detail.get("detail", _("Authentication failed."))

    details = dict(getattr(exc, "details", {}))

    if isinstance(exc, exceptions.Throttled) and exc.wait is not None:
        details["retry_after_seconds"] = int(exc.wait)

    response.data = error_payload(message=str(
        detail), code=str(code), details=details)
    return response
