from django.db import models
from django.contrib.auth.base_user import BaseUserManager
from django.db.models import Q 
from core.models import AuditModel
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError

# Create your models here.
class RoleChoices(models.TextChoices):
    OWNER="OWNER","owner"
    STAFF="STAAF","staff"
    COATCH="COATCH","coatch"
    TRAINEE="TRAINEE","trainee"
class GenderChoices(models.TextChoices):
    MALE="MALE","male"
    FEAMLE="FEMALE","female"
class UserManager(BaseUserManager):
    use_in_migrations=True
    def _create_user(self,phone,password,**extra_fields):
        if not phone:
            raise ValueError(("A phone is required."))

        phone =str(phone)
        user = self.model(phone=phone,**extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_user(self, phone, password, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(phone, password, **extra_fields)
    
    def create_superuser(self, phone, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("role",RoleChoices.OWNER)
        return self._create_superuser(phone, password, **extra_fields)
class User(AbstractUser,AuditModel):
    username=None
    phone=models.CharField(
        max_length=15,
        unique=True,
        error_messages={"unique":"An account with this phone numberalready exists"}
    )
    gender=models.CharField(
        max_length=20,
        choices=GenderChoices.choices,
        blank=True,
    )
    role=models.CharField(
        max_length=20,
        choices=RoleChoices.choices,
    )
    must_change_password=models.BooleanField(default=True)
    failed_login_attempts=models.PositiveIntegerField(default=0)
    locked_until=models.DateTimeField(null=True,blank=True)
    token_version=models.PositiveIntegerField(default=1)
    USERNAME_FIELD="phone"
    REQUIRED_FIELDS=["first_name","last_name"]
    objects=UserManager()
    class Meta:
        constraints=[
            models.UniqueConstraint(
                fields=["phone"],
                condition=Q(role=RoleChoices.OWNER),
                name="unique_single_owner_account",
            )]
    def save(self, *args, **kwargs):
        if self.pk:
            previous_role = (
                User.objects.filter(pk=self.pk)
                .values_list("role", flat=True)
                .first()
            )
            if previous_role and previous_role != self.role:
                raise ValidationError("User role cannot be changed after creation.")
        super().save(*args, **kwargs)
        @property
        def full_name(self):
            return f"{self.first_name} {self.last_name}"
        def __str__(self):
            return self.full_name
class TraineeProfile(AbstractUser):
    user=models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="trainee_profile"
        
    )
    birth_date=models.DateField()
    assigned_coatch=models.ForeignKey(
        "CoachProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_trainees"
    )
    def __str__(self) :
        return f"Trainee : {self.user}"
class CoachProfile(AuditModel):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="coach_profile",
    )
    years_of_experience = models.PositiveIntegerField(default=0)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to="coaches/photos/", null=True, blank=True)

    def str(self):
        return f"Coach: {self.user}"
class Specialization(AuditModel):
    name = models.CharField(max_length=100, unique=True)
    is_active = models.BooleanField(default=True)

    def str(self):
        return self.name


class CoachSpecialization(models.Model):
    coach_profile = models.ForeignKey(
        CoachProfile,
        on_delete=models.CASCADE,
        related_name="coach_specializations",
    )
    specialization = models.ForeignKey(
        Specialization,
        on_delete=models.CASCADE,
        related_name="specialization_coaches",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["coach_profile", "specialization"],
                name="unique_coach_specialization",
            )
        ]

    def str(self):
        return f"{self.coach_profile} - {self.specialization}"

