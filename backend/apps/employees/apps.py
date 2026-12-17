"""Employees app configuration."""

from django.apps import AppConfig


class EmployeesConfig(AppConfig):
    """AppConfig for employees."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.employees"
