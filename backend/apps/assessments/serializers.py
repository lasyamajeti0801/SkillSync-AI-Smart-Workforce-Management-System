"""Serializers for skill assessments, questions, and attempts."""

from rest_framework import serializers

from .models import AssessmentAttempt, AssessmentQuestion, SkillAssessment


class AssessmentQuestionAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssessmentQuestion
        fields = [
            "id",
            "assessment",
            "prompt",
            "options",
            "correct_option_index",
            "points",
            "difficulty",
            "order",
        ]
        read_only_fields = ["id"]

    def validate(self, attrs):
        options = attrs.get("options", getattr(self.instance, "options", []))
        idx = attrs.get("correct_option_index", getattr(self.instance, "correct_option_index", 0))
        if not isinstance(options, list) or len(options) < 2:
            raise serializers.ValidationError("At least two answer options are required.")
        if idx < 0 or idx >= len(options):
            raise serializers.ValidationError("correct_option_index must refer to a valid option.")
        return attrs


class AssessmentQuestionPublicSerializer(serializers.ModelSerializer):
    """Question representation omitting the answer key for test-taking employees."""

    class Meta:
        model = AssessmentQuestion
        fields = ["id", "prompt", "options", "points", "difficulty", "order"]


class SkillAssessmentSerializer(serializers.ModelSerializer):
    skill_name = serializers.CharField(source="skill.name", read_only=True)
    question_count = serializers.IntegerField(source="questions.count", read_only=True)

    class Meta:
        model = SkillAssessment
        fields = [
            "id",
            "title",
            "skill",
            "skill_name",
            "description",
            "duration_minutes",
            "passing_score_percentage",
            "is_active",
            "question_count",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class AssessmentAttemptSerializer(serializers.ModelSerializer):
    assessment_title = serializers.CharField(source="assessment.title", read_only=True)
    skill_name = serializers.CharField(source="assessment.skill.name", read_only=True)

    class Meta:
        model = AssessmentAttempt
        fields = [
            "id",
            "assessment",
            "assessment_title",
            "skill_name",
            "employee",
            "started_at",
            "expires_at",
            "submitted_at",
            "status",
            "score_percentage",
            "passed",
        ]
        read_only_fields = fields
