"""Unit tests for SHAP TreeExplainer workforce model explanations."""

from ai_engine.explainability.shap_explainer import ShapExplanationService
from ai_engine.forecasting.demand_forecaster import WorkforceDemandForecaster
from ai_engine.recommendations.training_predictor import TrainingRequirementPredictor


def test_shap_explains_training_predictor_and_demand_forecaster():
    service = ShapExplanationService()

    predictor = TrainingRequirementPredictor()
    predictor.fit_and_evaluate()
    train_exp = service.explain_training_predictor(
        predictor,
        [
            {
                "employee_id": "e1",
                "employee_name": "Alex",
                "years_of_experience": 1.0,
                "availability_percentage": 80,
                "skill_count": 2,
                "avg_proficiency": 2.0,
                "verified_ratio": 0.0,
                "mandatory_gap_count": 3,
                "avg_gap_severity": 2.0,
                "completed_trainings": 0,
                "cert_count": 0,
            }
        ],
    )
    assert train_exp["explainer"] == "shap.TreeExplainer"
    assert len(train_exp["explanations"]) == 1
    assert len(train_exp["explanations"][0]["top_drivers"]) == 5

    forecaster = WorkforceDemandForecaster()
    forecaster.fit_and_evaluate()
    fore_exp = service.explain_demand_forecaster(forecaster)
    assert fore_exp["explainer"] == "shap.TreeExplainer"
    assert len(fore_exp["explanations"]) == 2
