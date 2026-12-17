"""Serializers for employees, profiles, and employment history."""

from django.db import transaction
from rest_framework import serializers

from .models import Department, Employee, EmployeeProfile, EmploymentHistory, Team


class DepartmentSerializer(serializers.ModelSerializer):
    manager_name = serializers.CharField(source="manager.full_name", read_only=True, default=None)
    parent_name = serializers.CharField(source="parent.name", read_only=True, default=None)
    employee_count = serializers.IntegerField(source="employees.count", read_only=True)

    class Meta:
        model = Department
        fields = [
            "id",
            "name",
            "code",
            "description",
            "parent",
            "parent_name",
            "manager",
            "manager_name",
            "employee_count",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class TeamMemberSummarySerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = Employee
        fields = ["id", "employee_code", "full_name", "job_title", "availability_percentage"]


class TeamSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)
    lead_name = serializers.CharField(source="lead.full_name", read_only=True, default=None)
    member_count = serializers.IntegerField(source="members.count", read_only=True)
    members_preview = TeamMemberSummarySerializer(source="members", many=True, read_only=True)

    class Meta:
        model = Team
        fields = [
            "id",
            "name",
            "department",
            "department_name",
            "lead",
            "lead_name",
            "description",
            "member_count",
            "members_preview",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class EmployeeProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmployeeProfile
        fields = [
            "id",
            "bio",
            "phone",
            "location",
            "highest_qualification",
            "education_summary",
            "linkedin_url",
            "portfolio_url",
            "preferred_work_mode",
            "career_goal",
        ]
        read_only_fields = ["id"]


class EmploymentHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = EmploymentHistory
        fields = [
            "id",
            "company_name",
            "role_title",
            "start_date",
            "end_date",
            "is_current",
            "summary",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class EmployeeSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True, default=None)
    team_name = serializers.CharField(source="team.name", read_only=True, default=None)
    branch_name = serializers.CharField(source="branch.name", read_only=True, default=None)
    manager_name = serializers.CharField(source="manager.full_name", read_only=True, default=None)
    profile = EmployeeProfileSerializer(required=False)
    employment_history = EmploymentHistorySerializer(many=True, read_only=True)

    class Meta:
        model = Employee
        fields = [
            "id",
            "user",
            "employee_code",
            "first_name",
            "last_name",
            "full_name",
            "email",
            "job_title",
            "department",
            "department_name",
            "team",
            "team_name",
            "branch",
            "branch_name",
            "manager",
            "manager_name",
            "employment_status",
            "hire_date",
            "years_of_experience",
            "availability_percentage",
            "profile",
            "employment_history",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "employee_code", "created_at", "updated_at"]

    def validate_email(self, value: str) -> str:
        normalized = value.strip().lower()
        request = self.context.get("request")
        org_id = getattr(getattr(request, "user", None), "organization_id", None)
        if org_id:
            qs = Employee.objects.filter(organization_id=org_id, email=normalized)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    "An employee with this email already exists in the organization."
                )
        return normalized

    @transaction.atomic
    def create(self, validated_data):
        profile_data = validated_data.pop("profile", {})
        employee = Employee.objects.create(**validated_data)
        EmployeeProfile.objects.create(
            organization=employee.organization,
            employee=employee,
            **profile_data,
        )
        return employee

    @transaction.atomic
    def update(self, instance, validated_data):
        profile_data = validated_data.pop("profile", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if profile_data is not None:
            profile, _ = EmployeeProfile.objects.get_or_create(
                employee=instance, defaults={"organization": instance.organization}
            )
            for attr, value in profile_data.items():
                setattr(profile, attr, value)
            profile.save()
        return instance
