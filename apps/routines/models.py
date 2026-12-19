from apps.accounts.models import TraineeProfile, CoachProfile
from django.core.exceptions import ValidationError
from django.db import models


class WorkoutRoutine(models.Model):
    trainee = models.ForeignKey(
        TraineeProfile,
        on_delete=models.CASCADE,
        related_name="routines"
    )
    coach = models.ForeignKey(
        CoachProfile,
        on_delete=models.PROTECT,
        related_name="routines"
    )
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=300, default="", blank=True)
    weekly_rest_days = models.IntegerField()
    version = models.IntegerField(default=1)
    is_current = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(weekly_rest_days__gte=0),
                name="routine_rest_days_gte_0"
            ),
            models.CheckConstraint(
                condition=models.Q(weekly_rest_days__lte=6),
                name="routine_rest_days_lte_6"
            ),
            models.UniqueConstraint(
                fields=["trainee"],
                condition=models.Q(is_current=True),
                name="one_current_routine_per_trainee"
            )
        ]

    def __str__(self):
        return f"{self.coach}'s routine for {self.trainee}"


class WorkoutDay(models.Model):
    workout_routine = models.ForeignKey(
        WorkoutRoutine,
        on_delete=models.CASCADE,
        related_name="days"
    )
    name = models.CharField(max_length=100, default="", blank=True)
    order = models.IntegerField()

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(
                fields=["workout_routine", "order"],
                name="unique_day_order_per_routine"
            ),
            models.CheckConstraint(
                condition=models.Q(order__gt=0),
                name="workout_day_order_gt_0"
            )
        ]


class Exercise(models.Model):
    workout_day = models.ForeignKey(
        WorkoutDay,
        on_delete=models.CASCADE,
        related_name="exercises"
    )
    name = models.CharField(max_length=100)
    sets = models.IntegerField()
    reps = models.IntegerField()
    target_weight = models.DecimalField(max_digits=6, decimal_places=2)
    rest_seconds = models.IntegerField()
    notes = models.CharField(max_length=300, null=True, blank=True)
    order = models.IntegerField()

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(
                fields=["workout_day", "order"],
                name="unique_exercise_order_per_day"
            ),
            models.CheckConstraint(
                condition=models.Q(sets__gt=0),
                name="exercise_sets_gt_0"
            ),
            models.CheckConstraint(
                condition=models.Q(reps__gt=0),
                name="exercise_reps_gt_0"
            ),
            models.CheckConstraint(
                condition=models.Q(target_weight__gt=0),
                name="exercise_target_weight_gt_0"
            ),
            models.CheckConstraint(
                condition=models.Q(rest_seconds__gt=0),
                name="exercise_rest_seconds_gt_0"
            ),
            models.CheckConstraint(
                condition=models.Q(order__gt=0),
                name="exercise_order_gt_0"
            )
        ]


class ExerciseLog(models.Model):
    trainee = models.ForeignKey(
        TraineeProfile,
        on_delete=models.CASCADE,
        related_name="exercise_logs"
    )
    exercise = models.ForeignKey(
        Exercise,
        on_delete=models.PROTECT,
        related_name="logs"
    )
    actual_sets = models.IntegerField()
    actual_reps = models.IntegerField()
    actual_weight = models.DecimalField(max_digits=6, decimal_places=2)
    performed_on = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["-performed_on"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(actual_sets__gt=0),
                name="exercise_log_sets_gt_0"
            ),
            models.CheckConstraint(
                condition=models.Q(actual_reps__gt=0),
                name="exercise_log_reps_gt_0"
            ),
            models.CheckConstraint(
                condition=models.Q(actual_weight__gt=0),
                name="exercise_log_weight_gt_0"
            )
        ]

    def clean(self):
        super().clean()

        if self.exercise.workout_day.workout_routine.trainee != self.trainee:
            raise ValidationError(
                "This exercise doesn't belong to this trainee."
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
