"""Serializers for career paths and roadmaps."""

from rest_framework import serializers

from .models import CareerPath, CareerRoadmap, InternalJobPosting


class CareerPathSerializer(serializers.ModelSerializer):
    class Meta:
        model = CareerPath
        fields = [
            "id",
            "role_title",
            "department_name",
            "seniority_level",
            "min_years_experience",
            "required_skills",
            "description",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class CareerRoadmapSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    role_title = serializers.CharField(source="target_path.role_title", read_only=True)

    class Meta:
        model = CareerRoadmap
        fields = [
            "id",
            "employee",
            "employee_name",
            "target_path",
            "role_title",
            "career_goal",
            "readiness_score",
            "missing_skills",
            "recommended_milestones",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class InternalJobPostingSerializer(serializers.ModelSerializer):
    class Meta:
        model = InternalJobPosting
        fields = [
            "id",
            "title",
            "code",
            "department_name",
            "employment_type",
            "required_skills",
            "min_experience_years",
            "description",
            "closing_date",
            "is_open",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
