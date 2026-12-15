from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.utils import timezone

from .exceptions import (
    AccountAlreadyActiveError,
    AccountAlreadyInactiveError,
    AccountTemporarilyLockedError,
    CoachHasAssignedTraineesError,
    GenderAssignmentConflictError,
    InvalidAccountDataError,
    InvalidCredentialsError,
    SingleOwnerViolationError,
)
from .models import CoachProfile, CoachSpecialization, Specialization, TraineeProfile
from .roles import COACH, OWNER, STAFF, TRAINEE
from .selectors import (
    coach_has_assigned_trainees,
    get_specialization_by_id,
    get_user_by_id,
    owner_exists,
    phone_exists,
)

User = get_user_model()

MAX_FAILED_LOGIN_ATTEMPTS = 5
LOCK_DURATION_MINUTES = 15


def _bump_token_version(user):
    user.token_version = (user.token_version or 0) + 1
    user.save(update_fields=["token_version"])


@transaction.atomic
def authenticate_user_by_phone(phone_number, password):
    user = (
        User.objects.select_for_update()
        .filter(phone_number=phone_number)
        .first()
    )
    if not user:
        raise InvalidCredentialsError()

    now = timezone.now()
    if user.locked_until and user.locked_until > now:
        raise AccountTemporarilyLockedError()

    if not user.is_active:
        raise InvalidCredentialsError()

    if not user.check_password(password):
        failed_attempts = (getattr(user, "failed_login_attempts", 0) or 0) + 1
        update_fields = ["failed_login_attempts"]

        if failed_attempts >= MAX_FAILED_LOGIN_ATTEMPTS:
            user.locked_until = now + timedelta(minutes=LOCK_DURATION_MINUTES)
            user.failed_login_attempts = 0
            update_fields.append("locked_until")
        else:
            user.failed_login_attempts = failed_attempts

        user.save(update_fields=update_fields)
        raise InvalidCredentialsError()

    if getattr(user, "failed_login_attempts", 0) or user.locked_until:
        user.failed_login_attempts = 0
        user.locked_until = None
        user.save(update_fields=["failed_login_attempts", "locked_until"])

    return user


@transaction.atomic
def change_password(user, current_password, new_password):
    if not user.check_password(current_password):
        raise InvalidCredentialsError()

    if len(new_password) < 8 or new_password == current_password:
        raise InvalidAccountDataError()

    user.set_password(new_password)
    if hasattr(user, "must_change_password"):
        user.must_change_password = False
        user.save(update_fields=["password", "must_change_password"])
    else:
        user.save(update_fields=["password"])

    _bump_token_version(user)
    return user


@transaction.atomic
def reset_user_password(target_user_id, temporary_password):
    user = get_user_by_id(target_user_id)
    if not temporary_password or len(temporary_password) < 8:
        raise InvalidAccountDataError()

    user.set_password(temporary_password)
    update_fields = ["password"]
    if hasattr(user, "must_change_password"):
        user.must_change_password = True
        update_fields.append("must_change_password")

    user.save(update_fields=update_fields)
    _bump_token_version(user)
    return user


@transaction.atomic
def revoke_user_sessions(user):
    _bump_token_version(user)
    return user


