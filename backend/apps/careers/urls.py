"""URL routing for career paths and roadmaps."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CareerPathViewSet,
    CareerRoadmapViewSet,
    InternalJobPostingViewSet,
    JobApplicationViewSet,
)

router = DefaultRouter()
router.register("paths", CareerPathViewSet, basename="career-path")
router.register("roadmaps", CareerRoadmapViewSet, basename="career-roadmap")
router.register("jobs", InternalJobPostingViewSet, basename="internal-job")
router.register("applications", JobApplicationViewSet, basename="job-application")

urlpatterns = [
    path("", include(router.urls)),
]
