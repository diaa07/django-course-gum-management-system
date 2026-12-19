from django.contrib.auth import get_user_model
from django.db.models import Q,QuerySet
from django.core.exceptions import PermissionDenied
from . models import CoachProfile,CoachSpecialization,Specialization,TraineeProfile,RoleChoices
from datetime import date
from django.utils import timezone
User=get_user_model()

def list_staff_accounts_by_owner(
    *,
    owner,
    is_active,
    search,
) :
    if (
        not owner
        or not getattr(owner, "is_active", False)
        or getattr(owner, "role", None) != RoleChoices.OWNER
    ):
        raise PermissionDenied("Only an active staff can view staff accounts.")

    queryset = User.objects.filter(role="STAFF")

    if is_active is not None:
        queryset = queryset.filter(is_active=is_active)

    if search and search.strip():
        cleaned_search = search.strip()
        queryset = queryset.filter(
            Q(first_name__icontains=cleaned_search)
            | Q(last_name__icontains=cleaned_search)
            | Q(phone__icontains=cleaned_search)
        )

    return queryset.order_by("-id")    
def list_coaches_by_staff(
    *,
    staff,
    is_active,
    search
) :
    if (
        not staff
        or not getattr(staff, "is_active", False)
        or getattr(staff, "role", None) != RoleChoices.STAFF
    ):
        raise PermissionDenied("Only an active staff can view coach accounts.")

    queryset = (
        User.objects.filter(role="COACH")
        .select_related("coach_profile")
        .prefetch_related("coach_profile__coach_specializations__specialization")
    )

    if is_active is not None:
        queryset = queryset.filter(is_active=is_active)

    if search and search.strip():
        cleane_search = search.strip()
        queryset = queryset.filter(
            Q(first_name__icontains=cleane_search)
            | Q(last_name__icontains=cleane_search)
            | Q(phone__icontains=cleane_search)
        )

    return queryset.order_by("-id")


def list_trainees_by_staff(
    *,
    staff,
    is_active,
    search,
) :
    if (
        not staff
        or not getattr(staff, "is_active", False)
        or getattr(staff, "role", None) != RoleChoices.STAFF
    ):
        raise PermissionDenied("Only an active staff can view trainee accounts.")

    queryset = (
        User.objects.filter(role="TRAINEE")
        .select_related("trainee_profile", "trainee_profile__assigned_coach")
    )

    if is_active is not None:
        queryset = queryset.filter(is_active=is_active)

    if search and search.strip():
        cleaned_search = search.strip()
        queryset = queryset.filter(
            Q(first_name__icontains=cleaned_search)
            | Q(last_name__icontains=cleaned_search)
            | Q(phone__icontains=cleaned_search)
        )

    return queryset.order_by("-id")
def list_assigned_trainees_for_coach(
    *,
    actor,
    coach,
    is_active,
    search,
):
    if not actor or not getattr(actor, "is_active", False):
        raise PermissionDenied("Active authenticated user is required.")

    if not coach or getattr(coach, "role", None) != RoleChoices.COACH:   
        raise PermissionDenied("Target user must be a COACH account.")

    actor_role = getattr(actor, "role", None)

    if actor_role == RoleChoices.COACH:
        if actor.pk != coach.pk:
            raise PermissionDenied("A coach can only view trainees assigned to themselves.")
    elif actor_role != RoleChoices.STAFF:
        raise PermissionDenied("Only the assigned COACH or an active STAFF member can view these trainees.")

    queryset = (
        User.objects.filter(
            role=RoleChoices.TRAINEE,
            trainee_profile__assigned_coach=coach,
        )
        .select_related("trainee_profile", "trainee_profile__assigned_coach")
    )

    if is_active is not None:
        queryset = queryset.filter(is_active=is_active)

    if search and search.strip():
        cleane_search = search.strip()
        queryset = queryset.filter(
            Q(first_name__icontains=cleane_search)
            | Q(last_name__icontains=cleane_search)
            | Q(phone__icontains=cleane_search)
        )

    return queryset.order_by("-id")

