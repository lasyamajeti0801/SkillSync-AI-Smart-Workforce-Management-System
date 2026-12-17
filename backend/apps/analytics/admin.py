"""Admin registration for analytics models."""

from django.contrib import admin

from .models import AIModelVersion, WorkforceForecast

admin.site.register(WorkforceForecast)
admin.site.register(AIModelVersion)
