from django.shortcuts import get_object_or_404

from apps.accounts.models import TraineeProfile, CoachProfile, WorkoutRoutine, Exercise, WorkoutDay

from django.db.models import Prefetch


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


def current_routine_get(*, trainee_id):
    return (
        WorkoutRoutine.objects
        .filter(
            trainee_id=trainee_id,
            is_current=True,
        )
        .select_related(
            "coach__user",
        )
        .prefetch_related(
            Prefetch(
                "days",
                queryset=WorkoutDay.objects.order_by("order").prefetch_related(
                    Prefetch(
                        "exercises",
                        queryset=Exercise.objects.order_by("order"),
                    )
                ),
            )
        )
        .first()
    )


def routine_history_get(*, trainee_id):
    return (WorkoutRoutine.objects.filter(
        trainee_id=trainee_id
    ).order_by("-is_current", "-created_at"))


def routine_get(*, routine_id):
    queryset = (
        WorkoutRoutine.objects
        .select_related(
            "coach__user",
            "trainee__user",
            "trainee__assigned_coach",
        )
        .prefetch_related(
            Prefetch(
                "days",
                queryset=WorkoutDay.objects.order_by("order").prefetch_related(
                    Prefetch(
                        "exercises",
                        queryset=Exercise.objects.order_by("order")
                    )
                )
            )
        )
    )

    return get_object_or_404(queryset, pk=routine_id)
