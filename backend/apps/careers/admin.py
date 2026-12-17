"""Admin registration for career paths and roadmaps."""

from django.contrib import admin

from .models import CareerPath, CareerRoadmap, InternalJobPosting, JobApplication

admin.site.register(CareerPath)
admin.site.register(CareerRoadmap)
admin.site.register(InternalJobPosting)
admin.site.register(JobApplication)
