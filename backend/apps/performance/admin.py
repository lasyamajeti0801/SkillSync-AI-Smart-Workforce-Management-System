"""Admin registration for performance models."""

from django.contrib import admin

from .models import (
    FeedbackEntry,
    FeedbackSurvey,
    PerformanceGoal,
    PerformanceIndicator,
    PerformanceReview,
    SurveyResponse,
)

admin.site.register(PerformanceIndicator)
admin.site.register(PerformanceGoal)
admin.site.register(PerformanceReview)
admin.site.register(FeedbackEntry)
admin.site.register(FeedbackSurvey)
admin.site.register(SurveyResponse)
