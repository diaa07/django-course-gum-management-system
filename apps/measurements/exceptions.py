from django.utils.translation import gettext_lazy as _

from apps.core.exceptions import ConflictError, NotFoundError


class InactiveSubscription(ConflictError):
    default_code = "inactive_subscription"
    default_detail = _("The subscription is not active.")


class MeasurementAlreadyExists(ConflictError):
    default_code = "measurement_already_exists"
    default_detail = _("Measurements already exist for this subscription.")

class MeasurementNotFound(NotFoundError):
    default_code = "measurement_not_found"
    default_detail = _("The measurements were not found.")


class MeasurementLocked(ConflictError):
    default_code = "measurement_locked"
    default_detail = _("These measurements can no longer be updated.")
