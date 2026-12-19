from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.core.models import AuditModel


positive_measurement = MinValueValidator(Decimal("0.01"))


class BodyMeasurement(AuditModel) : 
    
    subscription = models.OneToOneField(
        "subscriptions.Subscription",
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
