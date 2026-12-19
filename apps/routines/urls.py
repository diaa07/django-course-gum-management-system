from django.urls import path

from .apis import RoutineCreateApiView, RoutineUpdateAPIView, CurrentRoutineAPIView, RoutineHistoryAPIView

urlpatterns = [
    path(
        "trainees/<int:trainee_id>/routines/",
        RoutineCreateApiView.as_view(),
        name="routine-create"
    ),
    path(
        "routines/<int:id>/",
        RoutineUpdateAPIView.as_view(),
        name="routine-update"
    ),
    path(
        "trainees/<int:trainee_id>/routines/current/",
        CurrentRoutineAPIView.as_view(),
        name="current-routine"
    ),
    path(
        "trainees/<int:trainee_id>/routines/",
        RoutineHistoryAPIView.as_view(),
        name="routine-history"
    )
]
