from django.db import models

from apps.accounts.models import TraineeProfile, CoachProfile


class WorkoutRoutine (models.Model):
    trainee = models.ForeignKey(
        TraineeProfile, on_delete=models.CASCADE, related_name="routines")
    coach = models.ForeignKey(
        CoachProfile, on_delete=models.PROTECT, related_name="routines")
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=300, default="", blank=True)
    weekly_rest_days = models.IntegerField()
    version = models.CharField(max_lenght=10, default="v1")
    is_current = models.BooleanField(default=False)


class WorkoutDay (models.Model):
    workout_routine = models.ForeignKey(
        WorkoutRoutine, on_delete=models.CASCADE, related_name="days")
    name = models.CharField(max_lenght=100, default="", blank=True)
    order = models.IntegerField()


class Exercise (models.Model):
    workout_day = models.ForeignKey(
        WorkoutDay, on_delete=models.CASCADE, related_name="exercises")
    name = models.CharField(max_length=100)
    sets = models.IntegerField()
    reps = models.IntegerField()
    target_weight = models.IntegerField()
    rest_seconds = models.IntegerField()
    notes = models.CharField(max_length=300)
    order = models.IntegerField()


class ExerciseLog (models.Model):
    trainee = models.ForeignKey(
        TraineeProfile, on_delete=models.CASCADE, related_name="exercise_logs")
    exercise = models.ForeignKey(
        Exercise, on_delete=models.PROTECT, related_name="logs")
    actual_sets = models.IntegerField()
    actual_reps = models.IntegerField()
    actual_weight = models.IntegerField()
    performed_at = models.DateField(auto_now_add=True)
