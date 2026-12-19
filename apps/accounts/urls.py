from django.urls import path

from .apis import (
    CoachAssignedTraineesAPIView,
    CoachDeactivateAPIView,
    CoachDetailUpdateAPIView,
    CoachListCreateAPIView,
    CoachReactivateAPIView,
    CurrentUserMeAPIView,
    InitialPasswordChangeAPIView,
    LoginAPIView,
    LogoutAPIView,
    OwnerResetStaffPasswordAPIView,
    PasswordChangeAPIView,
    SpecializationListAPIView,
    StaffDeactivateAPIView,
    StaffDetailUpdateAPIView,
    StaffListCreateAPIView,
    StaffReactivateAPIView,
    StaffResetUserPasswordAPIView,
    TokenRefreshAPIView,
    TraineeAssignCoachAPIView,
    TraineeDeactivateAPIView,
    TraineeDetailUpdateAPIView,
    TraineeListCreateAPIView,
    TraineeReactivateAPIView,
    UserDetailsAPIView,
)

app_name = " accounts"

urlpatterns = [
    path("auth/login/", LoginAPIView.as_view(), name="auth-login"),
    path("auth/refresh/", TokenRefreshAPIView.as_view(), name="auth-refresh"),
    path("auth/logout/", LogoutAPIView.as_view(), name="auth-logout"),
    path("auth/password/change/", PasswordChangeAPIView.as_view(), name="auth-password-change"),
    path(
        "auth/password/initial-change/",
        InitialPasswordChangeAPIView.as_view(),
        name="auth-initial-password-change",
    ),
    path(
        "auth/password/reset/staff/",
        OwnerResetStaffPasswordAPIView.as_view(),
        name="auth-reset-staff-password",
    ),
    path(
        "auth/password/reset/user/",
        StaffResetUserPasswordAPIView.as_view(),
        name="auth-reset-user-password",
    ),
    path("users/me/", CurrentUserMeAPIView.as_view(), name="users-me"),
    path("users/<int:user_id>/", UserDetailsAPIView.as_view(), name="users-detail"),
    path("staff/", StaffListCreateAPIView.as_view(), name="staff-list-create"),
    path("staff/<int:user_id>/", StaffDetailUpdateAPIView.as_view(), name="staff-detail-update"),
    path("staff/<int:user_id>/deactivate/", StaffDeactivateAPIView.as_view(), name="staff-deactivate"),
    path("staff/<int:user_id>/reactivate/", StaffReactivateAPIView.as_view(), name="staff-reactivate"),
    path("coaches/", CoachListCreateAPIView.as_view(), name="coach-list-create"),
    path("coaches/<int:user_id>/", CoachDetailUpdateAPIView.as_view(), name="coach-detail-update"),
    path("coaches/<int:user_id>/deactivate/", CoachDeactivateAPIView.as_view(), name="coach-deactivate"),
    path("coaches/<int:user_id>/reactivate/", CoachReactivateAPIView.as_view(), name="coach-reactivate"),
    path(
        "coaches/<int:coach_id>/trainees/",
        CoachAssignedTraineesAPIView.as_view(),
        name="coach-assigned-trainees",
    ),
    path("trainees/", TraineeListCreateAPIView.as_view(), name="trainee-list-create"),
    path(
        "trainees/<int:user_id>/",
        TraineeDetailUpdateAPIView.as_view(),
        name="trainee-detail-update",
    ),
    path(
        "trainees/<int:user_id>/coach/",
        TraineeAssignCoachAPIView.as_view(),
        name="trainee-assign-coach",
    ),
    path(
        "trainees/<int:user_id>/deactivate/",
        TraineeDeactivateAPIView.as_view(),
        name="trainee-deactivate",
    ),
    path(
        "trainees/<int:user_id>/reactivate/",
        TraineeReactivateAPIView.as_view(),
        name="trainee-reactivate",
    ),
    path("specializations/", SpecializationListAPIView.as_view(), name="specializations-list"),
]