"""Celery tasks and helper routines for certification expiry monitoring and reminders."""

from datetime import timedelta

from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone

from .models import Certification, VerificationStatus


def process_certification_expiry(
    days_ahead: int = 30, organization_id: str | None = None
) -> dict:
    """Flag expired credentials and dispatch renewal reminders for upcoming expirations."""
    now = timezone.now()
    today = now.date()
    horizon = today + timedelta(days=days_ahead)
    recent_cutoff = now - timedelta(days=7)

    qs = Certification.objects.select_related("employee", "organization")
    if organization_id:
        qs = qs.filter(organization_id=organization_id)

    # Mark overdue non-rejected credentials as expired
    overdue_qs = qs.filter(
        expiry_date__lt=today,
        verification_status__in=[VerificationStatus.VERIFIED, VerificationStatus.PENDING],
    )
    expired_marked = overdue_qs.update(verification_status=VerificationStatus.EXPIRED)

    expiring_qs = qs.filter(
        expiry_date__gte=today,
        expiry_date__lte=horizon,
        verification_status__in=[VerificationStatus.VERIFIED, VerificationStatus.PENDING],
    ).order_by("expiry_date")

    reminded_items: list[dict] = []
    for cert in expiring_qs:
        if cert.reminder_sent_at and cert.reminder_sent_at >= recent_cutoff:
            continue
        days_left = (cert.expiry_date - today).days
        recipient = cert.employee.email
        if recipient:
            send_mail(
                subject=f"[SkillSync AI] Certification Renewal Reminder: {cert.name}",
                message=(
                    f"Hello {cert.employee.full_name},\n\n"
                    f"Your certification '{cert.name}' ({cert.issuing_organization}) expires in "
                    f"{days_left} day(s) on {cert.expiry_date}. Please submit your renewal."
                ),
                from_email=None,
                recipient_list=[recipient],
                fail_silently=True,
            )
        cert.reminder_sent_at = now
        cert.save(update_fields=["reminder_sent_at"])
        reminded_items.append(
            {
                "certification_id": str(cert.id),
                "employee_name": cert.employee.full_name,
                "name": cert.name,
                "expiry_date": str(cert.expiry_date),
                "days_remaining": days_left,
            }
        )

    return {
        "days_ahead": days_ahead,
        "expired_marked": expired_marked,
        "reminders_sent": len(reminded_items),
        "items": reminded_items,
    }


@shared_task(name="certifications.send_expiry_reminders")
def send_certification_expiry_reminders(
    days_ahead: int = 30, organization_id: str | None = None
) -> dict:
    """Async Celery entrypoint for periodic certification renewal reminders."""
    return process_certification_expiry(days_ahead=days_ahead, organization_id=organization_id)
