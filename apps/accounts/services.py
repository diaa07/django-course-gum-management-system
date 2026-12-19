from datetime import date, timedelta
import secrets
import string

from django.contrib.auth import get_user_model, password_validation
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone
from rest_framework_simplejwt.token_blacklist.models import (
    BlacklistedToken,
    OutstandingToken,
)
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.exceptions import WrongPasswordError
from .models import (
    CoachProfile,
    CoachSpecialization,
    GenderChoices,
    RoleChoices,
    Specialization,
    TraineeProfile,
)

MAX_FAILED_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION = timedelta(minutes=15)
MIN_PASSWORD_LENGTH = 8
DEFAULT_MAX_COACH_TRAINEES = 10
TEMP_PASSWORD_LENGTH = 12
USER_EDITABLE_FIELDS = ("first_name", "last_name", "phone", "gender")
COACH_PROFILE_EDITABLE_FIELDS = ("bio", "years_of_experience", "photo")

User = get_user_model()


def _validate_password(password: str, user, field: str):
    try:
        password_validation.validate_password(password, user)
    except ValidationError as error:
        raise ValidationError({field: list(error.messages)}) from error


def _generate_temp_password(length: int = TEMP_PASSWORD_LENGTH) -> str:
    alphabet = string.ascii_letters + string.digits + "!@#$%"
    while True:
        password = "".join(secrets.choice(alphabet) for _ in range(length))
        if any(c.isalpha() for c in password) and any(c.isdigit() for c in password):
            return password


def _get_coach_profile(coach):
    profile = getattr(coach, "coach_profile", None)
    if not profile:
        profile = CoachProfile.objects.filter(user=coach).first()
    return profile


def _get_trainee_profile(trainee):
    profile = getattr(trainee, "trainee_profile", None)
    if not profile:
        profile = TraineeProfile.objects.filter(user=trainee).first()
    return profile


def _validate_coach_assignment(*, trainee_gender, assigned_coach):
    if assigned_coach is None:
        return

    if getattr(assigned_coach, "role", None) != RoleChoices.COACH:
        raise ValidationError({"assigned_coach": ["Assigned user must have the COACH role."]})

    if not getattr(assigned_coach, "is_active", False):
        raise ValidationError({"assigned_coach": ["Assigned coach account must be active."]})

    coach_gender = getattr(assigned_coach, "gender", None)
    if trainee_gender and coach_gender and trainee_gender != coach_gender:
        raise ValidationError(
            {"assigned_coach": ["Assigned coach gender must match the trainee's gender."]}
        )


def _validate_coach_capacity(*, assigned_coach, exclude_trainee_user_id=None):
    if assigned_coach is None:
        return

    coach_profile = _get_coach_profile(assigned_coach)
    max_capacity = getattr(coach_profile, "max_trainees", None) if coach_profile else None
    if max_capacity is None:
        max_capacity = DEFAULT_MAX_COACH_TRAINEES

    if max_capacity <= 0:
        raise ValidationError(
            {"assigned_coach": ["This coach cannot accept any trainees right now."]}
        )

    current_trainees_qs = TraineeProfile.objects.filter(assigned_coach=assigned_coach)
    if exclude_trainee_user_id is not None:
        current_trainees_qs = current_trainees_qs.exclude(user_id=exclude_trainee_user_id)

    current_count = current_trainees_qs.count()
    if current_count >= max_capacity:
        raise ValidationError(
            {"assigned_coach": ["Assigned coach has reached maximum trainee capacity."]}
        )


def login_failed(user):
    user.failed_login_attempts += 1
    if user.failed_login_attempts >= MAX_FAILED_LOGIN_ATTEMPTS:
        user.locked_until = timezone.now() + LOCKOUT_DURATION
    user.save(update_fields=["failed_login_attempts", "locked_until"])


