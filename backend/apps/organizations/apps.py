"""Organizations app configuration."""

from django.apps import AppConfig


class OrganizationsConfig(AppConfig):
    """AppConfig for organizations."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.organizations"
