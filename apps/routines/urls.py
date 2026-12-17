from django.urls import path

from .apis import RoutineCreateApiView, RoutineUpdateAPIView

urlpatterns = [
    path(
        "trainees/<int:trainee_id>/routines/",
        RoutineCreateApiView.as_view(),
        name="routine-create"
    ),
    path(
        "routines/<int:id>",
        RoutineUpdateAPIView.as_view(),
        name="routine-update"
    ),
]
