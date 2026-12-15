from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .roles import (
    COACH,
    OWNER,
    STAFF,
    TRAINEE,
    IsAuthenticatedActiveUser,
    IsCoach,
    IsOwner,
    IsOwnerOrStaff,
    IsStaff,
    PasswordChangeNotRequired,
)
from .selectors import (
    get_user_by_id,
    list_assigned_trainees_for_coach,
    list_coaches,
    list_specializations,
    list_staff_users,
    list_trainees,
)
from .serializers import (
    AssignedTraineeForCoachSerializer,
    ChangePasswordSerializer,
    CreateCoachSerializer,
    CreateStaffSerializer,
    CreateTraineeSerializer,
    LoginSerializer,
    ResetPasswordSerializer,
    SpecializationSerializer,
    ToggleActiveSerializer,
    UpdateUserSerializer,
    UserSummarySerializer,
)
from .services import (
    authenticate_user_by_phone,
    change_password,
    create_specialization,
    create_user_account,
    reset_user_password,
    revoke_user_sessions,
    set_user_active_status,
    toggle_specialization_status,
    update_user_account,
)


class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = authenticate_user_by_phone(
            phone_number=serializer.validated_data["phone_number"],
            password=serializer.validated_data["password"],
        )

        # هنا تربط توليد التوكن (مثلاً SimpleJWT مع تضمين token_version و role)
        return Response(
            {
                "message": "Login successful.",
                "must_change_password": getattr(user, "must_change_password", False),
                "user": UserSummarySerializer(user).data,
            },
            status=status.HTTP_200_OK,
        )


class LogoutAPIView(APIView):
    permission_classes = [IsAuthenticatedActiveUser]

    def post(self, request):
        revoke_user_sessions(request.user)
        return Response({"message": "Logged out successfully."}, status=status.HTTP_200_OK)


class ChangePasswordAPIView(APIView):
    permission_classes = [IsAuthenticatedActiveUser]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        change_password(
            user=request.user,
            current_password=serializer.validated_data["current_password"],
            new_password=serializer.validated_data["new_password"],
        )
        return Response(
            {"message": "Password changed successfully."},
            status=status.HTTP_200_OK,
        )


class MeAPIView(APIView):
    permission_classes = [IsAuthenticatedActiveUser]

    def get(self, request):
        user = get_user_by_id(request.user.pk)
        return Response(UserSummarySerializer(user).data, status=status.HTTP_200_OK)


class StaffListCreateAPIView(APIView):
    permission_classes = [IsAuthenticatedActiveUser, PasswordChangeNotRequired, IsOwner]

    def get(self, request):
        staff_qs = list_staff_users()
        return Response(UserSummarySerializer(staff_qs, many=True).data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = CreateStaffSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = create_user_account(
            role=STAFF,
            **serializer.validated_data,
        )
        return Response(UserSummarySerializer(user).data, status=status.HTTP_201_CREATED)


class CoachListCreateAPIView(APIView):
    permission_classes = [IsAuthenticatedActiveUser, PasswordChangeNotRequired, IsStaff]

    def get(self, request):
        coaches_qs = list_coaches()
        return Response(UserSummarySerializer(coaches_qs, many=True).data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = CreateCoachSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = create_user_account(
            role=COACH,
            **serializer.validated_data,
        )
        return Response(UserSummarySerializer(user).data, status=status.HTTP_201_CREATED)


class TraineeListCreateAPIView(APIView):
    permission_classes = [IsAuthenticatedActiveUser, PasswordChangeNotRequired, IsStaff]

    def get(self, request):
        trainees_qs = list_trainees()
        users = [profile.user for profile in trainees_qs]
        return Response(UserSummarySerializer(users, many=True).data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = CreateTraineeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = create_user_account(
            role=TRAINEE,
            **serializer.validated_data,
        )
        return Response(UserSummarySerializer(user).data, status=status.HTTP_201_CREATED)


class UserDetailUpdateAPIView(APIView):
    permission_classes = [IsAuthenticatedActiveUser, PasswordChangeNotRequired, IsOwnerOrStaff]

    def get(self, request, user_id):
        user = get_user_by_id(user_id)
        return Response(UserSummarySerializer(user).data, status=status.HTTP_200_OK)

    def patch(self, request, user_id):
        serializer = UpdateUserSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        user = update_user_account(user_id, **serializer.validated_data)
        return Response(UserSummarySerializer(user).data, status=status.HTTP_200_OK)


class UserToggleActiveAPIView(APIView):
    permission_classes = [IsAuthenticatedActiveUser, PasswordChangeNotRequired, IsOwnerOrStaff]

    def post(self, request, user_id):
        serializer = ToggleActiveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = set_user_active_status(
            target_user_id=user_id,
            is_active=serializer.validated_data["is_active"],
        )
        return Response(UserSummarySerializer(user).data, status=status.HTTP_200_OK)


class UserResetPasswordAPIView(APIView):
    permission_classes = [IsAuthenticatedActiveUser, PasswordChangeNotRequired, IsOwnerOrStaff]

    def post(self, request, user_id):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        reset_user_password(
            target_user_id=user_id,
            temporary_password=serializer.validated_data["temporary_password"],
        )
        return Response(
            {"message": "Temporary password set. User must change it on next login."},
            status=status.HTTP_200_OK,
        )


class CoachAssignedTraineesAPIView(APIView):
    permission_classes = [IsAuthenticatedActiveUser, PasswordChangeNotRequired, IsCoach]

    def get(self, request):
        profiles = list_assigned_trainees_for_coach(request.user)
        return Response(
            AssignedTraineeForCoachSerializer(profiles, many=True).data,
            status=status.HTTP_200_OK,
        )


class SpecializationListCreateAPIView(APIView):
    permission_classes = [IsAuthenticatedActiveUser, PasswordChangeNotRequired, IsStaff]

    def get(self, request):
        only_active = request.query_params.get("active_only") == "true"
        specs = list_specializations(only_active=only_active)
        return Response(SpecializationSerializer(specs, many=True).data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = SpecializationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        spec = create_specialization(
            name=serializer.validated_data["name"],
            description=serializer.validated_data.get("description", ""),
            is_active=serializer.validated_data.get("is_active", True),
        )
        return Response(SpecializationSerializer(spec).data, status=status.HTTP_201_CREATED)


class SpecializationStatusAPIView(APIView):
    permission_classes = [IsAuthenticatedActiveUser, PasswordChangeNotRequired, IsStaff]
    def patch(self, request, spec_id):
        serializer = ToggleActiveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        spec = toggle_specialization_status(
            specialization_id=spec_id,
            is_active=serializer.validated_data["is_active"],
        )
        return Response(SpecializationSerializer(spec).data, status=status.HTTP_200_OK)