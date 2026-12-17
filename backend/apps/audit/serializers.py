"""Serializers for audit log viewing."""

from rest_framework import serializers

from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = [
            "id",
            "organization",
            "actor",
            "actor_email",
            "event_type",
            "action",
            "resource_path",
            "http_method",
            "status_code",
            "ip_address",
            "details",
            "created_at",
        ]
        read_only_fields = fields
