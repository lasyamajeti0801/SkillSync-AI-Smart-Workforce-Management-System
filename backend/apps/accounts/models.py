"""Custom User, Role, and Permission models for SkillSync AI."""

import hashlib
import secrets
from datetime import timedelta

from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone

from apps.core.models import UUIDTimeStampedModel


class UserRole(models.TextChoices):
    """Six independent enterprise user roles."""

    SUPER_ADMIN = "super_admin", "Super Administrator"
    ORG_ADMIN = "org_admin", "Organization Administrator"
    HR_MANAGER = "hr_manager", "HR Manager"
    PROJECT_MANAGER = "project_manager", "Project Manager"
    EMPLOYEE = "employee", "Employee"
    TRAINING_COORDINATOR = "training_coordinator", "Training Coordinator"


class Permission(UUIDTimeStampedModel):
    """Granular capability identifier scoped to a functional module."""

    code = models.CharField(max_length=100, unique=True, db_index=True)
    module = models.CharField(max_length=64, db_index=True)
    description = models.CharField(max_length=255)

    class Meta:
        ordering = ["module", "code"]

    def __str__(self) -> str:
        return self.code


class RolePermission(UUIDTimeStampedModel):
    """Mapping between an application role and a granular Permission."""

    role = models.CharField(max_length=32, choices=UserRole.choices, db_index=True)
    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name="role_mappings",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["role", "permission"],
                name="uq_role_permission",
            )
        ]

    def __str__(self) -> str:
        return f"{self.role}:{self.permission.code}"


class UserManager(BaseUserManager):
    """Custom manager using email as the unique authentication identifier."""

    def create_user(self, email: str, password: str | None = None, **extra_fields):
        if not email:
            raise ValueError("Users must provide an email address.")
        normalized_email = self.normalize_email(email).lower()
        extra_fields.setdefault("role", UserRole.EMPLOYEE)
        user = self.model(email=normalized_email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email: str, password: str, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_verified", True)
        extra_fields.setdefault("role", UserRole.SUPER_ADMIN)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        return self.create_user(email=email, password=password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin, UUIDTimeStampedModel):
    """Custom multi-tenant user entity."""

    email = models.EmailField(unique=True, max_length=254, db_index=True)
    first_name = models.CharField(max_length=120, blank=True)
    last_name = models.CharField(max_length=120, blank=True)
    role = models.CharField(
        max_length=32,
        choices=UserRole.choices,
        default=UserRole.EMPLOYEE,
        db_index=True,
    )
    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="users",
    )
    is_active = models.BooleanField(default=True, db_index=True)
    is_staff = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["role", "is_active"], name="idx_user_role_active"),
        ]

    @property
    def full_name(self) -> str:
        name = f"{self.first_name} {self.last_name}".strip()
        return name or self.email

    def __str__(self) -> str:
        return f"{self.email} ({self.role})"


class UserSession(UUIDTimeStampedModel):
    """Tracks issued JWT refresh sessions for auditability and revocation."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")
    jti = models.CharField(max_length=255, unique=True, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)
    is_revoked = models.BooleanField(default=False, db_index=True)
    expires_at = models.DateTimeField()
    last_seen_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Session<{self.user.email}:{self.jti[:8]}>"


class PasswordResetToken(UUIDTimeStampedModel):
    """Single-use SHA-256 hashed password reset token with expiration."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="password_reset_tokens")
    token_hash = models.CharField(max_length=64, unique=True, db_index=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)

    @classmethod
    def hash_token(cls, raw_token: str) -> str:
        return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()

    @classmethod
    def generate_for_user(
        cls, user: User, ttl_minutes: int = 30
    ) -> tuple["PasswordResetToken", str]:
        raw_token = secrets.token_urlsafe(32)
        obj = cls.objects.create(
            user=user,
            token_hash=cls.hash_token(raw_token),
            expires_at=timezone.now() + timedelta(minutes=ttl_minutes),
        )
        return obj, raw_token

    @property
    def is_valid(self) -> bool:
        return self.used_at is None and self.expires_at > timezone.now()
