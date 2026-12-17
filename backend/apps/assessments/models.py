"""Normalized multi-tenant SkillAssessment, Question, and Attempt models."""

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from apps.employees.models import Employee
from apps.organizations.tenant import TenantScopedModel
from apps.skills.models import Skill


class QuestionDifficulty(models.TextChoices):
    BEGINNER = "beginner", "Beginner"
    INTERMEDIATE = "intermediate", "Intermediate"
    ADVANCED = "advanced", "Advanced"


class AttemptStatus(models.TextChoices):
    IN_PROGRESS = "in_progress", "In Progress"
    SUBMITTED = "submitted", "Submitted"
    EXPIRED = "expired", "Expired"


class SkillAssessment(TenantScopedModel):
    """Timed multiple-choice technical assessment mapped to a target skill."""

    title = models.CharField(max_length=200)
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="assessments")
    description = models.TextField(blank=True)
    duration_minutes = models.PositiveSmallIntegerField(
        default=15, validators=[MinValueValidator(1), MaxValueValidator(180)]
    )
    passing_score_percentage = models.PositiveSmallIntegerField(
        default=70, validators=[MinValueValidator(1), MaxValueValidator(100)]
    )
    is_active = models.BooleanField(default=True, db_index=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_assessments",
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.title} ({self.skill.name})"


class AssessmentQuestion(TenantScopedModel):
    """Multiple-choice question belonging to a SkillAssessment."""

    assessment = models.ForeignKey(
        SkillAssessment, on_delete=models.CASCADE, related_name="questions"
    )
    prompt = models.TextField()
    options = models.JSONField(default=list)
    correct_option_index = models.PositiveSmallIntegerField(default=0)
    points = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1)])
    difficulty = models.CharField(
        max_length=20, choices=QuestionDifficulty.choices, default=QuestionDifficulty.INTERMEDIATE
    )
    order = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ["order", "created_at"]

    def __str__(self) -> str:
        return f"Q{self.order}: {self.prompt[:40]}"


class AssessmentAttempt(TenantScopedModel):
    """Employee attempt record with timer bounds, answers, and score."""

    assessment = models.ForeignKey(
        SkillAssessment, on_delete=models.CASCADE, related_name="attempts"
    )
    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="assessment_attempts"
    )
    started_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField()
    submitted_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=AttemptStatus.choices,
        default=AttemptStatus.IN_PROGRESS,
        db_index=True,
    )
    answers = models.JSONField(default=dict, blank=True)
    score_percentage = models.FloatField(default=0.0)
    passed = models.BooleanField(default=False)

    class Meta:
        ordering = ["-started_at"]
        indexes = [
            models.Index(fields=["organization", "employee"], name="idx_attempt_org_emp"),
        ]

    def __str__(self) -> str:
        return (
            f"{self.employee.employee_code} -> {self.assessment.title} ({self.score_percentage}%)"
        )
