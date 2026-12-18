from django.utils import timezone

from apps.accounts.models import TraineeProfile

from .exceptions import TraineeNotFound,SubscriptionNotFound

from .models import Subscription


def subscription_is_active(*, trainee_id, on_date):
    return Subscription.objects.filter(
        trainee_id=trainee_id,
        cancelled_at__isnull=True,
        start_date__lte=on_date,
        end_date__gte=on_date,
    ).exists()


def subscription_latest_get(*, trainee_id):
    return (
        Subscription.objects.filter(trainee_id=trainee_id)
        .order_by("-start_date", "-pk")
        .first()
    )


def subscription_trainee_id_get(*, subscription_id):
    return (
        Subscription.objects.filter(pk=subscription_id)
        .values_list("trainee_id", flat=True)
        .first()
    )


def subscription_list(*, trainee_id, filters):
    if not TraineeProfile.objects.filter(pk=trainee_id).exists():
        raise TraineeNotFound()

    subscriptions = Subscription.objects.filter(trainee_id=trainee_id)

    status = filters.get("status")
    start_date_from = filters.get("start_date_from")
    start_date_to = filters.get("start_date_to")
    ordering = filters.get("ordering", "-start_date")

    today = timezone.localdate()

    if start_date_from:
        subscriptions = subscriptions.filter(start_date__gte=start_date_from)

    if start_date_to:
        subscriptions = subscriptions.filter(start_date__lte=start_date_to)

    if status == Subscription.Status.ACTIVE:
        subscriptions = subscriptions.filter(
            cancelled_at__isnull=True,
            start_date__lte=today,
            end_date__gte=today,
        )

    elif status == Subscription.Status.EXPIRED:
        subscriptions = subscriptions.filter(
            cancelled_at__isnull=True,
            end_date__lt=today,
        )

    elif status == Subscription.Status.CANCELLED:
        subscriptions = subscriptions.filter(
            cancelled_at__isnull=False,
        )

    return subscriptions.order_by(ordering, "-pk")

def subscription_get(*, subscription_id):
    subscription = (
        Subscription.objects.select_related("body_measurement")
        .filter(pk=subscription_id)
        .first()
    )

    if subscription is None:
        raise SubscriptionNotFound()

    return subscription