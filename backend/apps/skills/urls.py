"""Skill taxonomy and proficiency API routes."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    DepartmentSkillGapReportView,
    EmployeeSkillViewSet,
    ProficiencyRubricView,
    SkillCategoryViewSet,
    SkillGapAnalysisView,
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
    path("gap-analysis/", SkillGapAnalysisView.as_view(), name="skill-gap-analysis"),
    path(
        "gap-reports/department/",
        DepartmentSkillGapReportView.as_view(),
        name="skill-gap-department-report",
    ),
    path("", include(router.urls)),
]