def login_user(*, phone: str, password: str):
    clean_phone = (phone or "").strip()
    if not clean_phone or not password:
        raise ValidationError({"detail": "Phone and password are required."})

    user = User.objects.filter(phone=clean_phone).first()
    if not user:
        raise ValidationError({"detail": "Invalid phone or password."})

    now = timezone.now()
    if user.locked_until and user.locked_until > now:
        raise ValidationError(
            {
                "detail": "Account is temporarily locked. Please try again later.",
                "locked_until": user.locked_until,
            }
        )

    if user.locked_until and user.locked_until <= now:
        user.locked_until = None
        user.failed_login_attempts = 0
        user.save(update_fields=["failed_login_attempts", "locked_until"])

    if not user.check_password(password):
        login_failed(user)
        raise ValidationError({"detail": "Invalid phone or password."})

    if not user.is_active:
        raise ValidationError({"detail": "This account is inactive."})

    if user.failed_login_attempts != 0 or user.locked_until is not None:
        user.failed_login_attempts = 0
        user.locked_until = None
        user.save(update_fields=["failed_login_attempts", "locked_until"])

    refresh = RefreshToken.for_user(user)
    if hasattr(user, "token_version"):
        refresh["token_version"] = user.token_version

    return {
        "user": user,
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "must_change_password": user.must_change_password,
    }


def user_logout(user):
    for token in OutstandingToken.objects.filter(user=user):
        BlacklistedToken.objects.get_or_create(token=token)


@transaction.atomic
def user_password_change(user, old_password: str, new_password: str):
    if not user.check_password(old_password):
        raise WrongPasswordError()

    if old_password == new_password:
        raise ValidationError(
            {"new_password": ["New password must be different from the current password."]}
        )

    _validate_password(new_password, user, "new_password")

    user.set_password(new_password)
    user.must_change_password = False
    if hasattr(user, "token_version"):
        user.token_version += 1

    update_fields = ["password", "must_change_password"]
    if hasattr(user, "token_version"):
        update_fields.append("token_version")

    user.save(update_fields=update_fields)
    user_logout(user=user)
    return user


@transaction.atomic
def change_initial_password(*, user, current_temp_password: str, new_password: str):
    if not user or not getattr(user, "is_active", False):
        raise ValidationError({"detail": "Account is not active or not valid."})
    if not getattr(user, "must_change_password", False):
        raise ValidationError({"detail": "Password change is not allowed for this account."})
    if not user.check_password(current_temp_password):
        raise WrongPasswordError()
    if new_password == current_temp_password:
        raise ValidationError(
            {"new_password": ["New password must be different from the temporary password."]}
        )

    _validate_password(new_password, user, "new_password")

    user.set_password(new_password)
    user.must_change_password = False
    user.failed_login_attempts = 0
    user.locked_until = None
    if hasattr(user, "token_version"):
        user.token_version += 1

    update_fields = ["password", "must_change_password", "failed_login_attempts", "locked_until"]
    if hasattr(user, "token_version"):
        update_fields.append("token_version")

    user.save(update_fields=update_fields)
    user_logout(user=user)
    return user


@transaction.atomic
def reset_staff_password_by_owner(*, owner, staff):
    if (
        not owner
        or not getattr(owner, "is_active", False)
        or getattr(owner, "role", None) != RoleChoices.OWNER
    ):
        raise PermissionDenied("Only an active owner can reset a staff member's password.")

    if not staff or getattr(staff, "role", None) != RoleChoices.STAFF:
        raise ValidationError(
            {"user": ["Password reset by owner is only allowed for staff accounts."]}
        )

    temp_password = _generate_temp_password(TEMP_PASSWORD_LENGTH)
    staff.set_password(temp_password)
    staff.must_change_password = True
    staff.failed_login_attempts = 0
    staff.locked_until = None
    if hasattr(staff, "token_version"):
        staff.token_version += 1

    update_fields = ["password", "must_change_password", "failed_login_attempts", "locked_until"]
    if hasattr(staff, "token_version"):
        update_fields.append("token_version")

    staff.save(update_fields=update_fields)
    user_logout(user=staff)

    return {
        "user": staff,
        "temporary_password": temp_password,
        "must_change_password": staff.must_change_password,
    }


