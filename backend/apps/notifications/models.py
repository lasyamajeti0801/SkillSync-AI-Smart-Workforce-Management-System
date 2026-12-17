"""Database models for in-app notifications and user delivery preferences."""

from django.conf import settings
from django.db import models

from apps.organizations.tenant import TenantScopedModel


class NotificationCategory(models.TextChoices):
    TRAINING_REMINDER = "training_reminder", "Training Reminder"
    PROJECT_ASSIGNMENT = "project_assignment", "Project Assignment"
    CERTIFICATION_EXPIRY = "certification_expiry", "Certification Expiry"
    ASSESSMENT = "assessment", "Skill Assessment"
    SYSTEM = "system", "System Alert"


class Notification(TenantScopedModel):
    """Per-user in-app notification delivered over REST and Django Channels WebSockets."""

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    category = models.CharField(
        max_length=32,
        choices=NotificationCategory.choices,
        default=NotificationCategory.SYSTEM,
        db_index=True,
    )
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipient", "is_read"], name="idx_notif_recip_read"),
        ]

    def __str__(self) -> str:
        return f"{self.recipient.email}: {self.title}"


class NotificationPreference(TenantScopedModel):
    """Configurable notification channels and event subscriptions per user."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notification_preference",
    )
    in_app_enabled = models.BooleanField(default=True)
    email_enabled = models.BooleanField(default=True)
    training_reminders = models.BooleanField(default=True)
    project_alerts = models.BooleanField(default=True)
    certification_expiry_alerts = models.BooleanField(default=True)
