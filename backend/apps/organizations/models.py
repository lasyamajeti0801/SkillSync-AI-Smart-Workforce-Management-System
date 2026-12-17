"""Multi-tenant Organization, Branch, and OrganizationSettings models."""

from django.db import models
from django.utils.text import slugify

from apps.core.models import UUIDTimeStampedModel


class SubscriptionPlan(models.TextChoices):
    """SaaS subscription tiers."""

    STARTER = "starter", "Starter"
    GROWTH = "growth", "Growth"
    ENTERPRISE = "enterprise", "Enterprise"


class Organization(UUIDTimeStampedModel):
    """Tenant organization entity."""

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, db_index=True)
    industry = models.CharField(max_length=120, blank=True)
    size_tier = models.CharField(max_length=64, default="50-250")
    subscription_plan = models.CharField(
        max_length=32,
        choices=SubscriptionPlan.choices,
        default=SubscriptionPlan.STARTER,
    )
    website = models.URLField(blank=True)
    contact_email = models.EmailField()
    country = models.CharField(max_length=100, default="Global")
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name) or "org"
            slug = base_slug
            counter = 1
            while Organization.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.name


class Branch(UUIDTimeStampedModel):
    """Physical or regional office branch belonging to an organization."""

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="branches",
    )
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=32)
    city = models.CharField(max_length=120, blank=True)
    country = models.CharField(max_length=100, default="Global")
    is_headquarters = models.BooleanField(default=False)

    class Meta:
        ordering = ["-is_headquarters", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "code"],
                name="uq_branch_org_code",
            )
        ]

    def __str__(self) -> str:
        return f"{self.organization.slug}:{self.code}"


class OrganizationSettings(UUIDTimeStampedModel):
    """Tenant-specific operational and AI governance settings."""

    organization = models.OneToOneField(
        Organization,
        on_delete=models.CASCADE,
        related_name="settings",
    )
    default_timezone = models.CharField(max_length=64, default="UTC")
    work_hours_per_week = models.PositiveSmallIntegerField(default=40)
    skill_gap_threshold = models.FloatField(default=0.35)
    require_allocation_approval = models.BooleanField(default=True)
    data_retention_days = models.PositiveIntegerField(default=365)
    enable_ai_assistant = models.BooleanField(default=True)

    def __str__(self) -> str:
        return f"Settings<{self.organization.slug}>"
