"""Unit tests for XGBoost workforce demand forecasting and shortage detection."""

from ai_engine.forecasting.demand_forecaster import WorkforceDemandForecaster


def test_xgboost_demand_forecaster_evaluates_and_forecasts():
    forecaster = WorkforceDemandForecaster()
    eval_metrics = forecaster.fit_and_evaluate()
    assert eval_metrics.is_synthetic_baseline is True
    assert eval_metrics.mae >= 0.0
    assert eval_metrics.rmse >= eval_metrics.mae

    plan = forecaster.forecast_departments(
        current_headcounts={"Engineering": 30, "Data & AI": 12},
        horizon_months=3,
    )
    assert plan["model"] == "XGBRegressor"
    assert len(plan["forecasts"]) == 2
    eng = next(f for f in plan["forecasts"] if f["department_name"] == "Engineering")
    assert eng["confidence_lower"] <= eng["predicted_headcount"] <= eng["confidence_upper"]
    assert eng["projected_shortage"] >= 0