@transaction.atomic
def reset_coach_and_tranee_by_staff(*, staff, user):
    if (
        not staff
        or not getattr(staff, "is_active", False)
        or getattr(staff, "role", None) != RoleChoices.STAFF
    ):
        raise PermissionDenied(
            "Only an active staff member can reset a coach or trainee's password."
        )

    allowed_roles = [RoleChoices.COACH, RoleChoices.TRAINEE]
    if not user or getattr(user, "role", None) not in allowed_roles:
        raise ValidationError(
            {"user": ["Password reset by staff is only allowed for coach and trainee accounts."]}
        )

    temp_password = _generate_temp_password(TEMP_PASSWORD_LENGTH)
    user.set_password(temp_password)
    user.must_change_password = True
    user.failed_login_attempts = 0
    user.locked_until = None
    if hasattr(user, "token_version"):
        user.token_version += 1

    update_fields = ["password", "must_change_password", "failed_login_attempts", "locked_until"]
    if hasattr(user, "token_version"):
        update_fields.append("token_version")

    user.save(update_fields=update_fields)
    user_logout(user=user)

    return {
        "user": user,
        "temporary_password": temp_password,
        "must_change_password": user.must_change_password,
    }


@transaction.atomic
def create_staff_by_owner(
    owner,
    phone: str,
    first_name: str,
    last_name: str,
    gender: str,
):
    if (
        not owner
        or not getattr(owner, "is_active", False)
        or getattr(owner, "role", None) != RoleChoices.OWNER
    ):
        raise PermissionDenied("Only an active owner can create a staff account.")

    clean_phone = (phone or "").strip()
    clean_first_name = (first_name or "").strip()
    clean_last_name = (last_name or "").strip()
    clean_gender = (gender or "").strip()

    if not clean_phone:
        raise ValidationError({"phone": ["Phone number is required."]})
    if not clean_first_name:
        raise ValidationError({"first_name": ["First name is required."]})
    if not clean_last_name:
        raise ValidationError({"last_name": ["Last name is required."]})
    if clean_gender not in GenderChoices.values:
        raise ValidationError({"gender": ["Valid gender is required."]})
    if User.objects.filter(phone=clean_phone).exists():
        raise ValidationError({"phone": ["A user with this phone number already exists."]})

    temp_password = _generate_temp_password(TEMP_PASSWORD_LENGTH)

    staff = User.objects.create_user(
        phone=clean_phone,
        password=temp_password,
        first_name=clean_first_name,
        last_name=clean_last_name,
        role=RoleChoices.STAFF,
        gender=clean_gender,
        is_active=True,
        is_staff=False,
        is_superuser=False,
        must_change_password=True,
    )
    return {
        "user": staff,
        "temporary_password": temp_password,
        "must_change_password": staff.must_change_password,
    }


@transaction.atomic
def update_staff_by_owner(owner, staff, first_name=None, last_name=None, phone=None, gender=None):
    if (
        not owner
        or not getattr(owner, "is_active", False)
        or getattr(owner, "role", None) != RoleChoices.OWNER
    ):
        raise PermissionDenied("Only an active owner can update a staff account.")

    if not staff or getattr(staff, "role", None) != RoleChoices.STAFF:
        raise ValidationError({"user": ["Only a staff account can be updated by the owner."]})

    update_fields = []

    if first_name is not None:
        clean_first_name = first_name.strip()
        if not clean_first_name:
            raise ValidationError({"first_name": ["First name cannot be empty."]})
        staff.first_name = clean_first_name
        update_fields.append("first_name")

    if last_name is not None:
        clean_last_name = last_name.strip()
        if not clean_last_name:
            raise ValidationError({"last_name": ["Last name cannot be empty."]})
        staff.last_name = clean_last_name
        update_fields.append("last_name")

    if phone is not None:
        clean_phone = phone.strip()
        if not clean_phone:
            raise ValidationError({"phone": ["Phone number cannot be empty."]})
        if User.objects.filter(phone=clean_phone).exclude(id=staff.id).exists():
            raise ValidationError({"phone": ["A user with this phone number already exists."]})
        staff.phone = clean_phone
        update_fields.append("phone")

    if gender is not None:
        if gender not in GenderChoices.values:
            raise ValidationError({"gender": ["Valid gender is required."]})
        staff.gender = gender
        update_fields.append("gender")

    if not update_fields:
        return staff

    staff.full_clean()
    staff.save()
    return staff


