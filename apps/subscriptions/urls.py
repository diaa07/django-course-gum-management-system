from django.urls import path
from .apis import (
    SubscriptionCreateAPIView,
    SubscriptionRenewAPIView,
    SubscriptionCancelAPIView,
    TraineeSubscriptionListAPIView,
    SubscriptionRetrieveAPIView,
)

urlpatterns = [
    path(
        "subscriptions/",
        SubscriptionCreateAPIView.as_view(),
        name="subscription-create",
    ),
    path(
        "subscriptions/<int:pk>/renew/",
        SubscriptionRenewAPIView.as_view(),
        name="subscription-renew",
    ),
    path(
        "subscriptions/<int:pk>/cancel/",
        SubscriptionCancelAPIView.as_view(),
        name="subscription-cancel",
    ),
    path(
        "trainees/<int:trainee_id>/subscriptions/",
        TraineeSubscriptionListAPIView.as_view(),
        name="trainee-subscription-list",
    ),
    path(
        "subscriptions/<int:pk>/",
        SubscriptionRetrieveAPIView.as_view(),
        name="subscription-detail",
    ),
]
