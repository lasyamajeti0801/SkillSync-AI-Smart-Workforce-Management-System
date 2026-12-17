"""Normalized multi-tenant SkillCategory, Skill, and EmployeeSkill models."""

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.text import slugify

from apps.employees.models import Employee
from apps.organizations.tenant import TenantScopedModel


class SkillType(models.TextChoices):
    TECHNICAL = "technical", "Technical"
    SOFT = "soft", "Soft Skill"
    DOMAIN = "domain", "Domain Knowledge"


class SkillSource(models.TextChoices):
    MANUAL = "manual", "Manual"
    RESUME_AI = "resume_ai", "AI Resume Extraction"
    ASSESSMENT = "assessment", "Skill Assessment"


class SkillCategory(TenantScopedModel):
    """Category grouping skills (e.g., Backend Engineering, Cloud & DevOps, Leadership)."""

    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["organization", "slug"], name="uq_skill_cat_org_slug")
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name) or "general"
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.name


class Skill(TenantScopedModel):
    """Centralized skill taxonomy entry with normalized canonical name and aliases."""

    category = models.ForeignKey(
        SkillCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="skills",
    )
    name = models.CharField(max_length=120)
    normalized_name = models.CharField(max_length=120, blank=True, db_index=True)
    skill_type = models.CharField(
        max_length=24, choices=SkillType.choices, default=SkillType.TECHNICAL, db_index=True
    )
    description = models.TextField(blank=True)
    aliases = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "normalized_name"], name="uq_skill_org_normalized"
            )
        ]

    def save(self, *args, **kwargs):
        self.normalized_name = " ".join(self.name.strip().lower().split())
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.name


class EmployeeSkill(TenantScopedModel):
    """Mapping between an employee and a skill with proficiency level (1-5)."""

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="employee_skills")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="employee_mappings")
    proficiency_level = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    years_used = models.DecimalField(max_digits=4, decimal_places=1, default=1.0)
    verified_by_assessment = models.BooleanField(default=False)
    source = models.CharField(
        max_length=24, choices=SkillSource.choices, default=SkillSource.MANUAL
    )

    class Meta:
        ordering = ["-proficiency_level", "skill__name"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "employee", "skill"], name="uq_emp_skill_org"
            )
        ]
        indexes = [
            models.Index(fields=["organization", "skill"], name="idx_empskill_org_skill"),
        ]

    def __str__(self) -> str:
        return f"{self.employee.employee_code}:{self.skill.name} (L{self.proficiency_level})"