@transaction.atomic
def deactivate_staff_by_owner(*, owner, staff):
    if (
        not owner
        or not getattr(owner, "is_active", False)
        or getattr(owner, "role", None) != RoleChoices.OWNER
    ):
        raise PermissionDenied("Only an active owner can deactivate a staff account.")

    if not staff or getattr(staff, "role", None) != RoleChoices.STAFF:
        raise ValidationError({"user": ["Only a staff account can be deactivated by the owner."]})

    if not getattr(staff, "is_active", False):
        raise ValidationError({"user": ["Staff account is already inactive."]})

    staff.is_active = False
    if hasattr(staff, "token_version"):
        staff.token_version += 1

    update_fields = ["is_active"]
    if hasattr(staff, "token_version"):
        update_fields.append("token_version")

    staff.save(update_fields=update_fields)
    user_logout(user=staff)
    return staff


@transaction.atomic
def reactivate_staff_by_owner(*, owner, staff):
    if (
        not owner
        or not getattr(owner, "is_active", False)
        or getattr(owner, "role", None) != RoleChoices.OWNER
    ):
        raise PermissionDenied("Only an active owner can reactivate a staff account.")

    if not staff or getattr(staff, "role", None) != RoleChoices.STAFF:
        raise ValidationError({"user": ["Only a staff account can be reactivated by the owner."]})

    if getattr(staff, "is_active", False):
        raise ValidationError({"user": ["Staff account is already active."]})

    staff.is_active = True
    staff.failed_login_attempts = 0
    staff.locked_until = None
    staff.save(update_fields=["is_active", "failed_login_attempts", "locked_until"])
    return staff


@transaction.atomic
def create_coach_by_staff(
    staff,
    phone: str,
    first_name: str,
    last_name: str,
    gender: str,
    years_of_experience: int = 0,
    bio: str = "",
    photo=None,
    specializations: list[int] | None = None,
):
    if (
        not staff
        or not getattr(staff, "is_active", False)
        or getattr(staff, "role", None) != RoleChoices.STAFF
    ):
        raise PermissionDenied("Only an active staff can create a coach account.")

    clean_phone = (phone or "").strip()
    clean_first_name = (first_name or "").strip()
    clean_last_name = (last_name or "").strip()
    clean_gender = (gender or "").strip()

    if not clean_phone:
        raise ValidationError({"phone": ["Phone number is required."]})
    if not clean_first_name:
        raise ValidationError({"first_name": ["First name is required."]})
    if not clean_last_name:
        raise ValidationError({"last_name": ["Last name is required."]})
    if clean_gender not in GenderChoices.values:
        raise ValidationError({"gender": ["Valid gender is required."]})
    if User.objects.filter(phone=clean_phone).exists():
        raise ValidationError({"phone": ["A user with this phone number already exists."]})

    validated_specializations = []
    if specializations:
        unique_ids = list(dict.fromkeys(specializations))
        validated_specializations = list(
            Specialization.objects.filter(id__in=unique_ids, is_active=True)
        )
        if len(validated_specializations) != len(unique_ids):
            raise ValidationError(
                {
                    "specializations": [
                        "Some of the provided specialization IDs are invalid or inactive."
                    ]
                }
            )

    temp_password = _generate_temp_password(TEMP_PASSWORD_LENGTH)

    coach = User.objects.create_user(
        phone=clean_phone,
        password=temp_password,
        first_name=clean_first_name,
        last_name=clean_last_name,
        role=RoleChoices.COACH,
        gender=clean_gender,
        is_active=True,
        is_staff=False,
        is_superuser=False,
        must_change_password=True,
    )
    coach_profile = CoachProfile.objects.create(
        user=coach,
        years_of_experience=years_of_experience,
        bio=bio,
        photo=photo,
    )
    for specialization in validated_specializations:
        CoachSpecialization.objects.create(
            coach_profile=coach_profile,
            specialization=specialization,
        )

    return {
        "user": coach,
        "profile": coach_profile,
        "temporary_password": temp_password,
        "must_change_password": coach.must_change_password,
    }


