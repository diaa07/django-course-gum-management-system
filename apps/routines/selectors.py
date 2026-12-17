from django.shortcuts import get_object_or_404

from apps.accounts.models import TraineeProfile, CoachProfile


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
