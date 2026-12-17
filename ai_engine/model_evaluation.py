"""Unified AI evaluation and model version snapshot runner."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from ai_engine.forecasting.demand_forecaster import WorkforceDemandForecaster
from ai_engine.recommendations.training_predictor import TrainingRequirementPredictor
from ai_engine.resume_parser.evaluator import evaluate_skill_extraction
from ai_engine.skill_analysis.clustering import EmployeeSkillClusterer, EmployeeSkillVectorInput


def run_full_ai_evaluation(version_tag: str = "v1.0.0") -> list[dict[str, Any]]:
    """Execute measurable validation across SkillSync AI models without fabricated numbers."""
    # 1. NLP Resume Extractor
    resume_eval = evaluate_skill_extraction()

    # 2. Random Forest Training Requirement Predictor
    rf_predictor = TrainingRequirementPredictor()
    rf_eval = rf_predictor.fit_and_evaluate()

    # 3. XGBoost Workforce Demand Forecaster
    xgb_forecaster = WorkforceDemandForecaster()
    xgb_eval = xgb_forecaster.fit_and_evaluate()

    # 4. K-Means Employee Clustering
    sample_emps = [
        EmployeeSkillVectorInput("s1", "S1", "A", 5, {"Python": 5, "Django": 4}),
        EmployeeSkillVectorInput("s2", "S2", "B", 4, {"Python": 4, "Django": 4}),
        EmployeeSkillVectorInput("s3", "S3", "C", 4, {"React": 5, "TypeScript": 5}),
        EmployeeSkillVectorInput("s4", "S4", "D", 3, {"React": 4, "TypeScript": 4}),
    ]
    clust_res = EmployeeSkillClusterer().cluster(sample_emps, n_clusters=2)

    return [
        {
            "model_name": "resume_skill_extractor",
            "version_tag": version_tag,
            "algorithm": "Keyword/Regex Boundary NLP",
            "metrics": asdict(resume_eval),
            "is_synthetic_baseline": True,
            "dataset_summary": f"Labeled synthetic resume benchmark ({resume_eval.sample_count} resumes)",
        },
        {
            "model_name": "training_requirement_predictor",
            "version_tag": version_tag,
            "algorithm": "RandomForestClassifier",
            "metrics": rf_eval.to_dict(),
            "is_synthetic_baseline": rf_eval.is_synthetic_baseline,
            "dataset_summary": f"180 synthetic workforce records (test={rf_eval.test_size})",
        },
        {
            "model_name": "workforce_demand_forecaster",
            "version_tag": version_tag,
            "algorithm": "XGBRegressor",
            "metrics": xgb_eval.to_dict(),
            "is_synthetic_baseline": xgb_eval.is_synthetic_baseline,
            "dataset_summary": "datasets/synthetic_workforce_history.csv (24 monthly rows)",
        },
        {
            "model_name": "employee_skill_clustering",
            "version_tag": version_tag,
            "algorithm": "KMeans + StandardScaler",
            "metrics": {
                "silhouette_score": clust_res.silhouette_score,
                "n_clusters": clust_res.n_clusters,
            },
            "is_synthetic_baseline": True,
            "dataset_summary": "4 synthetic reference employee competency profiles",
        },
    ]
