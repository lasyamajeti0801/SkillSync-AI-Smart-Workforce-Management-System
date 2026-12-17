"""Serializers and real-time Channel broadcast helpers for notifications."""

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from rest_framework import serializers

from .models import Notification, NotificationCategory, NotificationPreference


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            "id",
            "recipient",
            "title",
            "message",
            "category",
            "is_read",
            "read_at",
            "metadata",
            "created_at",
        ]
        read_only_fields = ["id", "recipient", "is_read", "read_at", "created_at"]


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationPreference
        fields = [
            "id",
            "in_app_enabled",
            "email_enabled",
            "training_reminders",
            "project_alerts",
            "certification_expiry_alerts",
        ]
        read_only_fields = ["id"]


def dispatch_realtime_notification(
    *,
    organization,
    recipient,
    title: str,
    message: str,
    category: str = NotificationCategory.SYSTEM,
    metadata: dict | None = None,
) -> Notification:
    """Create a Notification record and emit a WebSocket push via Django Channels."""
    notif = Notification.objects.create(
        organization=organization,
        recipient=recipient,
        title=title,
        message=message,
        category=category,
        metadata=metadata or {},
    )
    layer = get_channel_layer()
    if layer is not None:
        async_to_sync(layer.group_send)(
            f"user_{recipient.id}",
            {
                "type": "notification.message",
                "payload": NotificationSerializer(notif).data,
            },
        )
    return notif
