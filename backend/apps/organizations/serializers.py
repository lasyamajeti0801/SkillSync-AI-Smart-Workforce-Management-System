"""Serializers for multi-tenant organization registration and management."""

from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from apps.accounts.models import UserRole

from .models import Branch, Organization, OrganizationSettings

User = get_user_model()


class OrganizationSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganizationSettings
        fields = [
            "id",
            "default_timezone",
            "work_hours_per_week",
            "skill_gap_threshold",
            "require_allocation_approval",
            "data_retention_days",
            "enable_ai_assistant",
        ]
        read_only_fields = ["id"]


class BranchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Branch
        fields = ["id", "name", "code", "city", "country", "is_headquarters", "created_at"]
        read_only_fields = ["id", "created_at"]


class OrganizationSerializer(serializers.ModelSerializer):
    settings = OrganizationSettingsSerializer(read_only=True)
    branches = BranchSerializer(many=True, read_only=True)

    class Meta:
        model = Organization
        fields = [
            "id",
            "name",
            "slug",
            "industry",
            "size_tier",
            "subscription_plan",
            "website",
            "contact_email",
            "country",
            "is_active",
            "settings",
            "branches",
            "created_at",
        ]
        read_only_fields = ["id", "slug", "created_at"]


class OrganizationRegistrationSerializer(serializers.Serializer):
    """Register a new tenant organization with its initial Organization Administrator."""

    organization_name = serializers.CharField(max_length=200)
    industry = serializers.CharField(max_length=120, required=False, allow_blank=True, default="")
    country = serializers.CharField(max_length=100, required=False, default="Global")
    admin_email = serializers.EmailField()
    admin_password = serializers.CharField(min_length=8, write_only=True)
    admin_first_name = serializers.CharField(max_length=120)
    admin_last_name = serializers.CharField(max_length=120)
    hq_branch_name = serializers.CharField(max_length=150, required=False, default="Headquarters")

    def validate_admin_email(self, value: str) -> str:
        normalized = value.strip().lower()
        if User.objects.filter(email=normalized).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return normalized

    @transaction.atomic
    def create(self, validated_data):
        org = Organization.objects.create(
            name=validated_data["organization_name"],
            industry=validated_data.get("industry", ""),
            country=validated_data.get("country", "Global"),
            contact_email=validated_data["admin_email"],
        )
        OrganizationSettings.objects.create(organization=org)
        Branch.objects.create(
            organization=org,
            name=validated_data.get("hq_branch_name", "Headquarters"),
            code="HQ",
            country=org.country,
            is_headquarters=True,
        )
        admin_user = User.objects.create_user(
            email=validated_data["admin_email"],
            password=validated_data["admin_password"],
            first_name=validated_data["admin_first_name"],
            last_name=validated_data["admin_last_name"],
            role=UserRole.ORG_ADMIN,
            organization=org,
            is_verified=True,
        )
        return {"organization": org, "admin_user": admin_user}
