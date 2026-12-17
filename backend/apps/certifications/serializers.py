"""Serializers for employee certifications and validation."""

from pathlib import Path

from rest_framework import serializers

from .models import Certification

ALLOWED_CERT_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}
MAX_CERT_SIZE_BYTES = 5 * 1024 * 1024


class CertificationSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    employee_code = serializers.CharField(source="employee.employee_code", read_only=True)
    skill_name = serializers.CharField(source="skill.name", read_only=True, default=None)

    class Meta:
        model = Certification
        fields = [
            "id",
            "employee",
            "employee_name",
            "employee_code",
            "name",
            "issuing_organization",
            "credential_id",
            "credential_url",
            "skill",
            "skill_name",
            "issue_date",
            "expiry_date",
            "certificate_file",
            "verification_status",
            "verified_by",
            "verified_at",
            "verification_notes",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "verification_status",
            "verified_by",
            "verified_at",
            "verification_notes",
            "created_at",
        ]
        extra_kwargs = {"employee": {"required": False}}

    def validate_certificate_file(self, value):
        if not value:
            return value
        ext = Path(value.name).suffix.lower()
        if ext not in ALLOWED_CERT_EXTENSIONS:
            raise serializers.ValidationError(
                f"Unsupported certificate file type '{ext}'. Allowed: PDF, PNG, JPG."
            )
        if value.size > MAX_CERT_SIZE_BYTES:
            raise serializers.ValidationError("Certificate file exceeds 5 MB limit.")
        return value
