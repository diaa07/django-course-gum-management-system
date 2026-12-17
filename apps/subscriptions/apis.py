from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Subscription

from .services import subscription_create
from .permissions import IsStaff 

class SubscriptionCreateAPIView(APIView):
    permission_classes = [IsStaff]
    class InputSerializer(serializers.Serializer):
        trainee_id = serializers.IntegerField(min_value=1)

    class OutputSerializer(serializers.Serializer):
        id = serializers.IntegerField()
        trainee_id = serializers.IntegerField()
        start_date = serializers.DateField()
        end_date = serializers.DateField()
        status = serializers.ChoiceField(choices=Subscription.Status.choices)

    def post(self, request):
        input_serializer = self.InputSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        validated_data = input_serializer.validated_data

        subscription = subscription_create(
            trainee_id=validated_data["trainee_id"],
            actor=request.user,
        )

        output_serializer = self.OutputSerializer(subscription)

        return Response(
            output_serializer.data,
            status=status.HTTP_201_CREATED,
        )
