from django.utils.translation import gettext_lazy as _

from apps.core.exceptions import BadRequestError, ConflictError, NotFoundError

class TraineeNotFound(NotFoundError) :
    default_code = "trainee_not_found"
    default_detail = _("The trainee was not found.")


class InactiveTrainee(ConflictError) :
    default_code = "inactive_trainee"
    default_detail =_("The trainee account is inactive.")

class ActiveSubscriptionExists(ConflictError) :
    default_code = "active_subscription_exists"
    default_detail = _("The trainee already has an active subscription." )


class SubscriptionNotFound(NotFoundError):
    default_code = "subscription_not_found"
    default_detail = _("The subscription was not found.")

class SubscriptionNotExpired(ConflictError):
    default_code = "subscription_not_expired"
    default_detail = _("The subscription has not expired yet.")

class SubscriptionCancelled(ConflictError):
    default_code = "subscription_cancelled"
    default_detail = _("A cancelled subscription cannot be renewed.")

class SubscriptionNotLatest(ConflictError):
    default_code = "subscription_not_latest"
    default_detail = _("Only the latest subscription can be renewed.")

class CancellationReasonRequired(BadRequestError):
    default_code = "cancellation_reason_required"
    default_detail = _("Cancellation reason is required.")

class SubscriptionAlreadyCancelled(ConflictError):
    default_code = "subscription_already_cancelled"
    default_detail = _("The subscription is already cancelled.")

class SubscriptionExpired(ConflictError):
    default_code = "subscription_expired"
    default_detail = _("An expired subscription cannot be cancelled.")

class CoachNotFound(NotFoundError):
    default_code = "coach_not_found"
    default_detail = _("The coach was not found.")

class InactiveCoach(ConflictError):
    default_code = "inactive_coach"
    default_detail = _("The coach account is inactive.")

class CoachGenderMismatch(ConflictError):
    default_code = "coach_gender_mismatch"
    default_detail = _("The coach and trainee must have the same gender.")

class ActiveSubscriptionRequired(ConflictError):
    default_code = "active_subscription_required"
    default_detail = _("An active subscription is required.")

class CoachCapacityExceeded(ConflictError):
    default_code = "coach_capacity_exceeded"
    default_detail = _("The coach has reached maximum capacity.")

class CoachNotAssigned(NotFoundError):
    default_code = "coach_not_assigned"
    default_detail = _("No coach is assigned to this trainee.")
