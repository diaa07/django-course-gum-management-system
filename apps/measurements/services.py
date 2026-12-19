from django.db import transaction
from django.utils import timezone

from apps.subscriptions.models import Subscription
from apps.subscriptions.services import _subscription_lock

from .exceptions import (
    InactiveSubscription,
    MeasurementAlreadyExists,
    MeasurementLocked,
    MeasurementNotFound
)
from .models import BodyMeasurement


@transaction.atomic
def measurement_create(*, subscription_id, actor, data):
    trainee, subscription = _subscription_lock(
        subscription_id=subscription_id,
    )

    today = timezone.localdate()

    if subscription.status != Subscription.Status.ACTIVE:
        raise InactiveSubscription()

    if BodyMeasurement.objects.filter(subscription=subscription).exists():
        raise MeasurementAlreadyExists()

    measurement = BodyMeasurement.objects.create(
        subscription=subscription,
        created_by=actor,
        **data,
    )

    return measurement

@transaction.atomic
def measurement_update(*, measurement_id, actor, data):
    subscription_id = (
        BodyMeasurement.objects.filter(pk=measurement_id)
        .values_list("subscription_id", flat=True)
        .first()
    )

    if subscription_id is None:
        raise MeasurementNotFound()

    _, subscription = _subscription_lock(
        subscription_id=subscription_id,
    )

    measurement = (
        BodyMeasurement.objects.select_for_update()
        .filter(pk=measurement_id, subscription=subscription)
        .first()
    )

    if measurement is None:
        raise MeasurementNotFound()

    if subscription.status != Subscription.Status.ACTIVE:
        raise MeasurementLocked()

    for field, value in data.items():
        setattr(measurement, field, value)

    measurement.updated_by = actor
    measurement.save(
        update_fields=[*data.keys(), "updated_by", "updated_at"]
    )

    return measurement
