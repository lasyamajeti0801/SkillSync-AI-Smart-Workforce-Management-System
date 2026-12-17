"""Admin registration for analytics models."""

from django.contrib import admin

from .models import WorkforceForecast

admin.site.register(WorkforceForecast)
