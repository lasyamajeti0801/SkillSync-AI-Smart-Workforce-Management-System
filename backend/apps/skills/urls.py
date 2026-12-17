"""Skill taxonomy and proficiency API routes."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    EmployeeSkillViewSet,
    ProficiencyRubricView,
    SkillCategoryViewSet,
    SkillMatrixView,
    SkillViewSet,
)

router = DefaultRouter()
router.register("categories", SkillCategoryViewSet, basename="skill-category")
router.register("mappings", EmployeeSkillViewSet, basename="employee-skill")
router.register("", SkillViewSet, basename="skill")

urlpatterns = [
    path("proficiency-levels/", ProficiencyRubricView.as_view(), name="skill-proficiency-levels"),
    path("matrix/", SkillMatrixView.as_view(), name="skill-matrix"),
    path("", include(router.urls)),
]
