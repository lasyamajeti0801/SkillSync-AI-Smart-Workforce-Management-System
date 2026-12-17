"""Integration tests validating full Phase 8 AI model evaluation suite."""

from ai_engine.model_evaluation import run_full_ai_evaluation


def test_full_ai_evaluation_returns_verified_metrics():
    snapshots = run_full_ai_evaluation(version_tag="v1.0.0-test")
    assert len(snapshots) == 4
    by_name = {s["model_name"]: s for s in snapshots}
    assert by_name["resume_skill_extractor"]["metrics"]["f1_score"] >= 0.85
    assert by_name["training_requirement_predictor"]["metrics"]["f1_score"] >= 0.70
    assert by_name["workforce_demand_forecaster"]["metrics"]["rmse"] >= 0.0
    assert by_name["employee_skill_clustering"]["metrics"]["silhouette_score"] is not None
