"""Unit tests for Random Forest training requirement predictor."""

from ai_engine.recommendations.training_predictor import TrainingRequirementPredictor


def test_random_forest_training_predictor_evaluates_and_prioritizes():
    predictor = TrainingRequirementPredictor()
    evaluation = predictor.fit_and_evaluate()
    assert evaluation.is_synthetic_baseline is True
    assert evaluation.f1_score >= 0.70

    output = predictor.predict_employees(
        [
            {
                "employee_id": "high-gap",
                "employee_name": "High Gap",
                "years_of_experience": 1.5,
                "availability_percentage": 80,
                "skill_count": 2,
                "avg_proficiency": 1.8,
                "verified_ratio": 0.0,
                "mandatory_gap_count": 4,
                "avg_gap_severity": 2.5,
                "completed_trainings": 0,
                "cert_count": 0,
            },
            {
                "employee_id": "low-gap",
                "employee_name": "Senior Ready",
                "years_of_experience": 8.0,
                "availability_percentage": 40,
                "skill_count": 8,
                "avg_proficiency": 4.6,
                "verified_ratio": 0.9,
                "mandatory_gap_count": 0,
                "avg_gap_severity": 0.0,
                "completed_trainings": 5,
                "cert_count": 3,
            },
        ]
    )
    preds = output["predictions"]
    assert preds[0]["employee_id"] == "high-gap"
    assert preds[0]["training_need_probability"] > preds[1]["training_need_probability"]
    assert preds[0]["needs_priority_training"] is True
