"""Admin configuration for assessment models."""

from django.contrib import admin

from .models import AssessmentAttempt, AssessmentQuestion, SkillAssessment

admin.site.register(SkillAssessment)
admin.site.register(AssessmentQuestion)
admin.site.register(AssessmentAttempt)
