from django.db import transaction
from rest_framework.exceptions import PermissionDenied, ValidationError

from apps.routines.models import WorkoutRoutine, WorkoutDay, Exercise

from .selectors import trainee_get, trainee_get_for_update, routine_get_for_update


@transaction.atomic
def routine_create(*, trainee_id, coach, data):
    trainee = trainee_get_for_update(trainee_id=trainee_id)

    if trainee.assigned_coach_id != coach.pk:
        raise PermissionDenied("You are not assigned to this trainee")

    current_routine = WorkoutRoutine.object.filter(
        trainee=trainee,
        is_current=True
    ).first()

    if current_routine:
        current_routine.is_current = False
        current_routine.save(update_fields=["is_current"])

    routine = WorkoutRoutine.objects.create(
        trainee=trainee,
        coach=coach,
        name=data["name"],
        description=data.get("description", ""),
        weekly_rest_days=data["weekly_rest_days"],
        is_current=True,
        version=1
    )

    for day_data in data["days"]:
        exercises_data = day_data.pop("exercises")
        workout_day = WorkoutDay.objects.create(
            workout_routine=routine,
            name=day_data.get("name", ""),
            order=day_data["order"]
        )
        for exercise_data in exercises_data:
            Exercise.objects.create(
                workout_day=workout_day,
                **exercise_data
            )
    return routine


@transaction.atomic
def routine_update(*, routine_id):
    pass
