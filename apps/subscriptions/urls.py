from django.urls import path 
from .apis import SubscriptionCreateAPIView

urlpatterns = [
    path(
        "subscriptions/",
        SubscriptionCreateAPIView.as_view(),
        name="subscription-create",
    ),
    ]