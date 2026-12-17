"""Project management and intelligent matching API routes."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ProjectAssignmentViewSet,
    ProjectMilestoneViewSet,
    ProjectSkillRequirementViewSet,
    ProjectTaskViewSet,
    ProjectViewSet,
)

router = DefaultRouter()
router.register("allocations", ProjectAssignmentViewSet, basename="project-allocation")
router.register("milestones", ProjectMilestoneViewSet, basename="project-milestone")
router.register("tasks", ProjectTaskViewSet, basename="project-task")
router.register(
    "skill-requirements", ProjectSkillRequirementViewSet, basename="project-skill-requirement"
)
router.register("", ProjectViewSet, basename="project")

urlpatterns = [
    path("", include(router.urls)),
]
