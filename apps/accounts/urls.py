from django.urls import path

from .apis import (
    ChangePasswordAPIView,
    CoachAssignedTraineesAPIView,
    CoachListCreateAPIView,
    LoginAPIView,
    LogoutAPIView,
    MeAPIView,
    SpecializationListCreateAPIView,
    SpecializationStatusAPIView,
    StaffListCreateAPIView,
    TraineeListCreateAPIView,
    UserDetailUpdateAPIView,
    UserResetPasswordAPIView,
    UserToggleActiveAPIView,
)

urlpatterns = [
    path("auth/login/", LoginAPIView.as_view(), name="auth-login"),
    path("auth/logout/", LogoutAPIView.as_view(), name="auth-logout"),
    path("auth/change-password/", ChangePasswordAPIView.as_view(), name="auth-change-password"),
    path("me/", MeAPIView.as_view(), name="account-me"),
    path("staff/", StaffListCreateAPIView.as_view(), name="staff-list-create"),
    path("coaches/", CoachListCreateAPIView.as_view(), name="coach-list-create"),
    path("trainees/", TraineeListCreateAPIView.as_view(), name="trainee-list-create"),
    path("users/<int:user_id>/", UserDetailUpdateAPIView.as_view(), name="user-detail-update"),
    path("users/<int:user_id>/active/", UserToggleActiveAPIView.as_view(), name="user-toggle-active"),
    path("users/<int:user_id>/reset-password/", UserResetPasswordAPIView.as_view(), name="user-reset-password"),
    path("coach/trainees/", CoachAssignedTraineesAPIView.as_view(), name="coach-assigned-trainees"),
    path("specializations/", SpecializationListCreateAPIView.as_view(), name="specialization-list-create"),
    path("specializations/<int:spec_id>/active/", SpecializationStatusAPIView.as_view(), name="specialization-status"),
]