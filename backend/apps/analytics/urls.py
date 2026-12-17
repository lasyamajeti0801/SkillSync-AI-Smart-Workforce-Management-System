"""URL routing for workforce analytics endpoints."""

from django.urls import path

from .views import SkillClustersView

urlpatterns = [
    path("skill-clusters/", SkillClustersView.as_view(), name="analytics-skill-clusters"),
]
