from rest_framework.permissions import BasePermission
from apps.accounts.models import RoleChoices

class IsStaff(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.role == RoleChoices.STAFF
        )


class IsStaffOrTraineeOwner(BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if request.user.role == RoleChoices.STAFF:
            return True

        if request.user.role == RoleChoices.TRAINEE:
            return request.user.pk == view.kwargs.get("trainee_id")
        return False


class IsStaffOrSubscriptionOwner(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in (
            RoleChoices.STAFF,
            RoleChoices.TRAINEE,
        )

    def has_object_permission(self, request, view, subscription):
        if request.user.role == RoleChoices.STAFF:
            return True
        return subscription.trainee_id == request.user.pk


class IsCoach(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == RoleChoices.COACH 

class IsTrainee(BasePermission) :
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == RoleChoices.TRAINEE
