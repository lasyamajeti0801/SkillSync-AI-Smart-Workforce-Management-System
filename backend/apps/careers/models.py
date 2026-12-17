"""Database models for role-based career paths and personalized development roadmaps."""

from django.db import models

from apps.employees.models import Employee
from apps.organizations.tenant import TenantScopedModel


class CareerPath(TenantScopedModel):
    """Organization role template with expected experience and competency requirements."""

    role_title = models.CharField(max_length=160)
    department_name = models.CharField(max_length=120, blank=True)
    seniority_level = models.CharField(max_length=40, default="Senior")
    min_years_experience = models.DecimalField(max_digits=4, decimal_places=1, default=3.0)
    required_skills = models.JSONField(default=list, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["role_title"]

    def __str__(self) -> str:
        return f"{self.role_title} ({self.seniority_level})"


class CareerRoadmap(TenantScopedModel):
    """Personalized employee career roadmap toward a target role."""

    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="career_roadmaps"
    )
    target_path = models.ForeignKey(
        CareerPath, on_delete=models.CASCADE, related_name="roadmaps"
    )
    career_goal = models.CharField(max_length=200, blank=True)
    readiness_score = models.FloatField(default=0.0)
    missing_skills = models.JSONField(default=list, blank=True)
    recommended_milestones = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-readiness_score", "-created_at"]

    def __str__(self) -> str:
        return f"{self.employee.employee_code} -> {self.target_path.role_title}"


class InternalJobPosting(TenantScopedModel):
    """Internal mobility job opening published for existing organization employees."""

    title = models.CharField(max_length=200)
    code = models.CharField(max_length=40, db_index=True)
    department_name = models.CharField(max_length=120, blank=True)
    employment_type = models.CharField(max_length=40, default="Full-Time")
    required_skills = models.JSONField(default=list, blank=True)
    min_experience_years = models.DecimalField(max_digits=4, decimal_places=1, default=2.0)
    description = models.TextField(blank=True)
    closing_date = models.DateField(null=True, blank=True)
    is_open = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["organization", "code"], name="uq_job_org_code")
        ]

    def __str__(self) -> str:
        return f"{self.code}: {self.title}"


class ApplicationStatus(models.TextChoices):
    SUBMITTED = "submitted", "Submitted"
    UNDER_REVIEW = "under_review", "Under Review"
    SHORTLISTED = "shortlisted", "Shortlisted"
    ACCEPTED = "accepted", "Accepted"
    DECLINED = "declined", "Declined"


class JobApplication(TenantScopedModel):
    """Employee application to an internal job posting with AI skill match score."""

    job = models.ForeignKey(
        InternalJobPosting, on_delete=models.CASCADE, related_name="applications"
    )
    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="job_applications"
    )
    cover_note = models.TextField(blank=True)
    match_score = models.FloatField(default=0.0)
    status = models.CharField(
        max_length=20,
        choices=ApplicationStatus.choices,
        default=ApplicationStatus.SUBMITTED,
        db_index=True,
    )

    class Meta:
        ordering = ["-match_score", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "job", "employee"],
                name="uq_job_application_org_job_emp",
            )
        ]

    def __str__(self) -> str:
        return f"{self.employee.employee_code} -> {self.job.code} ({self.status})"
