"""Admin registration for career paths and roadmaps."""

from django.contrib import admin

from .models import CareerPath, CareerRoadmap, InternalJobPosting

admin.site.register(CareerPath)
admin.site.register(CareerRoadmap)
admin.site.register(InternalJobPosting)
