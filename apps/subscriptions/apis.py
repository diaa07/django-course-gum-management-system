from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Subscription

from .services import subscription_create, subscription_renew, subscription_cancel
from .permissions import IsStaff, IsStaffOrTraineeOwner,IsStaffOrSubscriptionOwner
from .selectors import subscription_list ,subscription_get
from apps.core.pagination import DefaultPagination, get_paginated_response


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


class SubscriptionRenewAPIView(APIView):
    permission_classes = [IsStaff]

    class OutputSerializer(serializers.Serializer):
        id = serializers.IntegerField()
        trainee_id = serializers.IntegerField()
        start_date = serializers.DateField()
        end_date = serializers.DateField()
        status = serializers.ChoiceField(choices=Subscription.Status.choices)
        coach_retained = serializers.BooleanField()

    def post(self, request, pk):
        data = subscription_renew(
            subscription_id=pk,
            actor=request.user,
        )
        output = self.OutputSerializer(data)

        return Response(output.data, status=status.HTTP_201_CREATED)


class SubscriptionCancelAPIView(APIView):
    permission_classes = [IsStaff]

    class InputSerializer(serializers.Serializer):
        cancellation_reason = serializers.CharField()

    class OutputSerializer(serializers.Serializer):
        id = serializers.IntegerField()
        status = serializers.ChoiceField(choices=Subscription.Status.choices)
        cancelled_at = serializers.DateTimeField()
        cancelled_by = serializers.IntegerField(source="cancelled_by_id")
        cancellation_reason = serializers.CharField()

    def post(self, request, pk):
        input_serializer = self.InputSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)
        validated_data = input_serializer.validated_data

        data = subscription_cancel(
            subscription_id=pk,
            actor=request.user,
            cancellation_reason=validated_data["cancellation_reason"],
        )

        output_serializer = self.OutputSerializer(data)

        return Response(output_serializer.data, status=status.HTTP_200_OK)


class TraineeSubscriptionListAPIView(APIView):
    permission_classes = [IsStaffOrTraineeOwner]

    class FilterSerializer(serializers.Serializer):
        status = serializers.ChoiceField(
            choices=Subscription.Status.choices, required=False
        )
        start_date_from = serializers.DateField(required=False)
        start_date_to = serializers.DateField(required=False)
        ordering = serializers.ChoiceField(
            choices=[
                "start_date",
                "-start_date",
                "end_date",
                "-end_date",
            ],
            required=False,
            default="-start_date",
        )

        def validate(self, attrs):
            start_date_from = attrs.get("start_date_from")
            start_date_to = attrs.get("start_date_to")

            if start_date_from and start_date_to and start_date_from > start_date_to:
                raise serializers.ValidationError(
                    "The start date range is invalid.",
                    code="invalid_date_range",
                )

            return attrs

    class OutputSerializer(serializers.Serializer):
        id = serializers.IntegerField()
        start_date = serializers.DateField()
        end_date = serializers.DateField()
        status = serializers.ChoiceField(choices=Subscription.Status.choices)

    class Pagination(DefaultPagination):
        pass

    def get(self, request, trainee_id):
        filters_serializer = self.FilterSerializer(data=request.query_params)
        filters_serializer.is_valid(raise_exception=True)
        sub_list = subscription_list(
            trainee_id=trainee_id, filters=filters_serializer.validated_data
        )

        return get_paginated_response(
            pagination_class=self.Pagination,
            serializer_class=self.OutputSerializer,
            queryset=sub_list,
            request=request,
            view=self,
        )

class SubscriptionRetrieveAPIView(APIView):
    permission_classes = [IsStaffOrSubscriptionOwner]

    class OutputSerializer(serializers.Serializer):
        id = serializers.IntegerField()
        trainee_id = serializers.IntegerField()
        start_date = serializers.DateField()
        end_date = serializers.DateField()
        status = serializers.ChoiceField(
            choices=Subscription.Status.choices
        )
        cancelled_at = serializers.DateTimeField(allow_null=True)
        cancellation_reason = serializers.CharField(allow_null=True)
        has_measurements = serializers.SerializerMethodField()

        def get_has_measurements(self, subscription):
            return hasattr(subscription, "body_measurement")

    def get(self, request, pk):
        subscription = subscription_get(subscription_id=pk)

        self.check_object_permissions(request, subscription)

        output_serializer = self.OutputSerializer(subscription)

        return Response(
            output_serializer.data,
            status=status.HTTP_200_OK,
        )