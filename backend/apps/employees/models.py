"""Normalized multi-tenant employee, department, team, profile, and history models."""

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.organizations.models import Branch
from apps.organizations.tenant import TenantScopedModel


class EmploymentStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    ON_LEAVE = "on_leave", "On Leave"
    PROBATION = "probation", "Probation"
    INACTIVE = "inactive", "Inactive"


class WorkMode(models.TextChoices):
    REMOTE = "remote", "Remote"
    HYBRID = "hybrid", "Hybrid"
    ONSITE = "onsite", "On-site"


class Department(TenantScopedModel):
    """Organizational department supporting nested hierarchy and manager assignment."""

    name = models.CharField(max_length=150)
    code = models.CharField(max_length=32)
    description = models.TextField(blank=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sub_departments",
    )
    manager = models.ForeignKey(
        "Employee",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="managed_departments",
    )

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["organization", "code"], name="uq_department_org_code")
        ]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class Team(TenantScopedModel):
    """Cross-functional or departmental team."""

    name = models.CharField(max_length=150)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="teams")
    lead = models.ForeignKey(
        "Employee",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="led_teams",
    )
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "department", "name"], name="uq_team_org_dept_name"
            )
        ]

    def __str__(self) -> str:
        return self.name


class Employee(TenantScopedModel):
    """Core tenant-isolated employee record with auto-generated employee_code."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employee_record",
    )
    employee_code = models.CharField(max_length=32, blank=True, db_index=True)
    first_name = models.CharField(max_length=120)
    last_name = models.CharField(max_length=120)
    email = models.EmailField()
    job_title = models.CharField(max_length=150)
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employees",
    )
    team = models.ForeignKey(
        Team,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="members",
    )
    branch = models.ForeignKey(
        Branch,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employees",
    )
    manager = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="direct_reports",
    )
    employment_status = models.CharField(
        max_length=24,
        choices=EmploymentStatus.choices,
        default=EmploymentStatus.ACTIVE,
        db_index=True,
    )
    hire_date = models.DateField(null=True, blank=True)
    years_of_experience = models.DecimalField(max_digits=4, decimal_places=1, default=0.0)
    availability_percentage = models.PositiveSmallIntegerField(
        default=100,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    class Meta:
        ordering = ["last_name", "first_name"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "employee_code"], name="uq_employee_org_code"
            ),
            models.UniqueConstraint(fields=["organization", "email"], name="uq_employee_org_email"),
        ]
        indexes = [
            models.Index(fields=["organization", "department"], name="idx_emp_org_dept"),
            models.Index(fields=["organization", "employment_status"], name="idx_emp_org_status"),
        ]

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        if not self.employee_code and self.organization_id:
            prefix = "EMP"
            count = Employee.objects.for_organization(self.organization_id).count() + 1
            candidate = f"{prefix}-{count:04d}"
            while Employee.objects.filter(
                organization_id=self.organization_id, employee_code=candidate
            ).exists():
                count += 1
                candidate = f"{prefix}-{count:04d}"
            self.employee_code = candidate
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.employee_code} - {self.full_name}"


class EmployeeProfile(TenantScopedModel):
    """Extended qualifications, contact details, and career preferences."""

    employee = models.OneToOneField(
        Employee,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    bio = models.TextField(blank=True)
    phone = models.CharField(max_length=32, blank=True)
    location = models.CharField(max_length=150, blank=True)
    highest_qualification = models.CharField(max_length=150, blank=True)
    education_summary = models.TextField(blank=True)
    linkedin_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)
    preferred_work_mode = models.CharField(
        max_length=16, choices=WorkMode.choices, default=WorkMode.HYBRID
    )
    career_goal = models.CharField(max_length=255, blank=True)

    def __str__(self) -> str:
        return f"Profile<{self.employee.employee_code}>"


class EmploymentHistory(TenantScopedModel):
    """Prior and current employment roles for experience tracking."""

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name="employment_history",
    )
    company_name = models.CharField(max_length=180)
    role_title = models.CharField(max_length=150)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_current = models.BooleanField(default=False)
    summary = models.TextField(blank=True)

    class Meta:
        ordering = ["-start_date"]

    def __str__(self) -> str:
        return f"{self.employee.employee_code}: {self.role_title} @ {self.company_name}"


class ResumeVerificationStatus(models.TextChoices):
    PENDING = "pending", "Pending Verification"
    VERIFIED = "verified", "Verified"
    REJECTED = "rejected", "Rejected"


class ResumeDocument(TenantScopedModel):
    """Stores securely uploaded employee resumes, checksums, and AI parsed metadata."""

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="resumes")
    file = models.FileField(upload_to="resumes/%Y/%m/")
    original_filename = models.CharField(max_length=255)
    file_type = models.CharField(max_length=16)
    file_size_bytes = models.PositiveIntegerField()
    sha256_hash = models.CharField(max_length=64, db_index=True)
    parsed_payload = models.JSONField(default=dict, blank=True)
    verification_status = models.CharField(
        max_length=20,
        choices=ResumeVerificationStatus.choices,
        default=ResumeVerificationStatus.PENDING,
    )
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Resume<{self.employee.employee_code}:{self.original_filename}>"
