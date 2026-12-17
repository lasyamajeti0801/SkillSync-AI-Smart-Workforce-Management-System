"""Serializers for performance indicators, goals, and reviews."""

from rest_framework import serializers

from .models import PerformanceGoal, PerformanceIndicator, PerformanceReview


class PerformanceIndicatorSerializer(serializers.ModelSerializer):
    class Meta:
        model = PerformanceIndicator
        fields = ["id", "name", "code", "unit", "target_threshold", "description", "is_active"]
        read_only_fields = ["id"]


class PerformanceGoalSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)

    class Meta:
        model = PerformanceGoal
        fields = [
            "id",
            "employee",
            "employee_name",
            "indicator",
            "title",
            "description",
            "target_value",
            "current_value",
            "progress_percentage",
            "due_date",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
        extra_kwargs = {"employee": {"required": False}}


class PerformanceReviewSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    reviewer_name = serializers.CharField(source="reviewer.full_name", read_only=True, default=None)

    class Meta:
        model = PerformanceReview
        fields = [
            "id",
            "employee",
            "employee_name",
            "reviewer",
            "reviewer_name",
            "review_period",
            "self_assessment_notes",
            "self_rating",
            "manager_feedback",
            "manager_rating",
            "overall_score",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "reviewer", "overall_score", "status", "created_at"]
        extra_kwargs = {"employee": {"required": False}}
