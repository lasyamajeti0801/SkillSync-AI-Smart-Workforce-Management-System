"""Unit tests for workforce feature engineering and time-series preprocessing."""

from pathlib import Path

from ai_engine.forecasting.preprocessing import (
    DEMAND_FEATURE_COLUMNS,
    EMPLOYEE_FEATURE_COLUMNS,
    load_and_prepare_demand_csv,
    preprocess_employee_features,
)


def test_preprocess_employee_features_clips_and_imputes():
    df = preprocess_employee_features(
        [
            {
                "employee_id": "e1",
                "years_of_experience": 99,
                "availability_percentage": 25,
                "skill_count": 6,
                "avg_proficiency": 4.2,
                "verified_ratio": 0.5,
            },
            {"employee_id": "e2"},
        ]
    )
    assert list(df.columns) == ["employee_id", *EMPLOYEE_FEATURE_COLUMNS]
    assert df.loc[0, "years_of_experience"] == 45.0
    assert df.loc[0, "utilization_pct"] == 75.0
    assert df.loc[1, "availability_percentage"] == 100.0


def test_load_and_prepare_demand_csv_creates_lags():
    csv_path = (
        Path(__file__).resolve().parents[2] / "datasets" / "synthetic_workforce_history.csv"
    )
    df = load_and_prepare_demand_csv(csv_path)
    assert len(df) == 24
    for col in DEMAND_FEATURE_COLUMNS:
        assert col in df.columns
        assert df[col].isna().sum() == 0
