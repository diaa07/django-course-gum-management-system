from django.db import models

from apps.accounts.models import TraineeProfile, CoachProfile

from django.core.exceptions import ValidationError


class WorkoutRoutine (models.Model):
    trainee = models.ForeignKey(
        TraineeProfile, on_delete=models.CASCADE, related_name="routines")
    coach = models.ForeignKey(
        CoachProfile, on_delete=models.PROTECT, related_name="routines")
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=300, default="", blank=True)
    weekly_rest_days = models.IntegerField()
    version = models.IntegerField(default=1)
    is_current = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at",]
        constraints = [
            models.CheckConstraint(condition=models.Q(
                weekly_rest_days__gte=0), name="Rest days can't be negtive for workout routine"),
            models.CheckConstraint(condition=models.Q(
                weekly_rest_days__lte=6), name="Rest Days can't be more than 7 per week for workout routine"),
            models.UniqueConstraint(
                fields=["trainee"],
                condition=models.Q(is_current=True),
                name="one current routine per trainee"
            )
        ]

    def __str__(self):
        return f"{self.coach}'s routine for {self.trainee}"


class WorkoutDay (models.Model):
    workout_routine = models.ForeignKey(
        WorkoutRoutine, on_delete=models.CASCADE, related_name="days")
    name = models.CharField(max_length=100, default="", blank=True)
    order = models.IntegerField()

    class Meta:
        ordering = ["order",]
        constraints = [
            models.UniqueConstraint(
                fields=["workout_routine", "order", ],
                name="unique day order per workout routine"
            ),
            models.CheckConstraint(condition=models.Q(
                order__gt=0), name="The exercise order should be more than 0")
        ]


class Exercise (models.Model):
    workout_day = models.ForeignKey(
        WorkoutDay, on_delete=models.CASCADE, related_name="exercises")
    name = models.CharField(max_length=100)
    sets = models.IntegerField()
    reps = models.IntegerField()
    target_weight = models.DecimalField(max_digits=6, decimal_places=2)
    rest_seconds = models.IntegerField()
    notes = models.CharField(max_length=300, null=True, blank=True)
    order = models.IntegerField()

    class Meta:
        ordering = ["order",]
        constraints = [
            models.UniqueConstraint(
                fields=["workout_day", "order", ],
                name="unique exercise order per workout day"
            ),
            models.CheckConstraint(condition=models.Q(
                sets__gt=0), name="Sets count should be greater than 0"),
            models.CheckConstraint(condition=models.Q(
                reps__gt=0), name="Reps count should be greater than 0"),
            models.CheckConstraint(condition=models.Q(
                target_weight__gt=0), name="Target weight should be greater than 0"),
            models.CheckConstraint(condition=models.Q(
                rest_seconds__gt=0), name="Rest seconds count should be greater than 0"),
            models.CheckConstraint(condition=models.Q(
                order__gt=0), name="Order should be greater than 0"),
        ]


class ExerciseLog (models.Model):
    trainee = models.ForeignKey(
        TraineeProfile, on_delete=models.CASCADE, related_name="exercise_logs")
    exercise = models.ForeignKey(
        Exercise, on_delete=models.PROTECT, related_name="logs")
    actual_sets = models.IntegerField()
    actual_reps = models.IntegerField()
    actual_weight = models.DecimalField(max_digits=6, decimal_places=2)
    performed_on = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["-performed_on"]
        constraints = [
            models.CheckConstraint(condition=models.Q(
                actual_sets__gt=0), name="Sets count should be greater than 0"),
            models.CheckConstraint(condition=models.Q(
                actual_reps__gt=0), name="Reps count should be greater than 0"),
            models.CheckConstraint(condition=models.Q(
                actual_weight__gt=0), name="Weight should be greater than 0"),
        ]

    def clean(self):
        super().clean()
        if self.exercise.workout_day.workout_routine.trainee != self.trainee:
            raise ValidationError(
                "This exercise doesn't belong to this player"
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
