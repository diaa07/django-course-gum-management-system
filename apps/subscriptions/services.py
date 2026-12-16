from django.db import transaction
from django.utils import timezone

from apps.accounts.models import TraineeProfile
from .models import Subscription

from .exceptions import (
    ActiveSubscriptionExists,
    InactiveTrainee,
    TraineeNotFound,
)


@transaction.atomic() 
def subscription_create(*,trainee_id,actor) : 
    trainee = (
        TraineeProfile.objects.select_for_update().select_related("user").filter(pk=trainee_id).first()
    )

    if not trainee : 
        raise TraineeNotFound()
    if not trainee.user.is_active : 
        raise InactiveTrainee()

    
    


