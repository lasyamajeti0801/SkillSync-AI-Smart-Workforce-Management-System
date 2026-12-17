"""Admin registration for career paths and roadmaps."""

from django.contrib import admin

from .models import CareerPath, CareerRoadmap

admin.site.register(CareerPath)
admin.site.register(CareerRoadmap)
