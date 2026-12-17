"""URL routing for workforce analytics endpoints."""

from django.urls import path

from .views import SkillClustersView, TrainingPredictionsView, WorkforceForecastView

urlpatterns = [
    path("skill-clusters/", SkillClustersView.as_view(), name="analytics-skill-clusters"),
    path(
        "training-predictions/",
        TrainingPredictionsView.as_view(),
        name="analytics-training-predictions",
    ),
    path("forecasts/", WorkforceForecastView.as_view(), name="analytics-forecasts"),
]