@transaction.atomic
def create_trainee_by_staff(
    staff,
    phone: str,
    first_name: str,
    last_name: str,
    birth_date: date,
    gender: str,
    assigned_coach=None,
):
    if (
        not staff
        or not getattr(staff, "is_active", False)
        or getattr(staff, "role", None) != RoleChoices.STAFF
    ):
        raise PermissionDenied("Only an active staff can create a trainee account.")

    clean_phone = (phone or "").strip()
    clean_first_name = (first_name or "").strip()
    clean_last_name = (last_name or "").strip()
    clean_gender = (gender or "").strip()

    if not clean_phone:
        raise ValidationError({"phone": ["Phone number is required."]})
    if not clean_first_name:
        raise ValidationError({"first_name": ["First name is required."]})
    if not clean_last_name:
        raise ValidationError({"last_name": ["Last name is required."]})
    if clean_gender not in GenderChoices.values:
        raise ValidationError({"gender": ["Valid gender is required."]})
    if not birth_date:
        raise ValidationError({"birth_date": ["Birth date is required."]})
    if User.objects.filter(phone=clean_phone).exists():
        raise ValidationError({"phone": ["A user with this phone number already exists."]})

    if assigned_coach is not None:
        _validate_coach_assignment(
            trainee_gender=clean_gender,
            assigned_coach=assigned_coach,
        )
        _validate_coach_capacity(assigned_coach=assigned_coach)

    temp_password = _generate_temp_password(TEMP_PASSWORD_LENGTH)

    trainee = User.objects.create_user(
        phone=clean_phone,
        password=temp_password,
        first_name=clean_first_name,
        last_name=clean_last_name,
        role=RoleChoices.TRAINEE,
        gender=clean_gender,
        is_active=True,
        is_staff=False,
        is_superuser=False,
        must_change_password=True,
    )
    trainee_profile = TraineeProfile.objects.create(
        user=trainee,
        birth_date=birth_date,
        assigned_coach=assigned_coach,
    )

    return {
        "user": trainee,
        "profile": trainee_profile,
        "temporary_password": temp_password,
        "must_change_password": trainee.must_change_password,
    }


