from apps.accounts.models import TraineeProfile
from apps.subscriptions.exceptions import TraineeNotFound

from .models import BodyMeasurement


def measurement_list(*, trainee_id):
    if not TraineeProfile.objects.filter(pk=trainee_id).exists():
        raise TraineeNotFound()
    return (
        BodyMeasurement.objects.filter(
            subscription__trainee_id=trainee_id,
        )
        .select_related("subscription")
        .order_by("-created_at", "-pk")
    )
