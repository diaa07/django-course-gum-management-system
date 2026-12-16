from rest_framework import serializers,status
from rest_framework.response import Response 
from rest_framework.views import APIView

from .models import Subscription


class SubscriptionCreateAPIView(APIView) :

    class InputSerializer(serializers.Serializer):
        trainee_id = serializers.IntegerField(min_value=1)

    class OutputSerializer(serializers.Serializer) : 
        id = serializers.IntegerField()
        trainee_id = serializers.IntegerField()
        start_date = serializers.DateField()
        end_date = serializers.DateField()
        status = serializers.ChoiceField(choices=Subscription.Status.choices)
