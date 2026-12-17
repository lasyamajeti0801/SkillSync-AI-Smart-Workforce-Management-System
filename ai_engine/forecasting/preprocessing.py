"""Pandas and NumPy preprocessing and feature engineering for workforce ML pipelines."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

EMPLOYEE_FEATURE_COLUMNS: list[str] = [
    "years_of_experience",
    "availability_percentage",
    "utilization_pct",
    "skill_count",
    "avg_proficiency",
    "verified_ratio",
    "mandatory_gap_count",
    "avg_gap_severity",
    "completed_trainings",
    "cert_count",
]

DEMAND_FEATURE_COLUMNS: list[str] = [
    "month_index",
    "department_code",
    "active_projects",
    "avg_utilization_pct",
    "skill_gap_index",
    "attrition_rate",
    "lag_1_headcount",
    "lag_2_headcount",
    "rolling_3_headcount",
]


def preprocess_employee_features(records: Sequence[dict[str, Any]]) -> pd.DataFrame:
    """Clean, impute, clip, and engineer ML-ready employee feature vectors."""
    if not records:
        return pd.DataFrame(columns=["employee_id", *EMPLOYEE_FEATURE_COLUMNS])

    df = pd.DataFrame(list(records)).copy()
    if "employee_id" not in df.columns:
        df["employee_id"] = [f"emp-{i}" for i in range(len(df))]

    defaults: dict[str, float] = {
        "years_of_experience": 1.0,
        "availability_percentage": 100.0,
        "skill_count": 0.0,
        "avg_proficiency": 2.5,
        "verified_ratio": 0.0,
        "mandatory_gap_count": 0.0,
        "avg_gap_severity": 0.0,
        "completed_trainings": 0.0,
        "cert_count": 0.0,
    }
    for col, fallback in defaults.items():
        if col not in df.columns:
            df[col] = fallback
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(fallback)

    df["years_of_experience"] = np.clip(df["years_of_experience"], 0.0, 45.0)
    df["availability_percentage"] = np.clip(df["availability_percentage"], 0.0, 100.0)
    df["utilization_pct"] = 100.0 - df["availability_percentage"]
    df["skill_count"] = np.clip(df["skill_count"], 0.0, 100.0)
    df["avg_proficiency"] = np.clip(df["avg_proficiency"], 0.0, 5.0)
    df["verified_ratio"] = np.clip(df["verified_ratio"], 0.0, 1.0)
    df["mandatory_gap_count"] = np.clip(df["mandatory_gap_count"], 0.0, 50.0)
    df["avg_gap_severity"] = np.clip(df["avg_gap_severity"], 0.0, 5.0)
    df["completed_trainings"] = np.clip(df["completed_trainings"], 0.0, 100.0)
    df["cert_count"] = np.clip(df["cert_count"], 0.0, 50.0)

    ordered = ["employee_id", *EMPLOYEE_FEATURE_COLUMNS]
    return df[ordered].reset_index(drop=True)


def prepare_demand_timeseries(records: Sequence[dict[str, Any]]) -> pd.DataFrame:
    """Engineer lag and rolling statistics from historical department staffing data."""
    if not records:
        return pd.DataFrame(columns=["department", "period", *DEMAND_FEATURE_COLUMNS, "required_headcount"])

    df = pd.DataFrame(list(records)).copy()
    df["period"] = pd.to_datetime(df["period"], errors="coerce")
    df = df.dropna(subset=["period"]).sort_values(["department", "period"]).reset_index(drop=True)

    numeric_cols = [
        "active_projects",
        "avg_utilization_pct",
        "skill_gap_index",
        "attrition_rate",
        "required_headcount",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df.get(col, 0), errors="coerce").ffill().fillna(0.0)

    dept_names = sorted(df["department"].astype(str).unique())
    dept_map = {name: float(idx) for idx, name in enumerate(dept_names)}
    df["department_code"] = df["department"].astype(str).map(dept_map)

    min_period = df["period"].min()
    df["month_index"] = (
        (df["period"].dt.year - min_period.year) * 12
        + (df["period"].dt.month - min_period.month)
    ).astype(float)

    df["lag_1_headcount"] = df.groupby("department")["required_headcount"].shift(1)
    df["lag_2_headcount"] = df.groupby("department")["required_headcount"].shift(2)
    df["lag_1_headcount"] = df["lag_1_headcount"].fillna(df["required_headcount"])
    df["lag_2_headcount"] = df["lag_2_headcount"].fillna(df["lag_1_headcount"])
    df["rolling_3_headcount"] = (
        df.groupby("department")["required_headcount"]
        .transform(lambda s: s.rolling(window=3, min_periods=1).mean())
        .round(3)
    )
    return df


def load_and_prepare_demand_csv(csv_path: str | Path) -> pd.DataFrame:
    """Load synthetic or organization-uploaded CSV workforce history and prepare features."""
    raw = pd.read_csv(csv_path)
    return prepare_demand_timeseries(raw.to_dict(orient="records"))
