"""Database models for immutable login, mutation, admin, and security audit logs."""

from django.conf import settings
from django.db import models

from apps.core.models import UUIDTimeStampedModel
from apps.organizations.models import Organization


class AuditEventType(models.TextChoices):
    LOGIN_SUCCESS = "login_success", "Login Success"
    LOGIN_FAILED = "login_failed", "Login Failed"
    DATA_MUTATION = "data_mutation", "Data Modification"
    ADMIN_ACTION = "admin_action", "Administrative Action"
    SECURITY_EVENT = "security_event", "Security Event"


class AuditLog(UUIDTimeStampedModel):
    """Immutable audit trail record scoped to an organization when known."""

    organization = models.ForeignKey(
        Organization,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_events",
    )
    actor_email = models.EmailField(blank=True)
    event_type = models.CharField(
        max_length=32, choices=AuditEventType.choices, default=AuditEventType.DATA_MUTATION, db_index=True
    )
    action = models.CharField(max_length=120)
    resource_path = models.CharField(max_length=255, blank=True)
    http_method = models.CharField(max_length=12, blank=True)
    status_code = models.PositiveSmallIntegerField(default=200)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    details = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "event_type"], name="idx_audit_org_type"),
            models.Index(fields=["actor_email", "created_at"], name="idx_audit_email_ts"),
        ]

    def __str__(self) -> str:
        return f"[{self.event_type}] {self.action} ({self.status_code})"
