from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.core.models import AuditModel


class Subscription(AuditModel):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        EXPIRED = "EXPIRED", "Expired"
        CANCELLED = "CANCELLED", "Cancelled"

    trainee = models.ForeignKey(
        "accounts.TraineeProfile",
        on_delete=models.PROTECT,
        related_name="subscriptions",
    )

    start_date = models.DateField(editable=False)
    end_date = models.DateField(editable=False)

    cancelled_at = models.DateTimeField(blank=True, null=True)
    cancelled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="cancelled_subscriptions",
        blank=True,
        null=True,
    )

    cancellation_reason = models.TextField(blank=True, null=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(end_date__gt=models.F("start_date")),
                name="subscription_end_date_after_start_date",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(
                        cancelled_at__isnull=True,
                        cancelled_by__isnull=True,
                        cancellation_reason__isnull=True,
                    )
                    | (
                        models.Q(
                            cancelled_at__isnull=False,
                            cancelled_by__isnull=False,
                            cancellation_reason__isnull=False,
                        )
                        & ~models.Q(cancellation_reason="")
                    )
                ),
                name="subscription_cancellation_fields_consistent",
            ),
        ]

    def clean(self):
        super().clean()

        if self.start_date and self.end_date and self.end_date <= self.start_date:
            raise ValidationError({"end_date": _("End date must be after start date.")})

        if self.cancelled_at is not None:
            if self.cancelled_by_id is None:
                raise ValidationError(
                    {
                        "cancelled_by": _(
                            "A cancelled subscription requires a staff member."
                        )
                    }
                )

            if not (self.cancellation_reason or "").strip():
                raise ValidationError(
                    {"cancellation_reason": _("A cancellation reason is required.")}
                )

        elif self.cancelled_by_id is not None or self.cancellation_reason is not None:
            raise ValidationError(
                _(
                    "Cancellation details can only be provided "
                    "for a cancelled subscription."
                )
            )

    @property
    def status(self):
        if self.cancelled_at is not None:
            return self.Status.CANCELLED
        if timezone.localdate() > self.end_date:
            return self.Status.EXPIRED

        return self.Status.ACTIVE

    def __str__(self):
        return (
            f"Subscription #{self.pk} - "
            f"Trainee #{self.trainee_id} "
            f"({self.start_date} - {self.end_date})"
        )

positive_measurement = MinValueValidator(Decimal("0.01"))


class BodyMeasurement(AuditModel) : 
    
    subscription = models.OneToOneField(
        Subscription,
        on_delete= models.PROTECT,
        related_name= "body_measurement"
    )
    height = models.DecimalField(max_digits=5,decimal_places=2,
         validators= [positive_measurement])
    weight = models.DecimalField(max_digits=5,decimal_places=2,
         validators= [positive_measurement])

    chest = models.DecimalField(
        max_digits=5, decimal_places=2, blank=True, null=True,
        validators= [positive_measurement]
    )
    waist = models.DecimalField(
        max_digits=5, decimal_places=2, blank=True, null=True,
        validators= [positive_measurement]
    )
    arm = models.DecimalField(
        max_digits=5, decimal_places=2, blank=True, null=True,
        validators= [positive_measurement]
    )
    thigh = models.DecimalField(
        max_digits=5, decimal_places=2, blank=True, null=True,
        validators= [positive_measurement]
    )
    muscle_mass = models.DecimalField(
        max_digits=5, decimal_places=2, blank=True, null=True,
        validators= [positive_measurement]
    )
    body_fat_percentage = models.DecimalField(
        max_digits=5, decimal_places=2, blank=True, null=True,
        validators= [MinValueValidator(Decimal("0.00")),
        MaxValueValidator(Decimal("100.00")),]
    )

    class Meta : 
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    height__gt=0,
                    weight__gt=0,
                ),
                name="measurement_positive_height_weight",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    chest__gt=0,
                    waist__gt=0,
                    arm__gt=0,
                    thigh__gt=0,
                    muscle_mass__gt=0,
                ),
                name="measurement_positive_optional_values",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    body_fat_percentage__gte=0,
                    body_fat_percentage__lte=100,
                ),
                name="measurement_valid_body_fat_percentage",
            ),
        ]

    def __str__(self):
         return f"Body Measurement {self.pk} - Subscription {self.subscription_id}"