@transaction.atomic
def create_user_account(
    *,
    phone_number,
    password,
    role,
    full_name="",
    gender=None,
    is_active=True,
    must_change_password=True,
    birth_date=None,
    experience_years=None,
    bio="",
    photo=None,
    specialization_ids=None,
):
    if role not in (OWNER, STAFF, COACH, TRAINEE):
        raise InvalidAccountDataError()

    if phone_exists(phone_number):
        raise InvalidAccountDataError()

    if role == OWNER and owner_exists():
        raise SingleOwnerViolationError()

    if role == TRAINEE and not birth_date:
        raise InvalidAccountDataError()
    user_kwargs = {
        "phone_number": phone_number,
        "role": role,
        "is_active": is_active,
    }
    if hasattr(User, "full_name"):
        user_kwargs["full_name"] = full_name
    if gender is not None and hasattr(User, "gender"):
        user_kwargs["gender"] = gender
    if hasattr(User, "must_change_password"):
        user_kwargs["must_change_password"] = must_change_password

    try:
        user = User(**user_kwargs)
        user.set_password(password)
        user.full_clean()
        user.save()
    except IntegrityError as exc:
        if role == OWNER:
            raise SingleOwnerViolationError() from exc
        raise InvalidAccountDataError() from exc

    if role == TRAINEE:
        TraineeProfile.objects.create(
            user=user,
            birth_date=birth_date,
        )
    elif role == COACH:
        coach_kwargs = {"user": user}
        if experience_years is not None and hasattr(CoachProfile, "experience_years"):
            coach_kwargs["experience_years"] = experience_years
        if hasattr(CoachProfile, "bio"):
            coach_kwargs["bio"] = bio
        if photo is not None and hasattr(CoachProfile, "photo"):
            coach_kwargs["photo"] = photo

        coach_profile = CoachProfile.objects.create(**coach_kwargs)

        if specialization_ids:
            for spec_id in set(specialization_ids):
                spec = get_specialization_by_id(spec_id)
                CoachSpecialization.objects.get_or_create(
                    coach_profile=coach_profile,
                    specialization=spec,
                )

    return user


@transaction.atomic
def update_user_account(target_user_id, **data):
    user = get_user_by_id(target_user_id)

    if "phone_number" in data and data["phone_number"] != user.phone_number:
        if phone_exists(data["phone_number"], exclude_user_id=user.pk):
            raise InvalidAccountDataError()
        user.phone_number = data["phone_number"]

    if "full_name" in data and hasattr(user, "full_name"):
        user.full_name = data["full_name"]

    if "gender" in data and hasattr(user, "gender") and data["gender"] != user.gender:
        if user.role == TRAINEE and hasattr(user, "trainee_profile"):
            assigned_coach = getattr(user.trainee_profile, "assigned_coach", None)
            if assigned_coach and getattr(assigned_coach, "gender", None) not in (None, data["gender"]):
                raise GenderAssignmentConflictError()
        if user.role == COACH and coach_has_assigned_trainees(user):
            mismatched = TraineeProfile.objects.filter(
                assigned_coach=user
            ).exclude(user__gender=data["gender"]).exists()
            if mismatched:
                raise GenderAssignmentConflictError()
        user.gender = data["gender"]

    user.full_clean()
    user.save()

    if user.role == TRAINEE and "birth_date" in data and hasattr(user, "trainee_profile"):
        profile = user.trainee_profile
        profile.birth_date = data["birth_date"]
        profile.save(update_fields=["birth_date"])

    if user.role == COACH and hasattr(user, "coach_profile"):
        profile = user.coach_profile
        updated_fields = []
        for field in ("experience_years", "bio", "photo"):
            if field in data and hasattr(profile, field):
                setattr(profile, field, data[field])
                updated_fields.append(field)
        if updated_fields:
            profile.save(update_fields=updated_fields)

        if "specialization_ids" in data and data["specialization_ids"] is not None:
            CoachSpecialization.objects.filter(coach_profile=profile).delete()
            for spec_id in set(data["specialization_ids"]):
                spec = get_specialization_by_id(spec_id)
                CoachSpecialization.objects.create(
                    coach_profile=profile,
                    specialization=spec,
                )

    return user


@transaction.atomic
def set_user_active_status(target_user_id, is_active):
    user = get_user_by_id(target_user_id)
    if not is_active:
        if not user.is_active:
            raise AccountAlreadyInactiveError()
        if user.role == COACH and coach_has_assigned_trainees(user):
            raise CoachHasAssignedTraineesError()
        user.is_active = False
        user.save(update_fields=["is_active"])
        _bump_token_version(user)
    else:
        if user.is_active:
            raise AccountAlreadyActiveError()
        user.is_active = True
        user.save(update_fields=["is_active"])

    return user


@transaction.atomic
def create_specialization(name, description="", is_active=True):
    cleaned_name = (name or "").strip()
    if not cleaned_name:
        raise InvalidAccountDataError()
    return Specialization.objects.create(
        name=cleaned_name,
        description=description,
        is_active=is_active,
    )


@transaction.atomic
def toggle_specialization_status(specialization_id, is_active):
    specialization = get_specialization_by_id(specialization_id)
    specialization.is_active = is_active
    specialization.save(update_fields=["is_active"])
    return specialization