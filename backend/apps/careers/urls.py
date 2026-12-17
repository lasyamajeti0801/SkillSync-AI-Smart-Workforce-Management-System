"""URL routing for career paths and roadmaps."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CareerPathViewSet, CareerRoadmapViewSet, InternalJobPostingViewSet

router = DefaultRouter()
router.register("paths", CareerPathViewSet, basename="career-path")
router.register("roadmaps", CareerRoadmapViewSet, basename="career-roadmap")
router.register("jobs", InternalJobPostingViewSet, basename="internal-job")

urlpatterns = [
    path("", include(router.urls)),
]
