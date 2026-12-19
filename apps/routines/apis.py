from django.http import Http404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from .serializers import WorkoutRoutineOutputSerializer, WorkoutRoutineCreateSerializer, WorkoutRoutineUpdateSerializer, CurrentRoutineOutputSerializer, RoutineHistorySerializer, WorkoutRoutineDetailSerializer

from .selectors import coach_get_for_user
from .services import routine_create, routine_update

from .selectors import trainee_get, current_routine_get, routine_history_get, routine_get


from apps.accounts.models import RoleChoices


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


class CurrentRoutineAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, trainee_id):
        try:
            trainee = trainee_get(trainee_id=trainee_id)
        except:
            raise Http404

        if request.user.role == RoleChoices.TRAINEE:
            if trainee.user_id != request.user.id:
                raise PermissionDenied(
                    "You can't view other trainee's routine")

        elif request.user.role == RoleChoices.COACH:
            coach = getattr(request.user, "coach_profile", None)

            if coach is None or trainee.assigned_coach_id != coach.pk:
                raise PermissionDenied(
                    "You can only view your trainees' routines")

        else:
            raise PermissionDenied(
                "You are not allowed to access workout routines")

        routine = current_routine_get(trainee_id=trainee.pk)

        data = (
            CurrentRoutineOutputSerializer(routine).data
            if routine is not None
            else None
        )

        return Response(
            {
                "status_code": status.HTTP_200_OK,
                "message": "Routine got successfully",
                "data": data,
                "errors": None
            },
            status=status.HTTP_200_OK
        )


class RoutineHistoryAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, trainee_id):
        try:
            trainee = trainee_get(trainee_id=trainee_id)
        except:
            raise Http404

        if request.user.role == RoleChoices.TRAINEE:
            if trainee.user_id != request.user.id:
                raise PermissionDenied(
                    "You can't view other trainee's routine history")

        elif request.user.role == RoleChoices.COACH:
            coach = getattr(request.user, "coach_profile", None)

            if coach is None or trainee.assigned_coach_id != coach.pk:
                raise PermissionDenied(
                    "You can only view your trainees' routine history")

        else:
            raise PermissionDenied(
                "You are not allowed to access routines history")

        routine = routine_history_get(trainee_id=trainee_id)

        data = (
            RoutineHistorySerializer({"results": routine}).data
            if routine is not None
            else None
        )

        return Response(
            {
                "status_code": status.HTTP_200_OK,
                "message": "Routine got successfully",
                "data": data,
                "errors": None
            },
            status=status.HTTP_200_OK
        )


class RoutineGetAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, routine_id):
        routine = routine_get(routine_id=routine_id)
        if request.user.role == RoleChoices.TRAINEE:
            if routine.trainee.user_id != request.user.id:
                raise PermissionDenied(
                    "You can't view other trainees' routines")
        elif request.user.role == RoleChoices.COACH:
            if routine.trainee.assigned_coach_id != request.user.id:
                raise PermissionDenied(
                    "You can't view other coaches' trainees' routines")
        else:
            raise PermissionDenied("You are not allowed to view this routine")

        serializer = WorkoutRoutineDetailSerializer(routine)

        return Response({
            "status_code": status.HTTP_200_OK,
            "message": "Routine retrived successfully",
            "data": serializer.data,
            "errors": None
        }, status=status.HTTP_200_OK)
