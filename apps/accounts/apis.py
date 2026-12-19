from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError as DjangoValidationError
from django.shortcuts import get_object_or_404
from rest_framework import serializers, status
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, BasePermission
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.exceptions import WrongPasswordError
from .models import (
    CoachProfile,
    GenderChoices,
    RoleChoices,
    Specialization,
    TraineeProfile,
)
from .selectors import (
    count_assigned_trainees_for_coach,
    get_current_user_profile,
    get_user_details,
    list_assigned_trainees_for_coach,
    list_available_specializations,
    list_coaches_by_staff,
    list_staff_accounts_by_owner,
    list_trainees_by_staff,
)
from .services import (
    assign_or_change_coach_by_staff,
    change_initial_password,
    create_coach_by_staff,
    create_staff_by_owner,
    create_trainee_by_staff,
    deactivate_coach_by_staff,
    deactivate_staff_by_owner,
    deactivate_trainee_by_staff,
    login_user,
    reactivate_coach_by_staff,
    reactivate_staff_by_owner,
    reactivate_trainee_by_staff,
    reset_coach_and_tranee_by_staff,
    reset_staff_password_by_owner,
    update_coach_by_staff,
    update_staff_by_owner,
    updated_tranee_by_staff,
    user_logout,
    user_password_change,
)

User = get_user_model()


# =========================
# Permissions
# =========================

class IsActiveAuthenticated(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, "is_active", False))


class IsActiveOwner(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and getattr(user, "is_active", False)
            and getattr(user, "role", None) == RoleChoices.OWNER
        )


class IsActiveStaff(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and getattr(user, "is_active", False)
            and getattr(user, "role", None) == RoleChoices.STAFF
        )


class IsActiveCoachOrStaff(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and getattr(user, "is_active", False)
            and getattr(user, "role", None) in {RoleChoices.COACH, RoleChoices.STAFF}
        )


# =========================
# Serializers
# =========================

class LoginSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=30)
    password = serializers.CharField(write_only=True)


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(required=False, allow_blank=True)


class TokenRefreshInputSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)


class InitialPasswordChangeSerializer(serializers.Serializer):
    current_temp_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)


class AdminResetPasswordSerializer(serializers.Serializer):
    user_id = serializers.IntegerField(min_value=1)


class SpecializationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialization
        fields = ["id", "name", "is_active"]


class CoachProfileSerializer(serializers.ModelSerializer):
    specializations = serializers.SerializerMethodField()

    class Meta:
        model = CoachProfile
        fields = [
            "years_of_experience",
            "bio",
            "photo",
            "max_trainees",
            "specializations",
        ]

    def get_specializations(self, obj):
        links = getattr(obj, "coach_specializations", None)
        if links is None:
            return []
        specs = [
            link.specialization
            for link in links.all()
            if getattr(link, "specialization", None) is not None
        ]
        return SpecializationSerializer(specs, many=True).data


class TraineeProfileSerializer(serializers.ModelSerializer):
    assigned_coach_name = serializers.SerializerMethodField()

    class Meta:
        model = TraineeProfile
        fields = [
            "birth_date",
            "assigned_coach",
            "assigned_coach_name",
        ]

    def get_assigned_coach_name(self, obj):
        coach = getattr(obj, "assigned_coach", None)
        if not coach:
            return None
        full_name = f"{getattr(coach, 'first_name', '')} {getattr(coach, 'last_name', '')}".strip()
        return full_name or getattr(coach, "phone", None)


class UserSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "phone",
            "first_name",
            "last_name",
            "role",
            "gender",
            "is_active",
            "must_change_password",
        ]


class CoachAccountSerializer(serializers.ModelSerializer):
    profile = CoachProfileSerializer(source="coach_profile", read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "phone",
            "first_name",
            "last_name",
            "role",
            "gender",
            "is_active",
            "must_change_password",
            "profile",
        ]


