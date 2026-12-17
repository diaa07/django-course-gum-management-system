from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from .serializers import WorkoutRoutineOutputSerializer, WorkoutRoutineCreateSerializer, WorkoutRoutineUpdateSerializer

from .selectors import coach_get_for_user
from .services import routine_create, routine_update


class RoutineCreateApiView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, trainee_id):
        input_serializer = WorkoutRoutineCreateSerializer(
            data=request.data
        )
        input_serializer.is_valid(raise_exception=True)

        coach = coach_get_for_user(user=request.user)

        routine = routine_create(
            trainee_id=trainee_id,
            coach=coach,
            data=input_serializer.validated_data,
        )

        output_serializer = WorkoutRoutineOutputSerializer(routine)

        return Response(
            {
                "status_code": status.HTTP_201_CREATED,
                "message": "Workout routine created successfully",
                "data": output_serializer.data,
                "errors": None,
            },
            status=status.HTTP_201_CREATED,
        )


class RoutineUpdateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, routine_id):

        input_serializer = WorkoutRoutineUpdateSerializer(
            data=request.data,
        )
        input_serializer.is_valid(raise_exception=True)

        coach = request.user.coach_profile

        routine = routine_update(
            routine_id=routine_id,
            coach=coach,
            data=input_serializer.validated_data,
        )

        output_serializer = WorkoutRoutineOutputSerializer(routine)

        return Response(
            {
                "status_code": status.HTTP_201_CREATED,
                "message": "تم إنشاء إصدار جديد من البرنامج بنجاح.",
                "data": output_serializer.data,
                "errors": None,
            },
            status=status.HTTP_201_CREATED,
        )
