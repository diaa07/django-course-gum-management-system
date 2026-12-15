from datetime import date

from django.contrib.auth import get_user_model
from django.db.models import Count, Q

from .exceptions import AccountNotFoundError, SpecializationNotFoundError
from .models import CoachProfile, Specialization, TraineeProfile
from .roles import COACH, OWNER, STAFF, TRAINEE

User = get_user_model()


def get_user_by_id(user_id):
    user = (
        User.objects.select_related("trainee_profile", "coach_profile")
        .filter(pk=user_id)
        .first()
    )
    if not user:
        raise AccountNotFoundError()
    return user


def get_user_by_phone(phone_number):
    user = (
        User.objects.select_related("trainee_profile", "coach_profile")
        .filter(phone_number=phone_number)
        .first()
    )
    if not user:
        raise AccountNotFoundError()
    return user


def phone_exists(phone_number, exclude_user_id=None):
    qs = User.objects.filter(phone_number=phone_number)
    if exclude_user_id is not None:
        qs = qs.exclude(pk=exclude_user_id)
    return qs.exists()


def owner_exists(exclude_user_id=None):
    qs = User.objects.filter(role=OWNER)
    if exclude_user_id is not None:
        qs = qs.exclude(pk=exclude_user_id)
    return qs.exists()


def list_staff_users():
    return User.objects.filter(role=STAFF).order_by("-created_at", "-id")


def list_coaches():
    return (
        User.objects.filter(role=COACH)
        .select_related("coach_profile")
        .prefetch_related("coach_profile__specializations")
        .annotate(
            assigned_trainees_count=Count(
                "assigned_trainees",
                filter=Q(assigned_traineesuseris_active=True),
                distinct=True,
            )
        )
        .order_by("-created_at", "-id")
    )


def list_trainees():
    return (
        TraineeProfile.objects.select_related("user", "assigned_coach")
        .order_by("-user__created_at", "-id")
    )


def list_assigned_trainees_for_coach(coach_user):
    return (
        TraineeProfile.objects.select_related("user")
        .filter(assigned_coach=coach_user, user__is_active=True)
        .order_by("-user__created_at", "-id")
    )


def coach_has_assigned_trainees(coach_user):
    return TraineeProfile.objects.filter(assigned_coach=coach_user).exists()


def get_specialization_by_id(specialization_id):
    specialization = Specialization.objects.filter(pk=specialization_id).first()
    if not specialization:
        raise SpecializationNotFoundError()
    return specialization


def list_specializations(only_active=False):
    qs = Specialization.objects.all()
    if only_active:
        qs = qs.filter(is_active=True)
    return qs.order_by("name", "id")


def calculate_age(birth_date, reference_date=None):
    if not birth_date:
        return None
    today = reference_date or date.today()
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return max(years, 0)