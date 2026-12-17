"""Project management and intelligent matching API routes."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ProjectMilestoneViewSet, ProjectTaskViewSet, ProjectViewSet

router = DefaultRouter()
router.register("milestones", ProjectMilestoneViewSet, basename="project-milestone")
router.register("tasks", ProjectTaskViewSet, basename="project-task")
router.register("", ProjectViewSet, basename="project")

urlpatterns = [
    path("", include(router.urls)),
]
