"""Authentication and user profile serializers."""

from datetime import UTC, datetime

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from .models import UserSession

User = get_user_model()


class UserSummarySerializer(serializers.ModelSerializer):
    """Public profile representation of an authenticated user."""

    full_name = serializers.CharField(read_only=True)
    organization_id = serializers.UUIDField(read_only=True)
    organization_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "role",
            "organization_id",
            "organization_name",
            "is_verified",
            "last_login",
        ]
        read_only_fields = fields

    def get_organization_name(self, obj) -> str | None:
        return obj.organization.name if obj.organization_id else None


class SkillSyncTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Issues JWT access/refresh tokens with role and tenant claims plus session tracking."""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["email"] = user.email
        token["role"] = user.role
        token["organization_id"] = str(user.organization_id) if user.organization_id else None
        token["full_name"] = user.full_name
        return token

    def validate(self, attrs):
        if "email" in attrs and isinstance(attrs["email"], str):
            attrs["email"] = attrs["email"].strip().lower()

        data = super().validate(attrs)
        request = self.context.get("request")
        ip_address = None
        user_agent = ""
        if request is not None:
            forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
            ip_address = (
                forwarded.split(",")[0].strip() if forwarded else request.META.get("REMOTE_ADDR")
            )
            user_agent = request.META.get("HTTP_USER_AGENT", "")[:512]
            if ip_address:
                self.user.last_login_ip = ip_address
                self.user.save(update_fields=["last_login_ip"])

        refresh_obj = RefreshToken(data["refresh"])
        exp_ts = refresh_obj.get("exp")
        expires_at = datetime.fromtimestamp(exp_ts, tz=UTC)
        UserSession.objects.create(
            user=self.user,
            jti=str(refresh_obj["jti"]),
            ip_address=ip_address,
            user_agent=user_agent,
            expires_at=expires_at,
        )

        data["user"] = UserSummarySerializer(self.user).data
        return data


class LogoutSerializer(serializers.Serializer):
    """Payload for revoking a refresh token on logout."""

    refresh = serializers.CharField()


class UserSessionSerializer(serializers.ModelSerializer):
    """Active/revoked JWT refresh session summary."""

    class Meta:
        model = UserSession
        fields = [
            "id",
            "jti",
            "ip_address",
            "user_agent",
            "is_revoked",
            "expires_at",
            "last_seen_at",
            "created_at",
        ]
        read_only_fields = fields


class PasswordResetRequestSerializer(serializers.Serializer):
    """Request a password reset email for an account."""

    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Confirm a password reset token and apply a validated new password."""

    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_new_password(self, value: str) -> str:
        validate_password(value)
        return value


class PasswordChangeSerializer(serializers.Serializer):
    """Change password for an authenticated user."""

    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_new_password(self, value: str) -> str:
        validate_password(value, user=self.context.get("user"))
        return value
