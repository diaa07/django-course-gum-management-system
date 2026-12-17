from django.db import transaction
from django.utils import timezone

from apps.accounts.models import TraineeProfile
from .models import Subscription

from .exceptions import (
    ActiveSubscriptionExists,
    InactiveTrainee,
    TraineeNotFound,
)
from datetime import timedelta


@transaction.atomic()
def subscription_create(*, trainee_id, actor):
    trainee = (
        TraineeProfile.objects.select_for_update()
        .select_related("user")
        .filter(pk=trainee_id)
        .first()
    )

    if trainee is None:
        raise TraineeNotFound()
    if not trainee.user.is_active:
        raise InactiveTrainee()

    today = timezone.localdate()
    has_active_subscription = Subscription.objects.filter(
        trainee=trainee,
        cancelled_at__isnull=True,
        start_date__lte=today,
        end_date__gte=today,
    ).exists()

    if has_active_subscription:
        raise ActiveSubscriptionExists()

    start_date = today
    end_date = today + timedelta(days=30)

    subscription = Subscription.objects.create(
        trainee=trainee,
        start_date=start_date,
        end_date=end_date,
        created_by=actor,
    )

    return subscription
