from django.shortcuts import get_object_or_404

from apps.accounts.models import TraineeProfile, CoachProfile, WorkoutRoutine, Exercise, WorkoutDay

from rest_framework.exceptions import PermissionDenied

from .exceptions import HistoricalRoutineLocked, RoutineVersionConflict

from django.db import transaction


def trainee_get(*, trainee_id):
    return get_object_or_404(
        TraineeProfile.objects.select_related("assigned_coach"),
        pk=trainee_id
    )


def trainee_get_for_update(*, trainee_id):
    return get_object_or_404(
        TraineeProfile.objects.select_for_update(),
        pk=trainee_id,
    )


def coach_get_for_user(*, user):
    return get_object_or_404(
        CoachProfile,
        user=user
    )


def routine_get_for_update(*, routine_id):
    return get_object_or_404(
        WorkoutRoutine.objects.select_for_update().select_related(
            "trainee",
            "trainee__assigned_coach",
        ),
        pk=routine_id,
    )
