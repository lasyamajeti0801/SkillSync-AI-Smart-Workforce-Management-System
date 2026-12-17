"""URL routing for certifications endpoints."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CertificationViewSet

router = DefaultRouter()
router.register("", CertificationViewSet, basename="certification")

urlpatterns = [
    path("", include(router.urls)),
]
