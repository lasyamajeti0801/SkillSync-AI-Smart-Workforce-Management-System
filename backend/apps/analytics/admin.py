"""Admin registration for analytics models."""

from django.contrib import admin

from .models import AIModelVersion, AssistantMessage, OrganizationPolicyDocument, WorkforceForecast

admin.site.register(WorkforceForecast)
admin.site.register(AIModelVersion)
admin.site.register(OrganizationPolicyDocument)
admin.site.register(AssistantMessage)