class TraineeAccountSerializer(serializers.ModelSerializer):
    profile = TraineeProfileSerializer(source="trainee_profile", read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "phone",
            "first_name",
            "last_name",
            "role",
            "gender",
            "is_active",
            "must_change_password",
            "profile",
        ]


class CurrentUserMeSerializer(serializers.Serializer):
    user = UserSummarySerializer()
    profile = serializers.SerializerMethodField()
    must_change_password = serializers.BooleanField()

    def get_profile(self, obj):
        user = obj.get("user")
        profile = obj.get("profile")
        if not profile or not user:
            return None
        if getattr(user, "role", None) == RoleChoices.COACH:
            return CoachProfileSerializer(profile).data
        if getattr(user, "role", None) == RoleChoices.TRAINEE:
            return TraineeProfileSerializer(profile).data
        return None


class UserDetailsSerializer(serializers.Serializer):
    user = UserSummarySerializer()
    profile = serializers.SerializerMethodField()
    age = serializers.IntegerField(required=False, allow_null=True)

    def get_profile(self, obj):
        user = obj.get("user")
        profile = obj.get("profile")
        if not profile or not user:
            return None
        if getattr(user, "role", None) == RoleChoices.COACH:
            return CoachProfileSerializer(profile).data
        if getattr(user, "role", None) == RoleChoices.TRAINEE:
            return TraineeProfileSerializer(profile).data
        return None


class StaffCreateSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=30)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    gender = serializers.ChoiceField(choices=GenderChoices.choices)


class StaffUpdateSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=150, required=False)
    last_name = serializers.CharField(max_length=150, required=False)
    phone = serializers.CharField(max_length=30, required=False)
    gender = serializers.ChoiceField(choices=GenderChoices.choices, required=False)


class CoachCreateSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=30)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    gender = serializers.ChoiceField(choices=GenderChoices.choices)
    years_of_experience = serializers.IntegerField(min_value=0, required=False, default=0)
    bio = serializers.CharField(required=False, allow_blank=True, default="")
    photo = serializers.ImageField(required=False, allow_null=True, default=None)
    specializations = serializers.ListField(
        child=serializers.IntegerField(min_value=1),
        required=False,
        allow_empty=True,
    )


class CoachUpdateSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=150, required=False)
    last_name = serializers.CharField(max_length=150, required=False)
    phone = serializers.CharField(max_length=30, required=False)
    gender = serializers.ChoiceField(choices=GenderChoices.choices, required=False)
    years_of_experience = serializers.IntegerField(min_value=0, required=False)
    bio = serializers.CharField(required=False, allow_blank=True)
    photo = serializers.ImageField(required=False, allow_null=True)
    specializations = serializers.ListField(
        child=serializers.IntegerField(min_value=1),
        required=False,
        allow_empty=True,
    )


class TraineeCreateSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=30)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    birth_date = serializers.DateField()
    gender = serializers.ChoiceField(choices=GenderChoices.choices)
    assigned_coach_id = serializers.IntegerField(min_value=1, required=False, allow_null=True)


class TraineeUpdateSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=150, required=False)
    last_name = serializers.CharField(max_length=150, required=False)
    phone = serializers.CharField(max_length=30, required=False)
    gender = serializers.ChoiceField(choices=GenderChoices.choices, required=False)
    birth_date = serializers.DateField(required=False)
    assigned_coach_id = serializers.IntegerField(min_value=1, required=False, allow_null=True)


class AssignCoachSerializer(serializers.Serializer):
    coach_id = serializers.IntegerField(min_value=1, allow_null=True)


# =========================
# Helpers & Base View
# =========================

def _parse_bool_query_param(request, name="is_active"):
    raw = request.query_params.get(name)
    if raw is None or raw == "":
        return None
    val = raw.strip().lower()
    if val in {"true", "1"}:
        return True
    if val in {"false", "0"}:
        return False
    raise DRFValidationError({name: ["Must be 'true' or 'false'."]})


