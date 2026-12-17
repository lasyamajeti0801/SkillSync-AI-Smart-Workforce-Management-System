"""Skill taxonomy and proficiency API routes."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import EmployeeSkillViewSet, SkillCategoryViewSet, SkillViewSet

router = DefaultRouter()
router.register("categories", SkillCategoryViewSet, basename="skill-category")
router.register("mappings", EmployeeSkillViewSet, basename="employee-skill")
router.register("", SkillViewSet, basename="skill")

urlpatterns = [
    path("", include(router.urls)),
]
