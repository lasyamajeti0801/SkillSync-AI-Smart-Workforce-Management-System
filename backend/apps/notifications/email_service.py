"""Preference-aware email and in-app notification dispatch helpers."""

from __future__ import annotations

from django.conf import settings
from django.core.mail import send_mail

from .models import NotificationCategory, NotificationPreference
from .serializers import dispatch_realtime_notification


def send_workforce_email(*, recipient_email: str, subject: str, body: str) -> bool:
    """Send an operational workforce email via Django configured email backend."""
    if not recipient_email:
        return False
    send_mail(
        subject=f"[SkillSync AI] {subject}",
        message=body,
        from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@skillsync.local"),
        recipient_list=[recipient_email],
        fail_silently=True,
    )
    return True


def notify_user(
    *,
    organization,
    recipient,
    title: str,
    message: str,
    category: str = NotificationCategory.SYSTEM,
    metadata: dict | None = None,
) -> dict[str, bool]:
    """Deliver in-app WebSocket/REST notification and email honoring user preferences."""
    if recipient is None:
        return {"in_app_sent": False, "email_sent": False}

    pref, _ = NotificationPreference.objects.get_or_create(
        user=recipient,
        defaults={"organization": organization or recipient.organization},
    )

    category_enabled = True
    if category == NotificationCategory.TRAINING_REMINDER:
        category_enabled = pref.training_reminders
    elif category == NotificationCategory.PROJECT_ASSIGNMENT:
        category_enabled = pref.project_alerts
    elif category == NotificationCategory.CERTIFICATION_EXPIRY:
        category_enabled = pref.certification_expiry_alerts

    in_app_sent = False
    email_sent = False
    if category_enabled and pref.in_app_enabled:
        dispatch_realtime_notification(
            organization=organization,
            recipient=recipient,
            title=title,
            message=message,
            category=category,
            metadata=metadata,
        )
        in_app_sent = True

    if category_enabled and pref.email_enabled and recipient.email:
        email_sent = send_workforce_email(
            recipient_email=recipient.email,
            subject=title,
            body=message,
        )

    return {"in_app_sent": in_app_sent, "email_sent": email_sent}
