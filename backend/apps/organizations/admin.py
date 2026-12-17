"""Admin registrations for organization models."""

from django.contrib import admin

from .models import Branch, Organization, OrganizationSettings

admin.site.register(Organization)
admin.site.register(Branch)
admin.site.register(OrganizationSettings)
