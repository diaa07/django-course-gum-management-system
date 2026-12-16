from django.utils.translation import gettext_lazy as _

from apps.core.exceptions import NotFoundError ,ConflictError


class TraineeNotFound(NotFoundError) :
    default_code = "trainee_not_found"
    default_detail = _("The trainee was not found.")


class InactiveTrainee(ConflictError) :
    default_code = "inactive_trainee"
    default_detail =_("The trainee account is inactive.")

class ActiveSubscriptionExists(ConflictError) :
    default_code = "active_subscription_exists"
    default_detail = _("The trainee already has an active subscription." )

