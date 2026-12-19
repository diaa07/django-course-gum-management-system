from datetime import timedelta

from django.utils import timezone
from rest_framework.permissions import BasePermission

from apps.accounts.models import RoleChoices, TraineeProfile
from apps.subscriptions.models import COACH_GRACE_DAYS


class CanViewTraineeMeasurements(BasePermission):
    def has_permission(self, request, view):
        user = request.user

        if not user.is_authenticated:
            return False

        if user.role == RoleChoices.STAFF:
            return True

        trainee_id = view.kwargs.get("trainee_id")

        if user.role == RoleChoices.TRAINEE:
            return user.pk == trainee_id

        if user.role == RoleChoices.COACH:
            today = timezone.localdate()
            grace_start = today - timedelta(days=COACH_GRACE_DAYS)

            return TraineeProfile.objects.filter(
                pk=trainee_id,
                assigned_coach__user_id=user.pk,
                subscriptions__cancelled_at__isnull=True,
                subscriptions__start_date__lte=today,
                subscriptions__end_date__gte=grace_start,
            ).exists()

        return False