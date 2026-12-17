"""Admin registration for performance models."""

from django.contrib import admin

from .models import PerformanceGoal, PerformanceIndicator, PerformanceReview

admin.site.register(PerformanceIndicator)
admin.site.register(PerformanceGoal)
admin.site.register(PerformanceReview)