def _ok(data=None, message="Success", status_code=status.HTTP_200_OK):
    return Response(
        {"success": True, "message": message, "data": data},
        status=status_code,
    )


def _err(message, errors=None, status_code=status.HTTP_400_BAD_REQUEST):
    return Response(
        {"success": False, "message": message, "errors": errors},
        status=status_code,
    )


def _get_coach_or_none(coach_id):
    return User.objects.filter(pk=coach_id, role=RoleChoices.COACH).first()


class BaseAccountsAPIView(APIView):
    def handle_exception(self, exc):
        if isinstance(exc, WrongPasswordError):
            return _err(
                message="Invalid current password.",
                errors={"old_password": ["Incorrect password."]},
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        if isinstance(exc, PermissionDenied):
            return _err(
                message=str(exc) or "Permission denied.",
                errors={"detail": [str(exc) or "Permission denied."]},
                status_code=status.HTTP_403_FORBIDDEN,
            )
        if isinstance(exc, DjangoValidationError):
            detail = exc.message_dict if hasattr(exc, "message_dict") else {"detail": exc.messages}
            http_status = status.HTTP_400_BAD_REQUEST
            if isinstance(detail, dict) and "locked_until" in detail:
                http_status = status.HTTP_429_TOO_MANY_REQUESTS
            return _err(
                message="Validation error.",
                errors=detail,
                status_code=http_status,
            )
        return super().handle_exception(exc)


# =========================
# Auth Views
# =========================

class LoginAPIView(BaseAccountsAPIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = login_user(
            phone=serializer.validated_data["phone"],
            password=serializer.validated_data["password"],
        )
        return _ok(
            data={
                "access": result["access"],
                "refresh": result["refresh"],
                "must_change_password": result["must_change_password"],
                "user": UserSummarySerializer(result["user"]).data,
            },
            message="Logged in successfully.",
        )


class TokenRefreshAPIView(BaseAccountsAPIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = TokenRefreshInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            refresh = RefreshToken(serializer.validated_data["refresh"])
            user = User.objects.filter(pk=refresh.get("user_id"), is_active=True).first()
            if not user:
                return _err(
                    message="User account is inactive or not found.",
                    errors={"detail": ["Invalid token user."]},
                    status_code=status.HTTP_401_UNAUTHORIZED,
                )
            if hasattr(user, "token_version") and refresh.get("token_version") != user.token_version:
                return _err(
                    message="Token has been revoked.",
                    errors={"detail": ["Token version mismatch."]},
                    status_code=status.HTTP_401_UNAUTHORIZED,
                )
            return _ok(
                data={"access": str(refresh.access_token)},
                message="Token refreshed successfully.",
            )
        except TokenError:
            return _err(
                message="Invalid or expired refresh token.",
                errors={"refresh": ["Invalid or expired token."]},
                status_code=status.HTTP_401_UNAUTHORIZED,
            )


class LogoutAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        refresh_raw = serializer.validated_data.get("refresh")
        if refresh_raw:
            try:
                token_obj = RefreshToken(refresh_raw)
                jti = token_obj.get("jti")
                if jti:
                    outstanding = OutstandingToken.objects.filter(jti=jti, user=request.user).first()
                    if outstanding:
                        BlacklistedToken.objects.get_or_create(token=outstanding)
            except TokenError:
                pass
        user_logout(user=request.user)
        return _ok(message="Logged out successfully.")


class PasswordChangeAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveAuthenticated]

    def post(self, request):
        serializer = PasswordChangeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user_password_change(
            user=request.user,
            old_password=serializer.validated_data["old_password"],
            new_password=serializer.validated_data["new_password"],
        )
        return _ok(message="Password changed successfully.")


class InitialPasswordChangeAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveAuthenticated]

    def post(self, request):
        serializer = InitialPasswordChangeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        change_initial_password(
            user=request.user,
            current_temp_password=serializer.validated_data["current_temp_password"],
            new_password=serializer.validated_data["new_password"],
        )
        return _ok(message="Initial password updated successfully.")


class OwnerResetStaffPasswordAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveOwner]

    def post(self, request):
        serializer = AdminResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        staff_user = get_object_or_404(User, pk=serializer.validated_data["user_id"])
        result = reset_staff_password_by_owner(owner=request.user, staff=staff_user)
        return _ok(
            data={
                "user": UserSummarySerializer(result["user"]).data,
                "temporary_password": result["temporary_password"],
                "must_change_password": result["must_change_password"],
            },
            message="Staff password reset successfully.",
        )


class StaffResetUserPasswordAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveStaff]

    def post(self, request):
        serializer = AdminResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        target_user = get_object_or_404(User, pk=serializer.validated_data["user_id"])
        result = reset_coach_and_tranee_by_staff(staff=request.user, user=target_user)
        return _ok(
            data={
                "user": UserSummarySerializer(result["user"]).data,
                "temporary_password": result["temporary_password"],
                "must_change_password": result["must_change_password"],
            },
            message="User password reset successfully.",
        )


# =========================
# User & Account Views
# =========================

class CurrentUserMeAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveAuthenticated]

    def get(self, request):
        payload = get_current_user_profile(user=request.user)
        return _ok(data=CurrentUserMeSerializer(payload).data)


class UserDetailsAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveAuthenticated]

    def get(self, request, user_id: int):
        payload = get_user_details(actor=request.user, target_user_id=user_id)
        if not payload:
            return _err(
                message="User not found.",
                errors={"user_id": ["User not found."]},
                status_code=status.HTTP_404_NOT_FOUND,
            )
        return _ok(data=UserDetailsSerializer(payload).data)


class StaffListCreateAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveOwner]

    def get(self, request):
        qs = list_staff_accounts_by_owner(
            owner=request.user,
            is_active=_parse_bool_query_param(request, "is_active"),
            search=request.query_params.get("search", ""),
        )
        return _ok(data=UserSummarySerializer(qs, many=True).data)

    def post(self, request):
        serializer = StaffCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = create_staff_by_owner(
            owner=request.user,
            phone=serializer.validated_data["phone"],
            first_name=serializer.validated_data["first_name"],
            last_name=serializer.validated_data["last_name"],
            gender=serializer.validated_data["gender"],
        )
        return _ok(
            data={
                "user": UserSummarySerializer(result["user"]).data,
                "temporary_password": result["temporary_password"],
                "must_change_password": result["must_change_password"],
            },
            message="Staff account created successfully.",
            status_code=status.HTTP_201_CREATED,
        )


class StaffDetailUpdateAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveOwner]

    def patch(self, request, user_id: int):
        staff_user = get_object_or_404(User, pk=user_id)
        serializer = StaffUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        updated = update_staff_by_owner(
            owner=request.user,
            staff=staff_user,
            first_name=serializer.validated_data.get("first_name"),
            last_name=serializer.validated_data.get("last_name"),
            phone=serializer.validated_data.get("phone"),
            gender=serializer.validated_data.get("gender"),
        )
        return _ok(data=UserSummarySerializer(updated).data, message="Staff account updated.")


class StaffDeactivateAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveOwner]

    def post(self, request, user_id: int):
        staff_user = get_object_or_404(User, pk=user_id)
        updated = deactivate_staff_by_owner(owner=request.user, staff=staff_user)
        return _ok(data=UserSummarySerializer(updated).data, message="Staff account deactivated.")


class StaffReactivateAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveOwner]

    def post(self, request, user_id: int):
        staff_user = get_object_or_404(User, pk=user_id)
        updated = reactivate_staff_by_owner(owner=request.user, staff=staff_user)
        return _ok(data=UserSummarySerializer(updated).data, message="Staff account reactivated.")


class CoachListCreateAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveStaff]
    parser_classes = [JSONParser, FormParser, MultiPartParser]

    def get(self, request):
        qs = list_coaches_by_staff(
            staff=request.user,
            is_active=_parse_bool_query_param(request, "is_active"),
            search=request.query_params.get("search", ""),
        )
        return _ok(data=CoachAccountSerializer(qs, many=True).data)

    def post(self, request):
        serializer = CoachCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = create_coach_by_staff(
            staff=request.user,
            phone=serializer.validated_data["phone"],
            first_name=serializer.validated_data["first_name"],
            last_name=serializer.validated_data["last_name"],
            gender=serializer.validated_data["gender"],
            years_of_experience=serializer.validated_data.get("years_of_experience", 0),
            bio=serializer.validated_data.get("bio", ""),
            photo=serializer.validated_data.get("photo"),
            specializations=serializer.validated_data.get("specializations"),
        )
        return _ok(
            data={
                "user": CoachAccountSerializer(result["user"]).data,
                "temporary_password": result["temporary_password"],
                "must_change_password": result["must_change_password"],
            },
            message="Coach account created successfully.",
            status_code=status.HTTP_201_CREATED,
        )


class CoachDetailUpdateAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveStaff]
    parser_classes = [JSONParser, FormParser, MultiPartParser]

    def patch(self, request, user_id: int):
        coach_user = get_object_or_404(User, pk=user_id)
        serializer = CoachUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        result = update_coach_by_staff(
            staff=request.user,
            coach=coach_user,
            first_name=serializer.validated_data.get("first_name"),
            last_name=serializer.validated_data.get("last_name"),
            phone=serializer.validated_data.get("phone"),
            gender=serializer.validated_data.get("gender"),
            years_of_experience=serializer.validated_data.get("years_of_experience"),
            bio=serializer.validated_data.get("bio"),
            photo=serializer.validated_data.get("photo"),
            specializations=serializer.validated_data.get("specializations"),
        )
        return _ok(data=CoachAccountSerializer(result["user"]).data, message="Coach account updated.")


class CoachDeactivateAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveStaff]

    def post(self, request, user_id: int):
        coach_user = get_object_or_404(User, pk=user_id)
        updated = deactivate_coach_by_staff(staff=request.user, coach=coach_user)
        return _ok(data=UserSummarySerializer(updated).data, message="Coach account deactivated.")


class CoachReactivateAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveStaff]

    def post(self, request, user_id: int):
        coach_user = get_object_or_404(User, pk=user_id)
        updated = reactivate_coach_by_staff(staff=request.user, coach=coach_user)
        return _ok(data=UserSummarySerializer(updated).data, message="Coach account reactivated.")


class CoachAssignedTraineesAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveCoachOrStaff]

    def get(self, request, coach_id: int):
        coach_user = get_object_or_404(User, pk=coach_id)
        is_active = _parse_bool_query_param(request, "is_active")
        search = request.query_params.get("search", "")
        qs = list_assigned_trainees_for_coach(
            actor=request.user,
            coach=coach_user,
            is_active=is_active,
            search=search,
        )
        total_count = count_assigned_trainees_for_coach(
            actor=request.user,
            coach=coach_user,
            is_active=is_active,
        )
        return _ok(
            data={
                "count": total_count,
                "trainees": TraineeAccountSerializer(qs, many=True).data,
            }
        )


class TraineeListCreateAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveStaff]

    def get(self, request):
        qs = list_trainees_by_staff(
            staff=request.user,
            is_active=_parse_bool_query_param(request, "is_active"),
            search=request.query_params.get("search", ""),
        )
        return _ok(data=TraineeAccountSerializer(qs, many=True).data)

    def post(self, request):
        serializer = TraineeCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assigned_coach = None
        coach_id = serializer.validated_data.get("assigned_coach_id")
        if coach_id is not None:
            assigned_coach = _get_coach_or_none(coach_id)
            if not assigned_coach:
                return _err(
                    message="Assigned coach not found.",
                    errors={"assigned_coach_id": ["Coach does not exist."]},
                    status_code=status.HTTP_400_BAD_REQUEST,
                )
        result = create_trainee_by_staff(
            staff=request.user,
            phone=serializer.validated_data["phone"],
            first_name=serializer.validated_data["first_name"],
            last_name=serializer.validated_data["last_name"],
            birth_date=serializer.validated_data["birth_date"],
            gender=serializer.validated_data["gender"],
            assigned_coach=assigned_coach,
        )
        return _ok(
            data={
                "user": TraineeAccountSerializer(result["user"]).data,
                "temporary_password": result["temporary_password"],
                "must_change_password": result["must_change_password"],
            },
            message="Trainee account created successfully.",
            status_code=status.HTTP_201_CREATED,
        )


class TraineeDetailUpdateAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveStaff]

    def patch(self, request, user_id: int):
        trainee_user = get_object_or_404(User, pk=user_id)
        serializer = TraineeUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        update_coach_flag = "assigned_coach_id" in serializer.validated_data
        assigned_coach = None
        if update_coach_flag:
            coach_id = serializer.validated_data.get("assigned_coach_id")
            if coach_id is not None:
                assigned_coach = _get_coach_or_none(coach_id)
                if not assigned_coach:
                    return _err(
                        message="Assigned coach not found.",
                        errors={"assigned_coach_id": ["Coach does not exist."]},
                        status_code=status.HTTP_400_BAD_REQUEST,
                    )
        result = updated_tranee_by_staff(
            staff=request.user,
            tranee=trainee_user,
            first_name=serializer.validated_data.get("first_name"),
            last_name=serializer.validated_data.get("last_name"),
            phone=serializer.validated_data.get("phone"),
            gender=serializer.validated_data.get("gender"),
            birth_date=serializer.validated_data.get("birth_date"),
            assigned_coach=assigned_coach,
            update_assigned_coach=update_coach_flag,
        )
        return _ok(data=TraineeAccountSerializer(result["user"]).data, message="Trainee updated.")


class TraineeAssignCoachAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveStaff]

    def put(self, request, user_id: int):
        trainee_user = get_object_or_404(User, pk=user_id)
        serializer = AssignCoachSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        coach_id = serializer.validated_data.get("coach_id")
        coach_user = None
        if coach_id is not None:
            coach_user = _get_coach_or_none(coach_id)
            if not coach_user:
                return _err(
                    message="Coach not found.",
                    errors={"coach_id": ["Coach does not exist."]},
                    status_code=status.HTTP_400_BAD_REQUEST,
                )
        profile = assign_or_change_coach_by_staff(
            staff_user=request.user,
            trainee_user=trainee_user,
            coach_user=coach_user,
        )
        return _ok(
            data=TraineeProfileSerializer(profile).data,
            message="Coach assignment updated.",
        )


class TraineeDeactivateAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveStaff]

    def post(self, request, user_id: int):
        trainee_user = get_object_or_404(User, pk=user_id)
        updated = deactivate_trainee_by_staff(staff=request.user, trainee=trainee_user)
        return _ok(data=UserSummarySerializer(updated).data, message="Trainee account deactivated.")


class TraineeReactivateAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveStaff]

    def post(self, request, user_id: int):
        trainee_user = get_object_or_404(User, pk=user_id)
        updated = reactivate_trainee_by_staff(staff=request.user, trainee=trainee_user)
        return _ok(data=UserSummarySerializer(updated).data, message="Trainee account reactivated.")


class SpecializationListAPIView(BaseAccountsAPIView):
    permission_classes = [IsActiveAuthenticated]

    def get(self, request):
        qs = list_available_specializations(
            actor=request.user,
            include_inactive=_parse_bool_query_param(request, "include_inactive") or False,
            search=request.query_params.get("search", ""),
        )
        return _ok(data=SpecializationSerializer(qs, many=True).data)