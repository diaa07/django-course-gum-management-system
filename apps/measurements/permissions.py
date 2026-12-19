from rest_framework.permissions import BasePermission
from apps.accounts.models import RoleChoices
from apps.accounts.models import TraineeProfile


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
            return TraineeProfile.objects.filter(
                pk=trainee_id,
                assigned_coach__user_id=user.pk,
            ).exists()

        return False