@transaction.atomic
def update_coach_by_staff(
    staff,
    coach,
    first_name=None,
    last_name=None,
    phone=None,
    gender=None,
    years_of_experience=None,
    bio=None,
    photo=None,
    specializations=None,
):
    if (
        not staff
        or not getattr(staff, "is_active", False)
        or getattr(staff, "role", None) != RoleChoices.STAFF
    ):
        raise PermissionDenied("Only an active staff can update a coach account.")

    if not coach or getattr(coach, "role", None) != RoleChoices.COACH:
        raise ValidationError({"user": ["Target user must be a COACH account."]})

    coach_profile = _get_coach_profile(coach)
    if not coach_profile:
        coach_profile = CoachProfile.objects.create(user=coach)

    user_updated_fields = []
    profile_updated_fields = []

    if first_name is not None:
        clean_first_name = first_name.strip()
        if not clean_first_name:
            raise ValidationError({"first_name": ["First name cannot be empty."]})
        coach.first_name = clean_first_name
        user_updated_fields.append("first_name")

    if last_name is not None:
        clean_last_name = last_name.strip()
        if not clean_last_name:
            raise ValidationError({"last_name": ["Last name cannot be empty."]})
        coach.last_name = clean_last_name
        user_updated_fields.append("last_name")

    if phone is not None:
        clean_phone = phone.strip()
        if not clean_phone:
            raise ValidationError({"phone": ["Phone number cannot be empty."]})
        if User.objects.filter(phone=clean_phone).exclude(id=coach.id).exists():
            raise ValidationError({"phone": ["A user with this phone number already exists."]})
        coach.phone = clean_phone
        user_updated_fields.append("phone")

    if gender is not None:
        if gender not in GenderChoices.values:
            raise ValidationError({"gender": ["Valid gender is required."]})
        if gender != coach.gender and TraineeProfile.objects.filter(assigned_coach=coach).exists():
            raise ValidationError(
                {"gender": ["Cannot change coach gender while trainees are assigned."]}
            )
        coach.gender = gender
        user_updated_fields.append("gender")

    if years_of_experience is not None:
        if years_of_experience < 0:
            raise ValidationError({"years_of_experience": ["Experience years cannot be negative."]})
        coach_profile.years_of_experience = years_of_experience
        profile_updated_fields.append("years_of_experience")

    if bio is not None:
        coach_profile.bio = bio.strip()
        profile_updated_fields.append("bio")

    if photo is not None:
        coach_profile.photo = photo
        profile_updated_fields.append("photo")

    validated_specializations = None
    if specializations is not None:
        unique_ids = list(dict.fromkeys(specializations))
        validated_specializations = list(
            Specialization.objects.filter(id__in=unique_ids, is_active=True)
        )
        if len(validated_specializations) != len(unique_ids):
            raise ValidationError(
                {
                    "specializations": [
                        "Some of the provided specialization IDs are invalid or inactive."
                    ]
                }
            )

    if user_updated_fields:
        coach.full_clean()
        coach.save()

    if profile_updated_fields:
        coach_profile.full_clean()
        coach_profile.save()

    if validated_specializations is not None:
        CoachSpecialization.objects.filter(coach_profile=coach_profile).delete()
        for specialization in validated_specializations:
            CoachSpecialization.objects.create(
                coach_profile=coach_profile,
                specialization=specialization,
            )

    return {
        "user": coach,
        "profile": coach_profile,
    }


@transaction.atomic
def updated_tranee_by_staff(
    staff,
    tranee,
    first_name=None,
    last_name=None,
    phone=None,
    gender: str | None = None,
    birth_date: date | None = None,
    assigned_coach=None,
    update_assigned_coach: bool = False,
):
    if (
        not staff
        or not getattr(staff, "is_active", False)
        or getattr(staff, "role", None) != RoleChoices.STAFF
    ):
        raise PermissionDenied("Only an active staff can update a trainee account.")

    if not tranee or getattr(tranee, "role", None) != RoleChoices.TRAINEE:
        raise ValidationError({"user": ["Target user must be a TRAINEE account."]})

    tranee_profile = _get_trainee_profile(tranee)
    if not tranee_profile:
        raise ValidationError({"profile": ["Trainee profile not found."]})

    user_updated_fields = []
    profile_updated_fields = []

    if first_name is not None:
        clean_first_name = first_name.strip()
        if not clean_first_name:
            raise ValidationError({"first_name": ["First name cannot be empty."]})
        tranee.first_name = clean_first_name
        user_updated_fields.append("first_name")

    if last_name is not None:
        clean_last_name = last_name.strip()
        if not clean_last_name:
            raise ValidationError({"last_name": ["Last name cannot be empty."]})
        tranee.last_name = clean_last_name
        user_updated_fields.append("last_name")

    if phone is not None:
        clean_phone = phone.strip()
        if not clean_phone:
            raise ValidationError({"phone": ["Phone number cannot be empty."]})
        if User.objects.filter(phone=clean_phone).exclude(id=tranee.id).exists():
            raise ValidationError({"phone": ["A user with this phone number already exists."]})
        tranee.phone = clean_phone
        user_updated_fields.append("phone")

    target_coach = assigned_coach if update_assigned_coach else tranee_profile.assigned_coach
    target_gender = tranee.gender

    if gender is not None:
        if gender not in GenderChoices.values:
            raise ValidationError({"gender": ["Valid gender is required."]})
        target_gender = gender
        if target_coach is not None:
            _validate_coach_assignment(
                trainee_gender=target_gender,
                assigned_coach=target_coach,
            )
        tranee.gender = gender
        user_updated_fields.append("gender")

    if birth_date is not None:
        tranee_profile.birth_date = birth_date
        profile_updated_fields.append("birth_date")

    if update_assigned_coach:
        if assigned_coach is not None:
            _validate_coach_assignment(
                trainee_gender=target_gender,
                assigned_coach=assigned_coach,
            )
            if assigned_coach != tranee_profile.assigned_coach:
                _validate_coach_capacity(
                    assigned_coach=assigned_coach,
                    exclude_trainee_user_id=tranee.pk,
                )
        tranee_profile.assigned_coach = assigned_coach
        profile_updated_fields.append("assigned_coach")

    if user_updated_fields:
        tranee.full_clean()
        tranee.save()

    if profile_updated_fields:
        tranee_profile.full_clean()
        tranee_profile.save()

    return {
        "user": tranee,
        "profile": tranee_profile,
    }


