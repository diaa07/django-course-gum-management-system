from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Subscription

from .services import (
    subscription_create,
    subscription_renew,
    subscription_cancel,
    coach_assign,
)
from .permissions import (
    IsStaff,
    IsStaffOrTraineeOwner,
    IsStaffOrSubscriptionOwner,
    IsCoach,
    IsTrainee,
)
from .selectors import (
    subscription_list,
    subscription_get,
    coach_availability_list,
    my_trainee_list,
    my_trainee_get,
    my_coach_get,
)
from apps.core.pagination import DefaultPagination, get_paginated_response
from apps.accounts.models import GenderChoices
from django.utils import timezone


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
        cancellation_reason = serializers.CharField(
            required=False,
            allow_blank=True,
            default="",
        )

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
        status = serializers.ChoiceField(choices=Subscription.Status.choices)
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


class CoachAvailabilityAPIView(APIView):
    permission_classes = [IsStaff]

    class FilterSerializer(serializers.Serializer):
        gender = serializers.ChoiceField(choices=GenderChoices.choices, required=False)
        specialization_id = serializers.IntegerField(required=False, min_value=1)
        is_available = serializers.BooleanField(
            required=False,
            allow_null=True,
            default=None,
        )
        search = serializers.CharField(required=False)

    class Pagination(DefaultPagination):
        pass

    class OutputSerializer(serializers.Serializer):
        id = serializers.IntegerField(source="pk")
        full_name = serializers.CharField(source="user.full_name")
        gender = serializers.ChoiceField(
            source="user.gender",
            choices=GenderChoices.choices,
        )
        years_of_experience = serializers.IntegerField()
        max_capacity = serializers.IntegerField()
        trainees_count = serializers.IntegerField()
        available_slots = serializers.IntegerField()
        is_available = serializers.BooleanField()

    def get(self, request):
        filter_serilizer = self.FilterSerializer(data=request.query_params)
        filter_serilizer.is_valid(raise_exception=True)
        filter_data = filter_serilizer.validated_data

        coaches = coach_availability_list(filters=filter_data)

        return get_paginated_response(
            pagination_class=self.Pagination,
            serializer_class=self.OutputSerializer,
            queryset=coaches,
            request=request,
            view=self,
        )


class TraineeCoachAssignAPIView(APIView):
    permission_classes = [IsStaff]

    class InputSerializer(serializers.Serializer):
        coach_id = serializers.IntegerField(min_value=1)

    class OutputSerializer(serializers.Serializer):
        class CoachSerializer(serializers.Serializer):
            id = serializers.IntegerField(source="pk")
            full_name = serializers.CharField(source="user.full_name")

        trainee_id = serializers.IntegerField(source="pk")
        assigned_coach = CoachSerializer()
        available_slots = serializers.IntegerField()

    def put(self, request, trainee_id):
        input_serializer = self.InputSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        trainee, available_slots = coach_assign(
            trainee_id=trainee_id,
            coach_id=input_serializer.validated_data["coach_id"],
            actor=request.user,
        )

        output_serializer = self.OutputSerializer(
            {
                "pk": trainee.pk,
                "assigned_coach": trainee.assigned_coach,
                "available_slots": available_slots,
            }
        )

        return Response(
            output_serializer.data,
            status=status.HTTP_200_OK,
        )


class MyTraineeListAPIView(APIView):
    permission_classes = [IsCoach]

    class Pagination(DefaultPagination):
        pass

    class OutputSerializer(serializers.Serializer):
        id = serializers.IntegerField(source="pk")
        full_name = serializers.CharField(source="user.full_name")
        age = serializers.SerializerMethodField()
        gender = serializers.ChoiceField(
            source="user.gender",
            choices=GenderChoices.choices,
        )
        has_current_routine = serializers.BooleanField()

        def get_age(self, trainee):
            today = timezone.localdate()

            if trainee.birth_date is None:
                return None

            return today.year - trainee.birth_date.year

    def get(self, request):
        trainees = my_trainee_list(
            coach_user_id=request.user.pk,
        )

        return get_paginated_response(
            pagination_class=self.Pagination,
            serializer_class=self.OutputSerializer,
            queryset=trainees,
            request=request,
            view=self,
        )


class MyTraineeDetailAPIView(APIView):
    permission_classes = [IsCoach]

    class OutputSerializer(serializers.Serializer):
        id = serializers.IntegerField(source="pk")
        first_name = serializers.CharField(source="user.first_name")
        last_name = serializers.CharField(source="user.last_name")
        age = serializers.SerializerMethodField()
        gender = serializers.ChoiceField(
            source="user.gender",
            choices=GenderChoices.choices,
        )
        current_routine_id = serializers.IntegerField(allow_null=True)
        has_measurements = serializers.BooleanField()

        def get_age(self, trainee):
            today = timezone.localdate()

            if trainee.birth_date is None:
                return None

            return today.year - trainee.birth_date.year

    def get(self, request, trainee_id):
        trainee = my_trainee_get(
            coach_user_id=request.user.pk,
            trainee_id=trainee_id,
        )

        output_serializer = self.OutputSerializer(trainee)

        return Response(
            output_serializer.data,
            status=status.HTTP_200_OK,
        )


class MyCoachAPIView(APIView):
    permission_classes = [IsTrainee]

    class OutputSerializer(serializers.Serializer):
        class SpecializationSerializer(serializers.Serializer):
            id = serializers.IntegerField(source="specialization.id")
            name = serializers.CharField(source="specialization.name")

        id = serializers.IntegerField(source="pk")
        full_name = serializers.CharField(source="user.full_name")
        photo = serializers.CharField(allow_null=True)
        years_of_experience = serializers.IntegerField()
        bio = serializers.CharField(allow_blank=True)

        specializations = SpecializationSerializer(
            source="coach_specializations",
            many=True,
        )

    def get(self, request):
        coach = my_coach_get(
            trainee_user_id=request.user.pk,
        )

        if coach is None:
            return Response(None, status=status.HTTP_200_OK)

        output_serializer = self.OutputSerializer(coach)

        return Response(
            output_serializer.data,
            status=status.HTTP_200_OK,
        )
