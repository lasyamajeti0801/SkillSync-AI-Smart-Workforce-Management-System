"""App configuration for performance management, KPIs, and reviews."""

from django.apps import AppConfig


class PerformanceConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.performance"
    verbose_name = "Performance & Feedback"
