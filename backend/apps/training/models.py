"""Database models for training courses, learning paths, enrollments, and feedback."""

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.employees.models import Employee
from apps.organizations.tenant import TenantScopedModel
from apps.skills.models import Skill


class CourseFormat(models.TextChoices):
    SELF_PACED = "self_paced", "Self-Paced"
    INSTRUCTOR_LED = "instructor_led", "Instructor-Led"
    WORKSHOP = "workshop", "Live Workshop"
    BLENDED = "blended", "Blended"


class CourseLevel(models.TextChoices):
    BEGINNER = "beginner", "Beginner"
    INTERMEDIATE = "intermediate", "Intermediate"
    ADVANCED = "advanced", "Advanced"


class EnrollmentStatus(models.TextChoices):
    ENROLLED = "enrolled", "Enrolled"
    IN_PROGRESS = "in_progress", "In Progress"
    COMPLETED = "completed", "Completed"
    DROPPED = "dropped", "Dropped"


class TrainingCourse(TenantScopedModel):
    """Organization-scoped training course mapped to target workforce skills."""

    title = models.CharField(max_length=200)
    code = models.CharField(max_length=40, db_index=True)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100, default="Technical")
    course_format = models.CharField(
        max_length=24, choices=CourseFormat.choices, default=CourseFormat.SELF_PACED
    )
    level = models.CharField(
        max_length=20, choices=CourseLevel.choices, default=CourseLevel.INTERMEDIATE
    )
    duration_hours = models.DecimalField(max_digits=5, decimal_places=1, default=4.0)
    instructor_name = models.CharField(max_length=150, blank=True)
    delivery_url = models.URLField(blank=True)
    resource_urls = models.JSONField(default=list, blank=True)
    session_date = models.DateTimeField(null=True, blank=True, db_index=True)
    target_proficiency = models.PositiveSmallIntegerField(
        default=3, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    target_skills = models.ManyToManyField(Skill, related_name="training_courses", blank=True)
    coordinator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="coordinated_courses",
    )
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["title"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "code"], name="uq_course_org_code"
            )
        ]
        indexes = [
            models.Index(fields=["organization", "is_active"], name="idx_course_org_active"),
        ]

    def __str__(self) -> str:
        return f"{self.code}: {self.title}"


class LearningPath(TenantScopedModel):
    """Personalized sequence of courses supporting employee upskilling or career transitions."""

    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="learning_paths"
    )
    title = models.CharField(max_length=200)
    target_role = models.CharField(max_length=120, blank=True)
    description = models.TextField(blank=True)
    courses = models.ManyToManyField(TrainingCourse, related_name="learning_paths", blank=True)
    ordered_course_ids = models.JSONField(default=list, blank=True)
    priority_score = models.FloatField(default=0.0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-priority_score", "-created_at"]

    def __str__(self) -> str:
        return f"{self.employee.employee_code}: {self.title}"


class TrainingEnrollment(TenantScopedModel):
    """Employee course enrollment and learning completion record."""

    course = models.ForeignKey(
        TrainingCourse, on_delete=models.CASCADE, related_name="enrollments"
    )
    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="training_enrollments"
    )
    status = models.CharField(
        max_length=20,
        choices=EnrollmentStatus.choices,
        default=EnrollmentStatus.ENROLLED,
        db_index=True,
    )
    progress_percentage = models.PositiveSmallIntegerField(
        default=0, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "course", "employee"],
                name="uq_enrollment_org_course_emp",
            )
        ]
        indexes = [
            models.Index(fields=["organization", "status"], name="idx_enroll_org_status"),
        ]

    def __str__(self) -> str:
        return f"{self.employee.employee_code} -> {self.course.code} ({self.status})"


class TrainingFeedback(TenantScopedModel):
    """Post-training quality and skill-effectiveness feedback from employees."""

    enrollment = models.OneToOneField(
        TrainingEnrollment, on_delete=models.CASCADE, related_name="feedback"
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    effectiveness_score = models.PositiveSmallIntegerField(
        default=4, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comments = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Feedback {self.rating}/5 for {self.enrollment}"
