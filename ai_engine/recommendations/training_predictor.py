"""Random Forest classifier predicting employee training requirement urgency."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

from ai_engine.forecasting.preprocessing import (
    EMPLOYEE_FEATURE_COLUMNS,
    preprocess_employee_features,
)


def generate_synthetic_training_corpus(
    n_samples: int = 180, seed: int = 42
) -> tuple[list[dict[str, Any]], list[int]]:
    """Generate clearly labeled synthetic workforce calibration data for baseline training."""
    rng = np.random.default_rng(seed)
    records: list[dict[str, Any]] = []
    labels: list[int] = []
    for idx in range(n_samples):
        exp = float(rng.uniform(0.5, 14.0))
        avail = float(rng.uniform(10.0, 100.0))
        skills = int(rng.integers(1, 10))
        avg_prof = float(rng.uniform(1.2, 4.9))
        verified = float(rng.uniform(0.0, 1.0))
        mand_gaps = int(rng.integers(0, 5))
        gap_sev = float(mand_gaps * rng.uniform(0.4, 1.3))
        completed = int(rng.integers(0, 6))
        certs = int(rng.integers(0, 4))

        # Ground-truth synthetic rule with realistic stochastic variance
        urgency_logit = (
            1.4 * mand_gaps
            + 0.9 * gap_sev
            + (3.2 - avg_prof) * 1.1
            - 0.45 * completed
            - 0.35 * verified
            + float(rng.normal(0.0, 0.35))
        )
        label = 1 if urgency_logit >= 1.6 else 0
        records.append(
            {
                "employee_id": f"syn-{idx}",
                "years_of_experience": round(exp, 1),
                "availability_percentage": round(avail, 0),
                "skill_count": skills,
                "avg_proficiency": round(avg_prof, 2),
                "verified_ratio": round(verified, 2),
                "mandatory_gap_count": mand_gaps,
                "avg_gap_severity": round(gap_sev, 2),
                "completed_trainings": completed,
                "cert_count": certs,
            }
        )
        labels.append(label)
    return records, labels


@dataclass(slots=True)
class PredictorEvaluation:
    precision: float
    recall: float
    f1_score: float
    train_size: int
    test_size: int
    is_synthetic_baseline: bool

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class TrainingRequirementPredictor:
    """Predicts whether each employee requires priority training using Random Forest."""

    def __init__(self, n_estimators: int = 120, random_state: int = 42):
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=6,
            random_state=random_state,
            class_weight="balanced",
        )
        self.is_trained = False
        self.evaluation: PredictorEvaluation | None = None

    def fit_and_evaluate(
        self,
        records: Sequence[dict[str, Any]] | None = None,
        labels: Sequence[int] | None = None,
        is_synthetic_baseline: bool = False,
    ) -> PredictorEvaluation:
        """Fit Random Forest on labeled workforce records (or synthetic baseline) and evaluate."""
        if records is None or labels is None or len(records) < 20:
            records, labels = generate_synthetic_training_corpus()
            is_synthetic_baseline = True

        df = preprocess_employee_features(records)
        x = df[EMPLOYEE_FEATURE_COLUMNS].to_numpy(dtype=np.float64)
        y = np.asarray(labels, dtype=np.int64)

        x_train, x_test, y_train, y_test = train_test_split(
            x, y, test_size=0.25, random_state=42, stratify=y if len(set(y)) > 1 else None
        )
        self.model.fit(x_train, y_train)
        preds = self.model.predict(x_test)

        eval_result = PredictorEvaluation(
            precision=round(float(precision_score(y_test, preds, zero_division=0)), 4),
            recall=round(float(recall_score(y_test, preds, zero_division=0)), 4),
            f1_score=round(float(f1_score(y_test, preds, zero_division=0)), 4),
            train_size=len(x_train),
            test_size=len(x_test),
            is_synthetic_baseline=is_synthetic_baseline,
        )
        # Refit on full corpus for inference after measuring held-out split
        self.model.fit(x, y)
        self.is_trained = True
        self.evaluation = eval_result
        return eval_result

    def predict_employees(
        self, employee_records: Sequence[dict[str, Any]]
    ) -> dict[str, Any]:
        """Predict training priority probabilities for tenant employees."""
        if not self.is_trained:
            self.fit_and_evaluate(is_synthetic_baseline=True)

        if not employee_records:
            return {
                "model": "RandomForestClassifier",
                "evaluation": self.evaluation.to_dict() if self.evaluation else None,
                "predictions": [],
                "feature_importances": self.get_feature_importances(),
            }

        df = preprocess_employee_features(employee_records)
        x = df[EMPLOYEE_FEATURE_COLUMNS].to_numpy(dtype=np.float64)
        probs = self.model.predict_proba(x)
        # Probability of class 1 (training required)
        pos_idx = list(self.model.classes_).index(1) if 1 in self.model.classes_ else 0

        results: list[dict[str, Any]] = []
        for idx, row in enumerate(employee_records):
            prob = round(float(probs[idx, pos_idx]), 4)
            priority = "high" if prob >= 0.7 else "medium" if prob >= 0.4 else "low"
            results.append(
                {
                    "employee_id": str(row.get("employee_id", df.loc[idx, "employee_id"])),
                    "employee_name": row.get("employee_name", ""),
                    "employee_code": row.get("employee_code", ""),
                    "training_need_probability": prob,
                    "needs_priority_training": prob >= 0.5,
                    "priority_tier": priority,
                    "mandatory_gap_count": int(df.loc[idx, "mandatory_gap_count"]),
                    "avg_proficiency": round(float(df.loc[idx, "avg_proficiency"]), 2),
                }
            )

        results.sort(key=lambda r: r["training_need_probability"], reverse=True)
        return {
            "model": "RandomForestClassifier",
            "advisory_only": True,
            "evaluation": self.evaluation.to_dict() if self.evaluation else None,
            "feature_importances": self.get_feature_importances(),
            "predictions": results,
        }

    def get_feature_importances(self) -> dict[str, float]:
        if not self.is_trained:
            return {}
        return {
            col: round(float(imp), 4)
            for col, imp in zip(EMPLOYEE_FEATURE_COLUMNS, self.model.feature_importances_, strict=True)
        }
