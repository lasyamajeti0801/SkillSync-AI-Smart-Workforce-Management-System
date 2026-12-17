"""Celery async tasks for training reminders and email digests."""

from celery import shared_task

from apps.training.models import EnrollmentStatus, TrainingEnrollment

from .email_service import notify_user
from .models import NotificationCategory


def send_incomplete_training_reminders(organization_id: str | None = None) -> int:
    """Dispatch training reminder emails and alerts for active/incomplete enrollments."""
    qs = TrainingEnrollment.objects.filter(
        status__in=[EnrollmentStatus.ENROLLED, EnrollmentStatus.IN_PROGRESS]
    ).select_related("employee__user", "course", "organization")
    if organization_id:
        qs = qs.filter(organization_id=organization_id)

    sent_count = 0
    for enr in qs:
        user = enr.employee.user
        if not user:
            continue
        res = notify_user(
            organization=enr.organization,
            recipient=user,
            title=f"Training Reminder: {enr.course.title}",
            message=(
                f"You are currently at {enr.progress_percentage}% completion for "
                f"{enr.course.code} ({enr.course.title}). Continue your learning path when ready."
            ),
            category=NotificationCategory.TRAINING_REMINDER,
            metadata={"course_id": str(enr.course_id), "enrollment_id": str(enr.id)},
        )
        if res["email_sent"] or res["in_app_sent"]:
            sent_count += 1
    return sent_count


@shared_task(name="notifications.dispatch_training_reminders")
def dispatch_training_reminders_task(organization_id: str | None = None) -> int:
    """Celery task entrypoint for scheduled training reminder emails."""
    return send_incomplete_training_reminders(organization_id=organization_id)
