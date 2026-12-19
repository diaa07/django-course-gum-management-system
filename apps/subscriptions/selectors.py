from django.utils import timezone

from apps.accounts.models import TraineeProfile, CoachProfile

from .exceptions import TraineeNotFound, SubscriptionNotFound,CoachNotAssigned

from .models import Subscription,COACH_GRACE_DAYS
from apps.measurements.models import BodyMeasurement


from django.db.models import Q, Count, F, Value
from django.db.models.functions import Greatest
from django.db.models.lookups import GreaterThan
from datetime import timedelta
from django.utils import timezone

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


def coach_availability_list(*, filters):
    coaches = CoachProfile.objects.filter(user__is_active=True).select_related("user")

    gender = filters.get("gender")
    if gender:
        coaches = coaches.filter(user__gender=gender)
    specialization_id = filters.get("specialization_id")

    if specialization_id:
        coaches = coaches.filter(
            coach_specializations__specialization_id=specialization_id
        )
    search = filters.get("search")

    if search:
        coaches = coaches.filter(
            Q(user__first_name__icontains=search) | Q(user__last_name__icontains=search)
        )

    today = timezone.localdate()
    grace_start = today - timedelta(days=3)

    coaches = coaches.annotate(
        trainees_count=Count(
            "assigned_trainees",
            filter=Q(
                assigned_trainees__subscriptions__cancelled_at__isnull=True,
                assigned_trainees__subscriptions__start_date__lte=today,
                assigned_trainees__subscriptions__end_date__gte=grace_start,
            ),
            distinct=True,
        )
    )

    coaches = coaches.annotate(
        max_capacity=Value(10),
        available_slots=Greatest(
            Value(0),
            F("max_capacity") - F("trainees_count"),
        ),
        is_available=Q(available_slots__gt=0),
    )

    is_available = filters.get("is_available")

    if is_available is not None:
        coaches = coaches.filter(is_available=is_available)

    return coaches.order_by("pk")


def my_trainee_list(*, coach_user_id):
    today = timezone.localdate()
    grace_start = today - timedelta(days=COACH_GRACE_DAYS)

    return (
        TraineeProfile.objects.filter(
            assigned_coach__user_id=coach_user_id,
            user__is_active=True,
            subscriptions__cancelled_at__isnull=True,
            subscriptions__start_date__lte=today,
            subscriptions__end_date__gte=grace_start,
        )
        .select_related("user")
        .annotate(
            current_routine_count=Count(
                "routines",
                filter=Q(routines__is_current=True),
                distinct=True,
            ),
            has_current_routine=Q(current_routine_count__gt=0),
        )
        .order_by("pk")
    )


def my_trainee_get(*, coach_user_id, trainee_id):
    trainee = my_trainee_list(coach_user_id=coach_user_id).filter(pk=trainee_id).first()

    if trainee is None:
        raise TraineeNotFound()

    trainee.current_routine_id = (
            trainee.routines.filter(is_current=True)
            .values_list("pk", flat=True)
            .first()
        )

    trainee.has_measurements = BodyMeasurement.objects.filter(
        subscription__trainee=trainee,
    ).exists()

    return trainee

def my_coach_get(*, trainee_user_id):
    trainee = (
        TraineeProfile.objects.select_related("assigned_coach__user")
        .filter(user_id=trainee_user_id)
        .first()
    )

    if trainee is None:
        raise TraineeNotFound()

    if trainee.assigned_coach_id is None:
        return None

    today = timezone.localdate()
    grace_start = today - timedelta(days=COACH_GRACE_DAYS)

    has_reserved_place = Subscription.objects.filter(
        trainee=trainee,
        cancelled_at__isnull=True,
        start_date__lte=today,
        end_date__gte=grace_start,
    ).exists()

    if not has_reserved_place:
        return None

    return trainee.assigned_coach