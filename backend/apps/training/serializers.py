"""Serializers for training courses and calendar events."""

from rest_framework import serializers

from apps.skills.models import Skill

from .models import (
    EnrollmentStatus,
    LearningPath,
    TrainingCourse,
    TrainingEnrollment,
    TrainingFeedback,
)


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


class TrainingEnrollmentSerializer(serializers.ModelSerializer):
    course_code = serializers.CharField(source="course.code", read_only=True)
    course_title = serializers.CharField(source="course.title", read_only=True)
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)

    class Meta:
        model = TrainingEnrollment
        fields = [
            "id",
            "course",
            "course_code",
            "course_title",
            "employee",
            "employee_name",
            "status",
            "progress_percentage",
            "completed_at",
            "created_at",
        ]
        read_only_fields = ["id", "status", "progress_percentage", "completed_at", "created_at"]
        extra_kwargs = {"employee": {"required": False}}


class LearningPathSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    ordered_courses = serializers.SerializerMethodField()

    class Meta:
        model = LearningPath
        fields = [
            "id",
            "employee",
            "employee_name",
            "title",
            "target_role",
            "description",
            "ordered_course_ids",
            "ordered_courses",
            "priority_score",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_ordered_courses(self, obj: LearningPath) -> list[dict]:
        course_map = {str(c.id): c for c in obj.courses.all()}
        ordered = []
        for cid in obj.ordered_course_ids:
            c = course_map.get(str(cid))
            if c:
                ordered.append(
                    {
                        "id": str(c.id),
                        "code": c.code,
                        "title": c.title,
                        "level": c.level,
                        "duration_hours": float(c.duration_hours),
                    }
                )
        return ordered


class TrainingFeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainingFeedback
        fields = ["id", "enrollment", "rating", "effectiveness_score", "comments", "created_at"]
        read_only_fields = ["id", "enrollment", "created_at"]

