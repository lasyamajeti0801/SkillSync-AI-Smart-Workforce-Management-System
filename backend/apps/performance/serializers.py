"""Serializers for performance indicators, goals, and reviews."""

from rest_framework import serializers

from .models import (
    FeedbackEntry,
    FeedbackSurvey,
    PerformanceGoal,
    PerformanceIndicator,
    PerformanceReview,
    SurveyResponse,
)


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


class FeedbackEntrySerializer(serializers.ModelSerializer):
    sender_name = serializers.SerializerMethodField()
    recipient_name = serializers.CharField(
        source="recipient_employee.full_name", read_only=True, default=None
    )

    class Meta:
        model = FeedbackEntry
        fields = [
            "id",
            "sender",
            "sender_name",
            "recipient_employee",
            "recipient_name",
            "category",
            "rating",
            "comments",
            "is_anonymous",
            "created_at",
        ]
        read_only_fields = ["id", "sender", "created_at"]

    def get_sender_name(self, obj: FeedbackEntry) -> str:
        if obj.is_anonymous:
            return "Anonymous"
        return obj.sender.full_name if obj.sender else "System"


class SurveyResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = SurveyResponse
        fields = ["id", "survey", "respondent", "answers", "overall_satisfaction", "created_at"]
        read_only_fields = ["id", "survey", "respondent", "created_at"]


class FeedbackSurveySerializer(serializers.ModelSerializer):
    response_count = serializers.SerializerMethodField()

    class Meta:
        model = FeedbackSurvey
        fields = ["id", "title", "description", "questions", "is_active", "response_count", "created_at"]
        read_only_fields = ["id", "created_at"]

    def get_response_count(self, obj: FeedbackSurvey) -> int:
        return obj.responses.count()
