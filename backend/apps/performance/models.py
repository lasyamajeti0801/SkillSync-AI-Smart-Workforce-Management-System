"""Database models for employee performance goals, KPIs, and review cycles."""

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.employees.models import Employee
from apps.organizations.tenant import TenantScopedModel


class GoalStatus(models.TextChoices):
    NOT_STARTED = "not_started", "Not Started"
    IN_PROGRESS = "in_progress", "In Progress"
    ACHIEVED = "achieved", "Achieved"
    MISSED = "missed", "Missed"


class ReviewStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    SELF_SUBMITTED = "self_submitted", "Self-Assessment Submitted"
    FINALIZED = "finalized", "Finalized"


class PerformanceIndicator(TenantScopedModel):
    """Configurable KPI benchmark defined per organization."""

    name = models.CharField(max_length=160)
    code = models.CharField(max_length=40, db_index=True)
    unit = models.CharField(max_length=40, default="score")
    target_threshold = models.FloatField(default=80.0)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["organization", "code"], name="uq_kpi_org_code")
        ]

    def __str__(self) -> str:
        return f"{self.code}: {self.name}"


class PerformanceGoal(TenantScopedModel):
    """Measurable performance goal assigned to an employee."""

    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="performance_goals"
    )
    indicator = models.ForeignKey(
        PerformanceIndicator,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="goals",
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    target_value = models.FloatField(default=100.0)
    current_value = models.FloatField(default=0.0)
    progress_percentage = models.PositiveSmallIntegerField(
        default=0, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    due_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20, choices=GoalStatus.choices, default=GoalStatus.NOT_STARTED, db_index=True
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["organization", "employee", "status"], name="idx_goal_org_emp_status"
            ),
        ]

    def __str__(self) -> str:
        return f"{self.employee.employee_code}: {self.title}"


class PerformanceReview(TenantScopedModel):
    """Structured self-assessment and human manager performance review record."""

    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="performance_reviews"
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="conducted_reviews",
    )
    review_period = models.CharField(max_length=60, db_index=True)
    self_assessment_notes = models.TextField(blank=True)
    self_rating = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    manager_feedback = models.TextField(blank=True)
    manager_rating = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    overall_score = models.FloatField(default=0.0)
    status = models.CharField(
        max_length=20, choices=ReviewStatus.choices, default=ReviewStatus.DRAFT, db_index=True
    )

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "employee", "review_period"],
                name="uq_perf_review_emp_period",
            )
        ]

    def __str__(self) -> str:
        return f"{self.employee.employee_code} ({self.review_period})"


class FeedbackCategory(models.TextChoices):
    EMPLOYEE_UPWARD = "employee", "Employee Feedback"
    MANAGER = "manager", "Manager Feedback"
    PEER = "peer", "Peer Recognition"
    TRAINING = "training", "Training Feedback"


class FeedbackEntry(TenantScopedModel):
    """Structured employee, manager, or peer feedback entry."""

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="sent_feedback",
    )
    recipient_employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="received_feedback",
    )
    category = models.CharField(
        max_length=24, choices=FeedbackCategory.choices, default=FeedbackCategory.PEER, db_index=True
    )
    rating = models.PositiveSmallIntegerField(
        default=4, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comments = models.TextField()
    is_anonymous = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.category} ({self.rating}/5)"


class FeedbackSurvey(TenantScopedModel):
    """Configurable workforce engagement or training feedback survey."""

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    questions = models.JSONField(default=list)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title


class SurveyResponse(TenantScopedModel):
    """Submitted answers for a configurable feedback survey."""

    survey = models.ForeignKey(
        FeedbackSurvey, on_delete=models.CASCADE, related_name="responses"
    )
    respondent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="survey_responses",
    )
    answers = models.JSONField(default=dict)
    overall_satisfaction = models.PositiveSmallIntegerField(
        default=4, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )

    class Meta:
        ordering = ["-created_at"]