@transaction.atomic
def assign_or_change_coach_by_staff(*, staff_user, trainee_user, coach_user):
    if (
        not staff_user
        or not getattr(staff_user, "is_active", False)
        or getattr(staff_user, "role", None) != RoleChoices.STAFF
    ):
        raise PermissionDenied(
            "Only an active STAFF member can assign or change a trainee's coach."
        )

    if not trainee_user or getattr(trainee_user, "role", None) != RoleChoices.TRAINEE:
        raise ValidationError({"user": ["Target user must be a TRAINEE account."]})

    if not getattr(trainee_user, "is_active", False):
        raise ValidationError({"user": ["Trainee account must be active."]})

    trainee_profile = _get_trainee_profile(trainee_user)
    if not trainee_profile:
        raise ValidationError({"profile": ["Trainee profile does not exist."]})

    if coach_user is not None:
        _validate_coach_assignment(
            trainee_gender=getattr(trainee_user, "gender", None),
            assigned_coach=coach_user,
        )
        if coach_user != trainee_profile.assigned_coach:
            _validate_coach_capacity(
                assigned_coach=coach_user,
                exclude_trainee_user_id=trainee_user.pk,
            )

    trainee_profile.assigned_coach = coach_user
    trainee_profile.full_clean()
    trainee_profile.save()

    return trainee_profile


@transaction.atomic
def deactivate_coach_by_staff(*, staff, coach):
    if (
        not staff
        or not getattr(staff, "is_active", False)
        or getattr(staff, "role", None) != RoleChoices.STAFF
    ):
        raise PermissionDenied("Only an active STAFF member can deactivate a coach account.")

    if not coach or getattr(coach, "role", None) != RoleChoices.COACH:
        raise ValidationError({"user": ["Target user must be a COACH account."]})

    if not getattr(coach, "is_active", False):
        raise ValidationError({"user": ["Coach account is already inactive."]})

    has_assigned_trainees = TraineeProfile.objects.filter(assigned_coach=coach).exists()
    if has_assigned_trainees:
        raise ValidationError(
            {"user": ["Cannot deactivate a coach who still has assigned trainees."]}
        )

    coach.is_active = False
    if hasattr(coach, "token_version"):
        coach.token_version += 1

    update_fields = ["is_active"]
    if hasattr(coach, "token_version"):
        update_fields.append("token_version")

    coach.save(update_fields=update_fields)
    user_logout(user=coach)
    return coach


@transaction.atomic
def reactivate_coach_by_staff(*, staff, coach):
    if (
        not staff
        or not getattr(staff, "is_active", False)
        or getattr(staff, "role", None) != RoleChoices.STAFF
    ):
        raise PermissionDenied("Only an active STAFF member can reactivate a coach account.")

    if not coach or getattr(coach, "role", None) != RoleChoices.COACH:
        raise ValidationError({"user": ["Target user must be a COACH account."]})

    if getattr(coach, "is_active", False):
        raise ValidationError({"user": ["Coach account is already active."]})

    coach.is_active = True
    coach.failed_login_attempts = 0
    coach.locked_until = None
    coach.save(update_fields=["is_active", "failed_login_attempts", "locked_until"])
    return coach


