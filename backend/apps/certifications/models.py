"""Database models for employee certifications and verification workflow."""

from django.conf import settings
from django.db import models

from apps.employees.models import Employee
from apps.organizations.tenant import TenantScopedModel
from apps.skills.models import Skill


class VerificationStatus(models.TextChoices):
    PENDING = "pending", "Pending Verification"
    VERIFIED = "verified", "Verified"
    REJECTED = "rejected", "Rejected"
    EXPIRED = "expired", "Expired"


class Certification(TenantScopedModel):
    """Employee professional certification with verification and expiry tracking."""

    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="certifications"
    )
    name = models.CharField(max_length=200)
    issuing_organization = models.CharField(max_length=160)
    credential_id = models.CharField(max_length=120, blank=True)
    credential_url = models.URLField(blank=True)
    skill = models.ForeignKey(
        Skill, on_delete=models.SET_NULL, null=True, blank=True, related_name="certifications"
    )
    issue_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True, db_index=True)
    certificate_file = models.FileField(upload_to="certificates/%Y/%m/", null=True, blank=True)
    verification_status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
        db_index=True,
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_certifications",
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    verification_notes = models.TextField(blank=True)
    reminder_sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["organization", "verification_status"], name="idx_cert_org_status"
            ),
            models.Index(fields=["organization", "expiry_date"], name="idx_cert_org_expiry"),
        ]

    def __str__(self) -> str:
        return f"{self.employee.employee_code}: {self.name} ({self.verification_status})"
