from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .services import measurement_create, measurement_update
from .permissions import CanViewTraineeMeasurements
from .selectors import measurement_list
from apps.subscriptions.permissions import IsStaff
from apps.core.pagination import DefaultPagination, get_paginated_response
from decimal import Decimal

class MeasurementCreateAPIView(APIView):
    permission_classes = [IsStaff]

    class InputSerializer(serializers.Serializer):
        subscription_id = serializers.IntegerField(min_value=1)

        height = serializers.DecimalField(
            max_digits=5,
            decimal_places=2,
            min_value=Decimal("0.01"),
        )
        weight = serializers.DecimalField(
            max_digits=5,
            decimal_places=2,
            min_value=Decimal("0.01"),
        )

        chest = serializers.DecimalField(
            max_digits=5,
            decimal_places=2,
            min_value=Decimal("0.01"),
            required=False,
            allow_null=True,
        )
        waist = serializers.DecimalField(
            max_digits=5,
            decimal_places=2,
            min_value=Decimal("0.01"),
            required=False,
            allow_null=True,
        )
        arm = serializers.DecimalField(
            max_digits=5,
            decimal_places=2,
            min_value=Decimal("0.01"),
            required=False,
            allow_null=True,
        )
        thigh = serializers.DecimalField(
            max_digits=5,
            decimal_places=2,
            min_value=Decimal("0.01"),
            required=False,
            allow_null=True,
        )
        muscle_mass = serializers.DecimalField(
            max_digits=5,
            decimal_places=2,
            min_value=Decimal("0.01"),
            required=False,
            allow_null=True,
        )
        body_fat_percentage = serializers.DecimalField(
            max_digits=5,
            decimal_places=2,
            min_value=Decimal("0.00"),
            max_value=Decimal("100.00"),
            required=False,
            allow_null=True,
        )
    class OutputSerializer(serializers.Serializer):
        id = serializers.IntegerField()
        subscription_id = serializers.IntegerField()
        height = serializers.DecimalField(max_digits=5, decimal_places=2)
        weight = serializers.DecimalField(max_digits=5, decimal_places=2)
        chest = serializers.DecimalField(
            max_digits=5, decimal_places=2, allow_null=True
        )
        waist = serializers.DecimalField(
            max_digits=5, decimal_places=2, allow_null=True
        )
        arm = serializers.DecimalField(
            max_digits=5, decimal_places=2, allow_null=True
        )
        thigh = serializers.DecimalField(
            max_digits=5, decimal_places=2, allow_null=True
        )
        muscle_mass = serializers.DecimalField(
            max_digits=5, decimal_places=2, allow_null=True
        )
        body_fat_percentage = serializers.DecimalField(
            max_digits=5, decimal_places=2, allow_null=True
        )
        created_at = serializers.DateTimeField()
    def post(self, request):
        input_serializer = self.InputSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        measurement_data = dict(input_serializer.validated_data)
        subscription_id = measurement_data.pop("subscription_id")

        measurement = measurement_create(
            subscription_id=subscription_id,
            actor=request.user,
            data=measurement_data,
        )

        output_serializer = self.OutputSerializer(measurement)

        return Response(
            output_serializer.data,
            status=status.HTTP_201_CREATED,
        )

class MeasurementUpdateAPIView(APIView):
    permission_classes = [IsStaff]

    class InputSerializer(MeasurementCreateAPIView.InputSerializer):
        subscription_id = None

    class OutputSerializer(serializers.Serializer):
        id = serializers.IntegerField()
        subscription_id = serializers.IntegerField()

        height = serializers.DecimalField(
            max_digits=5, decimal_places=2
        )
        weight = serializers.DecimalField(
            max_digits=5, decimal_places=2
        )
        chest = serializers.DecimalField(
            max_digits=5, decimal_places=2, allow_null=True
        )
        waist = serializers.DecimalField(
            max_digits=5, decimal_places=2, allow_null=True
        )
        arm = serializers.DecimalField(
            max_digits=5, decimal_places=2, allow_null=True
        )
        thigh = serializers.DecimalField(
            max_digits=5, decimal_places=2, allow_null=True
        )
        muscle_mass = serializers.DecimalField(
            max_digits=5, decimal_places=2, allow_null=True
        )
        body_fat_percentage = serializers.DecimalField(
            max_digits=5, decimal_places=2, allow_null=True
        )

        updated_at = serializers.DateTimeField()
    def patch(self, request, pk):
        input_serializer = self.InputSerializer(
            data=request.data,
            partial=True,
        )
        input_serializer.is_valid(raise_exception=True)

        measurement = measurement_update(
            measurement_id=pk,
            actor=request.user,
            data=input_serializer.validated_data,
        )

        output_serializer = self.OutputSerializer(measurement)

        return Response(
            output_serializer.data,
            status=status.HTTP_200_OK,
        )


class TraineeMeasurementListAPIView(APIView):
    permission_classes = [CanViewTraineeMeasurements]

    class Pagination(DefaultPagination):
        pass

    OutputSerializer = MeasurementCreateAPIView.OutputSerializer

    def get(self, request, trainee_id):
        measurements = measurement_list(
            trainee_id=trainee_id,
        )

        return get_paginated_response(
            pagination_class=self.Pagination,
            serializer_class=self.OutputSerializer,
            queryset=measurements,
            request=request,
            view=self,
        )
