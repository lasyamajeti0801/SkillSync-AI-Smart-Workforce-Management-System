"""Normalized multi-tenant Project, Requirement, Milestone, Task, and Assignment models."""

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.employees.models import Department, Employee
from apps.organizations.tenant import TenantScopedModel
from apps.skills.models import Skill


class ProjectStatus(models.TextChoices):
    PLANNING = "planning", "Planning"
    ACTIVE = "active", "Active"
    ON_HOLD = "on_hold", "On Hold"
    COMPLETED = "completed", "Completed"


class ProjectPriority(models.TextChoices):
    LOW = "low", "Low"
    MEDIUM = "medium", "Medium"
    HIGH = "high", "High"
    CRITICAL = "critical", "Critical"


class TaskStatus(models.TextChoices):
    TODO = "todo", "To Do"
    IN_PROGRESS = "in_progress", "In Progress"
    REVIEW = "review", "In Review"
    DONE = "done", "Done"


class AssignmentStatus(models.TextChoices):
    PROPOSED = "proposed", "Proposed (Pending Manager Approval)"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"
    COMPLETED = "completed", "Completed"


class Project(TenantScopedModel):
    """Organization project entity with deadlines, priority, and progress tracking."""

    name = models.CharField(max_length=200)
    code = models.CharField(max_length=32)
    description = models.TextField(blank=True)
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="projects"
    )
    project_manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="managed_projects",
    )
    status = models.CharField(
        max_length=20, choices=ProjectStatus.choices, default=ProjectStatus.PLANNING, db_index=True
    )
    priority = models.CharField(
        max_length=16, choices=ProjectPriority.choices, default=ProjectPriority.MEDIUM
    )
    start_date = models.DateField(null=True, blank=True)
    deadline = models.DateField(null=True, blank=True, db_index=True)
    progress_percentage = models.PositiveSmallIntegerField(
        default=0, validators=[MinValueValidator(0), MaxValueValidator(100)]
    )

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["organization", "code"], name="uq_project_org_code")
        ]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class ProjectSkillRequirement(TenantScopedModel):
    """Required skill, minimum proficiency level, and headcount for a project."""

    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name="skill_requirements"
    )
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="project_usages")
    minimum_proficiency = models.PositiveSmallIntegerField(
        default=3, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    required_headcount = models.PositiveSmallIntegerField(
        default=1, validators=[MinValueValidator(1)]
    )
    is_mandatory = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "project", "skill"], name="uq_proj_skill_req"
            )
        ]

    def __str__(self) -> str:
        return f"{self.project.code}: {self.skill.name} (L{self.minimum_proficiency}+)"


class ProjectMilestone(TenantScopedModel):
    """Project delivery milestone."""

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="milestones")
    title = models.CharField(max_length=200)
    due_date = models.DateField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)

    class Meta:
        ordering = ["due_date", "created_at"]

    def __str__(self) -> str:
        return f"{self.project.code}: {self.title}"


class ProjectTask(TenantScopedModel):
    """Granular task inside a project and optional milestone."""

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="tasks")
    milestone = models.ForeignKey(
        ProjectMilestone, on_delete=models.SET_NULL, null=True, blank=True, related_name="tasks"
    )
    title = models.CharField(max_length=200)
    assignee = models.ForeignKey(
        Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_tasks"
    )
    status = models.CharField(max_length=20, choices=TaskStatus.choices, default=TaskStatus.TODO)
    estimated_hours = models.PositiveSmallIntegerField(default=8)

    class Meta:
        ordering = ["created_at"]

    def __str__(self) -> str:
        return self.title


class ProjectAssignment(TenantScopedModel):
    """Employee resource allocation on a project with AI match score and manager approval."""

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="assignments")
    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="project_assignments"
    )
    role_on_project = models.CharField(max_length=120, default="Contributor")
    allocation_percentage = models.PositiveSmallIntegerField(
        default=50, validators=[MinValueValidator(5), MaxValueValidator(100)]
    )
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=AssignmentStatus.choices,
        default=AssignmentStatus.PROPOSED,
        db_index=True,
    )
    match_score = models.FloatField(default=0.0)
    explanation = models.JSONField(default=dict, blank=True)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_assignments",
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["organization", "employee", "status"], name="idx_assign_org_emp_st"
            ),
        ]

    def __str__(self) -> str:
        return (
            f"{self.employee.employee_code} -> {self.project.code} ({self.allocation_percentage}%)"
        )
