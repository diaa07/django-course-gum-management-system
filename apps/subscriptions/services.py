from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from apps.accounts.models import TraineeProfile, CoachProfile

from .exceptions import (
    ActiveSubscriptionExists,
    CancellationReasonRequired,
    InactiveTrainee,
    SubscriptionAlreadyCancelled,
    SubscriptionCancelled,
    SubscriptionExpired,
    SubscriptionNotExpired,
    SubscriptionNotFound,
    SubscriptionNotLatest,
    TraineeNotFound,
    CoachNotFound,
    InactiveCoach,
    CoachGenderMismatch,
    ActiveSubscriptionRequired,
    CoachCapacityExceeded,
)
from .models import Subscription,COACH_GRACE_DAYS
from .selectors import (
    subscription_is_active,
    subscription_latest_get,
    subscription_trainee_id_get,
    coach_availability_list,
)


END_DATE_OFFSET = timedelta(days=30)


def _trainee_lock(*, trainee_id):
    trainee = (
        TraineeProfile.objects.select_for_update()
        .select_related("user")
        .filter(pk=trainee_id)
        .first()
    )

    if trainee is None:
        raise TraineeNotFound()

    return trainee


def _subscription_lock(*, subscription_id):
    trainee_id = subscription_trainee_id_get(subscription_id=subscription_id)

    if trainee_id is None:
        raise SubscriptionNotFound()

    trainee = _trainee_lock(trainee_id=trainee_id)

    subscription = (
        Subscription.objects.select_for_update()
        .filter(pk=subscription_id, trainee_id=trainee.pk)
        .first()
    )

    if subscription is None:
        raise SubscriptionNotFound()

    return trainee, subscription


def _subscription_create_record(*, trainee, start_date, actor):
    if subscription_is_active(
        trainee_id=trainee.pk,
        on_date=start_date,
    ):
        raise ActiveSubscriptionExists()

    return Subscription.objects.create(
        trainee=trainee,
        start_date=start_date,
        end_date=start_date + END_DATE_OFFSET,
        created_by=actor,
    )


def _coach_unassign(*, trainee, actor):
    if trainee.assigned_coach_id is None:
        return

    trainee.assigned_coach = None
    trainee.updated_by = actor

    trainee.save(
        update_fields=[
            "assigned_coach",
            "updated_by",
            "updated_at",
        ]
    )


def _coach_lock(*, coach_id):
    coach = (
        CoachProfile.objects.select_for_update()
        .select_related("user")
        .filter(pk=coach_id)
        .first()
    )

    if coach is None:
        raise CoachNotFound()
    if not coach.user.is_active:
        raise InactiveCoach()

    return coach


@transaction.atomic
def subscription_create(*, trainee_id, actor):
    trainee = _trainee_lock(trainee_id=trainee_id)

    if not trainee.user.is_active:
        raise InactiveTrainee()

    today = timezone.localdate()

    latest_subscription = subscription_latest_get(
        trainee_id=trainee.pk,
    )

    if (
        trainee.assigned_coach_id is not None
        and latest_subscription is not None
        and (today - latest_subscription.end_date).days > COACH_GRACE_DAYS
    ):
        _coach_unassign(trainee=trainee, actor=actor)

    return _subscription_create_record(
        trainee=trainee,
        start_date=today,
        actor=actor,
    )

@transaction.atomic
def subscription_renew(*, subscription_id, actor):
    trainee, subscription = _subscription_lock(subscription_id=subscription_id)

    if not trainee.user.is_active:
        raise InactiveTrainee()

    today = timezone.localdate()

    if subscription.cancelled_at is not None:
        raise SubscriptionCancelled()

    if subscription.end_date >= today:
        raise SubscriptionNotExpired()

    latest = subscription_latest_get(trainee_id=trainee.pk)

    if latest is None or latest.pk != subscription.pk:
        raise SubscriptionNotLatest()

    days_since_expiration = (today - subscription.end_date).days

    coach_retained = (
        trainee.assigned_coach_id is not None
        and 1 <= days_since_expiration <= COACH_GRACE_DAYS
    )

    new_subscription = _subscription_create_record(
        trainee=trainee,
        start_date=today,
        actor=actor,
    )

    if not coach_retained:
        _coach_unassign(trainee=trainee, actor=actor)

    new_subscription.coach_retained = coach_retained

    return new_subscription


@transaction.atomic()
def subscription_cancel(*, subscription_id, actor, cancellation_reason):
    reason = (cancellation_reason or "").strip()
    if not reason:
        raise CancellationReasonRequired()

    trainee, subscription = _subscription_lock(subscription_id=subscription_id)
    today = timezone.localdate()

    if subscription.status == Subscription.Status.CANCELLED:
        raise SubscriptionAlreadyCancelled()
    if today > subscription.end_date:
        raise SubscriptionExpired()

    subscription.cancelled_at = timezone.now()
    subscription.cancelled_by = actor
    subscription.cancellation_reason = reason
    subscription.updated_by = actor

    subscription.save(
        update_fields=[
            "cancelled_at",
            "cancelled_by",
            "cancellation_reason",
            "updated_by",
            "updated_at",
        ]
    )

    _coach_unassign(trainee=trainee, actor=actor)
    return subscription


@transaction.atomic()
def coach_assign(*, trainee_id, coach_id, actor):
    trainee = _trainee_lock(trainee_id=trainee_id)

    if not trainee.user.is_active:
        raise InactiveTrainee()

    coach = _coach_lock(coach_id=coach_id)

    if not coach.user.is_active:
        raise InactiveCoach()

    if trainee.user.gender != coach.user.gender:
        raise CoachGenderMismatch()

    today = timezone.localdate()

    if not subscription_is_active(
        trainee_id=trainee.pk,
        on_date=today,
    ):
        raise ActiveSubscriptionRequired()

    availability = (
        coach_availability_list(filters={})
        .filter(pk=coach.pk)
        .first()
    )

    if trainee.assigned_coach_id == coach.pk:
        return trainee, availability.available_slots

    if availability.available_slots <= 0:
        raise CoachCapacityExceeded()

    trainee.assigned_coach = coach
    trainee.updated_by = actor

    trainee.save(
        update_fields=[
            "assigned_coach",
            "updated_by",
            "updated_at",
        ]
    )

    available_slots = availability.available_slots - 1
    return trainee, available_slots