"""Serializers for training courses and calendar events."""

from rest_framework import serializers

from apps.skills.models import Skill

from .models import EnrollmentStatus, TrainingCourse


class TrainingCourseSerializer(serializers.ModelSerializer):
    target_skill_names = serializers.SerializerMethodField()
    enrollment_count = serializers.SerializerMethodField()
    completed_count = serializers.SerializerMethodField()
    target_skills = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Skill.objects.all(), required=False
    )

    class Meta:
        model = TrainingCourse
        fields = [
            "id",
            "title",
            "code",
            "description",
            "category",
            "course_format",
            "level",
            "duration_hours",
            "instructor_name",
            "delivery_url",
            "resource_urls",
            "session_date",
            "target_proficiency",
            "target_skills",
            "target_skill_names",
            "coordinator",
            "is_active",
            "enrollment_count",
            "completed_count",
            "created_at",
        ]
        read_only_fields = ["id", "coordinator", "created_at"]

    def get_target_skill_names(self, obj: TrainingCourse) -> list[str]:
        return [s.name for s in obj.target_skills.all()]

    def get_enrollment_count(self, obj: TrainingCourse) -> int:
        return obj.enrollments.count()

    def get_completed_count(self, obj: TrainingCourse) -> int:
        return obj.enrollments.filter(status=EnrollmentStatus.COMPLETED).count()
