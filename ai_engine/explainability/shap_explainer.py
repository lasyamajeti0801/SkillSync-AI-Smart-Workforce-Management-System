"""TreeExplainer SHAP explanations for Random Forest and XGBoost workforce models."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import numpy as np
import shap

from ai_engine.forecasting.demand_forecaster import WorkforceDemandForecaster
from ai_engine.forecasting.preprocessing import (
    DEMAND_FEATURE_COLUMNS,
    EMPLOYEE_FEATURE_COLUMNS,
    preprocess_employee_features,
)
from ai_engine.recommendations.training_predictor import TrainingRequirementPredictor


def _normalize_binary_shap_matrix(raw_values: Any, n_samples: int, n_features: int) -> np.ndarray:
    """Handle shape differences across SHAP versions for binary vs regression trees."""
    if isinstance(raw_values, list):
        arr = np.asarray(raw_values[-1], dtype=np.float64)
        return arr.reshape(n_samples, n_features)
    arr = np.asarray(raw_values, dtype=np.float64)
    if arr.ndim == 3 and arr.shape[2] >= 2:
        return arr[:, :, 1]
    return arr.reshape(n_samples, n_features)


class ShapExplanationService:
    """Computes local and global Shapley feature attributions for supported tree models."""

    def explain_training_predictor(
        self,
        predictor: TrainingRequirementPredictor,
        records: Sequence[dict[str, Any]],
        top_k: int = 5,
    ) -> dict[str, Any]:
        """Explain Random Forest training urgency predictions using shap.TreeExplainer."""
        if not predictor.is_trained:
            predictor.fit_and_evaluate(is_synthetic_baseline=True)
        if not records:
            return {"model": "RandomForestClassifier", "explanations": [], "global_importance": {}}

        df = preprocess_employee_features(records)
        x = df[EMPLOYEE_FEATURE_COLUMNS].to_numpy(dtype=np.float64)
        explainer = shap.TreeExplainer(predictor.model)
        shap_vals = _normalize_binary_shap_matrix(
            explainer.shap_values(x), n_samples=len(records), n_features=len(EMPLOYEE_FEATURE_COLUMNS)
        )

        global_imp = {
            col: round(float(val), 4)
            for col, val in zip(
                EMPLOYEE_FEATURE_COLUMNS, np.mean(np.abs(shap_vals), axis=0), strict=True
            )
        }
        items: list[dict[str, Any]] = []
        for idx, rec in enumerate(records):
            row_vals = shap_vals[idx]
            ranked_indices = np.argsort(np.abs(row_vals))[::-1][:top_k]
            drivers = [
                {
                    "feature": EMPLOYEE_FEATURE_COLUMNS[f_idx],
                    "feature_value": round(float(x[idx, f_idx]), 3),
                    "shap_contribution": round(float(row_vals[f_idx]), 4),
                    "direction": "increases_need" if row_vals[f_idx] >= 0 else "decreases_need",
                }
                for f_idx in ranked_indices
            ]
            items.append(
                {
                    "employee_id": str(rec.get("employee_id", df.loc[idx, "employee_id"])),
                    "employee_name": rec.get("employee_name", ""),
                    "top_drivers": drivers,
                }
            )

        return {
            "model": "RandomForestClassifier",
            "explainer": "shap.TreeExplainer",
            "global_mean_abs_shap": global_imp,
            "explanations": items,
        }

    def explain_demand_forecaster(
        self, forecaster: WorkforceDemandForecaster, top_k: int = 5
    ) -> dict[str, Any]:
        """Explain latest department headcount demand predictions using shap.TreeExplainer."""
        if forecaster.df is None or forecaster.evaluation is None:
            forecaster.fit_and_evaluate()
        assert forecaster.df is not None

        latest_rows = (
            forecaster.df.sort_values("month_index").groupby("department", as_index=False).last()
        )
        x = latest_rows[DEMAND_FEATURE_COLUMNS].to_numpy(dtype=np.float64)
        explainer = shap.TreeExplainer(forecaster.model)
        shap_vals = _normalize_binary_shap_matrix(
            explainer.shap_values(x),
            n_samples=len(latest_rows),
            n_features=len(DEMAND_FEATURE_COLUMNS),
        )

        global_imp = {
            col: round(float(val), 4)
            for col, val in zip(
                DEMAND_FEATURE_COLUMNS, np.mean(np.abs(shap_vals), axis=0), strict=True
            )
        }
        explanations: list[dict[str, Any]] = []
        for idx, row in latest_rows.iterrows():
            row_vals = shap_vals[idx]
            ranked = np.argsort(np.abs(row_vals))[::-1][:top_k]
            explanations.append(
                {
                    "department": str(row["department"]),
                    "top_drivers": [
                        {
                            "feature": DEMAND_FEATURE_COLUMNS[f_idx],
                            "feature_value": round(float(x[idx, f_idx]), 3),
                            "shap_contribution": round(float(row_vals[f_idx]), 4),
                            "direction": "increases_demand"
                            if row_vals[f_idx] >= 0
                            else "decreases_demand",
                        }
                        for f_idx in ranked
                    ],
                }
            )

        return {
            "model": "XGBRegressor",
            "explainer": "shap.TreeExplainer",
            "global_mean_abs_shap": global_imp,
            "explanations": explanations,
        }