@transaction.atomic
def deactivate_trainee_by_staff(*, staff, trainee):
    if (
        not staff
        or not getattr(staff, "is_active", False)
        or getattr(staff, "role", None) != RoleChoices.STAFF
    ):
        raise PermissionDenied("Only an active STAFF member can deactivate a trainee account.")

    if not trainee or getattr(trainee, "role", None) != RoleChoices.TRAINEE:
        raise ValidationError({"user": ["Target user must be a TRAINEE account."]})

    if not getattr(trainee, "is_active", False):
        raise ValidationError({"user": ["Trainee account is already inactive."]})

    trainee_profile = _get_trainee_profile(trainee)
    if trainee_profile and trainee_profile.assigned_coach is not None:
        trainee_profile.assigned_coach = None
        trainee_profile.save(update_fields=["assigned_coach"])

    trainee.is_active = False
    if hasattr(trainee, "token_version"):
        trainee.token_version += 1

    update_fields = ["is_active"]
    if hasattr(trainee, "token_version"):
        update_fields.append("token_version")

    trainee.save(update_fields=update_fields)
    user_logout(user=trainee)
    return trainee


@transaction.atomic
def reactivate_trainee_by_staff(*, staff, trainee):
    if (
        not staff
        or not getattr(staff, "is_active", False)
        or getattr(staff, "role", None) != RoleChoices.STAFF
    ):
        raise PermissionDenied("Only an active STAFF member can reactivate a trainee account.")

    if not trainee or getattr(trainee, "role", None) != RoleChoices.TRAINEE:
        raise ValidationError({"user": ["Target user must be a TRAINEE account."]})

    if getattr(trainee, "is_active", False):
        raise ValidationError({"user": ["Trainee account is already active."]})

    trainee.is_active = True
    trainee.failed_login_attempts = 0
    trainee.locked_until = None
    trainee.save(update_fields=["is_active", "failed_login_attempts", "locked_until"])
    return trainee


@transaction.atomic
def set_coach_specializations_and_profile_by_staff(
    *,
    staff,
    coach,
    specialization_ids: list[int] | tuple[int, ...] | None = None,
    years_of_experience: int | None = None,
    bio: str | None = None,
    photo=None,
    update_photo: bool = False,
):
    if (
        not staff
        or not getattr(staff, "is_active", False)
        or getattr(staff, "role", None) != RoleChoices.STAFF
    ):
        raise PermissionDenied(
            "Only an active STAFF member can update a coach's specializations and profile."
        )

    if not coach or getattr(coach, "role", None) != RoleChoices.COACH:
        raise ValidationError({"user": ["Target user must be a COACH account."]})

    coach_profile = _get_coach_profile(coach)
    if not coach_profile:
        raise ValidationError({"profile": ["Coach profile does not exist."]})

    profile_updated_fields = []

    if years_of_experience is not None:
        if years_of_experience < 0:
            raise ValidationError({"years_of_experience": ["Experience years cannot be negative."]})
        coach_profile.years_of_experience = years_of_experience
        profile_updated_fields.append("years_of_experience")

    if bio is not None:
        coach_profile.bio = bio.strip()
        profile_updated_fields.append("bio")

    if update_photo:
        coach_profile.photo = photo
        profile_updated_fields.append("photo")

    specializations = None
    if specialization_ids is not None:
        unique_ids = list(dict.fromkeys(specialization_ids))
        specializations = list(
            Specialization.objects.filter(pk__in=unique_ids, is_active=True)
        )
        if len(specializations) != len(unique_ids):
            raise ValidationError(
                {"specialization_ids": ["One or more specializations are invalid or inactive."]}
            )

    if profile_updated_fields:
        coach_profile.full_clean()
        coach_profile.save()

    if specializations is not None:
        CoachSpecialization.objects.filter(coach_profile=coach_profile).delete()
        for spec in specializations:
            CoachSpecialization.objects.create(
                coach_profile=coach_profile,
                specialization=spec,
            )

    return {
        "user": coach,
        "profile": coach_profile,
    }