def get_current_user_profile(*, user) :
    if not user or not getattr(user, "is_active", False):
        raise PermissionDenied("Active authenticated user is required.")

    role = getattr(user, "role", None)
    profile = None

    if role == RoleChoices.COACH:
        profile = (
            CoachProfile.objects.filter(user=user)
            .select_related("user")
            .prefetch_related("coach_specializations__specialization")
            .first()
        )
    elif role == RoleChoices.TRAINEE:
        profile = (
            TraineeProfile.objects.filter(user=user)
            .select_related("user", "assigned_coach")
            .first()
        )

    return {
        "user": user,
        "profile": profile,
        "must_change_password": getattr(user, "must_change_password", False),
    }



def calculate_trainee_age(*, birth_date , as_of_date=None) :
    
    if not birth_date:
        return None

    reference_date = as_of_date or timezone.localdate()

    age = reference_date.year - birth_date.year
    if (reference_date.month, reference_date.day) < (birth_date.month, birth_date.day):
        age -= 1

    return max(age, 0)

def count_assigned_trainees_for_coach(
    *,
    actor,
    coach,
    is_active,
):
    if not actor or not getattr(actor, "is_active", False):
        raise PermissionDenied("Active authenticated user is required.")

    if not coach or getattr(coach, "role", None) != RoleChoices.COACH:
        raise PermissionDenied("Target user must be a COACH account.")

    actor_role = getattr(actor, "role", None)

    if actor_role ==RoleChoices.COACH:
        if actor.pk != coach.pk:
            raise PermissionDenied("A coach can only view the count of trainees assigned to themselves.")
    elif actor_role != RoleChoices.STAFF:
        raise PermissionDenied("Only the assigned COACH or an active STAFF member can view trainee count.")

    queryset = User.objects.filter(
        role="TRAINEE",
        trainee_profile__assigned_coach=coach,
    )

    if is_active is not None:
        queryset = queryset.filter(is_active=is_active)

    return queryset.count()
def get_user_details(*, actor, target_user_id):
    if not actor or not getattr(actor, "is_active", False):
        raise PermissionDenied("Active authenticated user is required.")

    target_user = User.objects.filter(pk=target_user_id).first()
    if not target_user:
        return None

    actor_role = getattr(actor, "role", None)
    target_role = getattr(target_user, "role", None)

    is_self = actor.pk == target_user.pk
    can_view_as_owner = actor_role == RoleChoices.OWNER and target_role == RoleChoices.STAFF
    can_view_as_staff = actor_role == RoleChoices.STAFF and target_role in {RoleChoices.COACH, RoleChoices.TRAINEE}
    can_view_as_assigned_coach = (
        actor_role == RoleChoices.COACH
        and target_role ==  RoleChoices.TRAINEE
        and getattr(getattr(target_user, "trainee_profile", None), "assigned_coach_id", None)
        == actor.pk
    )

    if not (is_self or can_view_as_owner or can_view_as_staff or can_view_as_assigned_coach):
        raise PermissionDenied("You do not have permission to view this user's details.")

    profile = None
    extra = {}

    if target_role == RoleChoices.COACH:
        profile = (
            CoachProfile.objects.filter(user=target_user)
            .select_related("user")
            .prefetch_related("coach_specializations__specialization")
            .first()
        )
    elif target_role ==  RoleChoices.TRAINEE:
        profile = (
            TraineeProfile.objects.filter(user=target_user)
            .select_related("user", "assigned_coach")
            .first()
        )
        if profile and getattr(profile, "birth_date", None):
            extra["age"] = calculate_trainee_age(birth_date=profile.birth_date)

    return {
        "user": target_user,
        "profile": profile,
        **extra,
    }
def list_available_specializations(
    *,
    actor,
    include_inactive,
    search,
):
    if not actor or not getattr(actor, "is_active", False):
        raise PermissionDenied("Active authenticated user is required.")

    actor_role = getattr(actor, "role", None)

    if include_inactive and actor_role in {RoleChoices.STAFF, RoleChoices.OWNER}:
        queryset = Specialization.objects.all()
    else:
        queryset = Specialization.objects.filter(is_active=True)

    if search and search.strip():
        cleaned_search = search.strip()
        queryset = queryset.filter(
            Q(name__icontains=cleaned_search) 
        )

    return queryset.order_by("name")