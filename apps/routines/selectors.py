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


def routine_clone_structure(*, old_routine, new_routine):

    for old_day in old_routine.days.all():

        new_day = WorkoutDay.objects.create(
            workout_routine=new_routine,
            name=old_day.name,
            order=old_day.order,
        )

        for old_exercise in old_day.exercises.all():

            Exercise.objects.create(
                workout_day=new_day,
                name=old_exercise.name,
                sets=old_exercise.sets,
                reps=old_exercise.reps,
                target_weight=old_exercise.target_weight,
                rest_seconds=old_exercise.rest_seconds,
                notes=old_exercise.notes,
                order=old_exercise.order,
            )


@transaction.atomic
def routine_create_structure(*, routine, days_data):

    for day_data in days_data:

        exercises_data = day_data["exercises"]

        workout_day = WorkoutDay.objects.create(
            workout_routine=routine,
            name=day_data.get("name", ""),
            order=day_data["order"],
        )

        for exercise_data in exercises_data:

            Exercise.objects.create(
                workout_day=workout_day,
                **exercise_data,
            )


@transaction.atomic
def routine_update(*, routine_id, coach, data):

    old_routine = routine_get_for_update(
        routine_id=routine_id,
    )

    if not old_routine.is_current:
        raise HistoricalRoutineLocked()

    if old_routine.trainee.assigned_coach_id != coach.pk:
        raise PermissionDenied(
            "You are not assigned to this trainee."
        )

    old_routine.is_current = False
    old_routine.save(update_fields=["is_current"])

    new_routine = WorkoutRoutine.objects.create(
        trainee=old_routine.trainee,
        coach=coach,
        name=data.get("name", old_routine.name),
        description=data.get(
            "description",
            old_routine.description,
        ),
        weekly_rest_days=data.get(
            "weekly_rest_days",
            old_routine.weekly_rest_days,
        ),
        version=old_routine.version + 1,
        is_current=True,
    )

    if "days" in data:
        routine_create_structure(
            routine=new_routine,
            days_data=data["days"],
        )

    else:
        routine_clone_structure(
            old_routine=old_routine,
            new_routine=new_routine,
        )

    old_routine.is_current = False
    old_routine.save(update_fields=["is_current"])

    return new_routine
