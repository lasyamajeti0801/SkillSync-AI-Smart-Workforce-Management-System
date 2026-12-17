"""Admin registrations for project management models."""

from django.contrib import admin

from .models import (
    Project,
    ProjectAssignment,
    ProjectMilestone,
    ProjectSkillRequirement,
    ProjectTask,
)

admin.site.register(Project)
admin.site.register(ProjectSkillRequirement)
admin.site.register(ProjectMilestone)
admin.site.register(ProjectTask)
admin.site.register(ProjectAssignment)
