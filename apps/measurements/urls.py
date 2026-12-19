from django.urls import path
from .apis import (
    MeasurementCreateAPIView,
    MeasurementUpdateAPIView,
    TraineeMeasurementListAPIView
)

urlpatterns = [
    path(
        "measurements/",
        MeasurementCreateAPIView.as_view(),
        name="measurement-create",
    ),
    path(
        "measurements/<int:pk>/",
        MeasurementUpdateAPIView.as_view(),
        name="measurement-update",
    ),
    path(
        "trainees/<int:trainee_id>/measurements/",
        TraineeMeasurementListAPIView.as_view(),
        name="trainee-measurement-list",
    ),
]
