"""
prediction_model.py — WattWise ML Prediction & Forecasting Module
Implements Linear Regression and Random Forest Regressor for electricity consumption forecasting.
Includes time-series feature engineering, strict temporal train-test evaluation,
baseline comparison, and multi-horizon (7-day and next-month) forecasting.
"""

from __future__ import annotations

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Minimum records needed to train a meaningful ML model
MIN_RECORDS_FOR_PREDICTION = 6
# Minimum records for time-ordered train/test split evaluation
MIN_RECORDS_FOR_EVAL = 10

FEATURE_COLS = ["month_num", "day", "day_of_week", "row_index", "lag_1", "rolling_mean_3"]


def _build_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Engineer time-series features without data leakage.
    Features used:
      - month_num: 1–12 (captures annual seasonality)
      - day: 1–31 (day of month)
      - day_of_week: 0–6 (weekday vs weekend usage)
      - row_index: sequential time step proxy for long-term trend
      - lag_1: previous period's consumption (shifted)
      - rolling_mean_3: 3-period rolling average of past observations (shifted)
    """
    df = df.copy().sort_values("date").reset_index(drop=True)
    df["date"] = pd.to_datetime(df["date"])
    df["month_num"] = df["date"].dt.month
    df["day"] = df["date"].dt.day
    df["day_of_week"] = df["date"].dt.dayofweek
    df["year"] = df["date"].dt.year
    df["row_index"] = df.index.astype(float)

    # Shifted lag features prevent future data leakage
    df["lag_1"] = df["kwh"].shift(1)
    df["rolling_mean_3"] = df["kwh"].shift(1).rolling(window=3, min_periods=1).mean()

    return df


def _calculate_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    """Calculate MAE, MSE, RMSE, and R2 score."""
    mae = float(mean_absolute_error(y_true, y_pred))
    mse = float(mean_squared_error(y_true, y_pred))
    rmse = float(np.sqrt(mse))
    try:
        r2 = float(r2_score(y_true, y_pred))
    except Exception:
        r2 = 0.0
    return {
        "mae": round(mae, 2),
        "mse": round(mse, 2),
        "rmse": round(rmse, 2),
        "r2": round(r2, 3),
    }


def evaluate_and_compare_models(df: pd.DataFrame) -> dict:
    """
    Train and compare Linear Regression, Random Forest, and a Naive Baseline
    on a strict time-ordered hold-out test set (no random shuffling).

    Returns:
        dict with:
          - comparison_table: DataFrame of performance metrics
          - best_model: name of the winning model
          - models: dict of trained model metadata & test predictions
          - forecast_next_month: dict with predictions per model
          - forecast_7days: DataFrame with 7-step recursive forecast
          - test_comparison_df: DataFrame with actual vs predicted test values
          - status: 'ok' | 'insufficient_data'
    """
    if df is None or df.empty:
        return _insufficient_result(0)

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    n = len(df)

    if n < MIN_RECORDS_FOR_PREDICTION:
        return _insufficient_result(n)

    feat_df = _build_features(df)
    # Drop rows where lag features are null
    valid_df = feat_df.dropna(subset=["lag_1", "rolling_mean_3"]).reset_index(drop=True)
    if len(valid_df) < 4:
        return _insufficient_result(n, reason="insufficient records after feature engineering")

    X = valid_df[FEATURE_COLS].values
    y = valid_df["kwh"].values

    has_eval_split = len(valid_df) >= MIN_RECORDS_FOR_EVAL
    if has_eval_split:
        # Strict temporal split: first 80% train, last 20% test (minimum 2 test records)
        split_idx = max(int(len(X) * 0.8), len(X) - max(2, int(len(X) * 0.2)))
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        test_dates = valid_df.loc[split_idx:, "date"].values
        test_lags = valid_df.loc[split_idx:, "lag_1"].values
    else:
        # Small dataset: train on all, evaluate in-sample for diagnostics
        X_train, X_test = X, X
        y_train, y_test = y, y
        test_dates = valid_df["date"].values
        test_lags = valid_df["lag_1"].values

    # Scale features using training statistics only
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)

    # ── Model 1: Linear Regression ───────────────────────────────────────────
    lr = LinearRegression()
    lr.fit(X_train_s, y_train)
    y_pred_lr = np.maximum(0.0, lr.predict(X_test_s))
    lr_metrics = _calculate_metrics(y_test, y_pred_lr)

    # ── Model 2: Random Forest Regressor ──────────────────────────────────────
    rf = RandomForestRegressor(n_estimators=100, max_depth=5, random_state=42)
    rf.fit(X_train_s, y_train)
    y_pred_rf = np.maximum(0.0, rf.predict(X_test_s))
    rf_metrics = _calculate_metrics(y_test, y_pred_rf)

    # ── Baseline Model: Persistence (Previous Observation yt-1) ───────────────
    y_pred_baseline = np.maximum(0.0, test_lags)
    baseline_metrics = _calculate_metrics(y_test, y_pred_baseline)

    # Comparison DataFrame
    comp_rows = [
        {"Model": "Linear Regression", **lr_metrics},
        {"Model": "Random Forest Regressor", **rf_metrics},
        {"Model": "Naive Baseline (Previous Obs)", **baseline_metrics},
    ]
    comp_df = pd.DataFrame(comp_rows)

    # Determine best model based on lowest RMSE on test set
    if rf_metrics["rmse"] <= lr_metrics["rmse"]:
        best_model_name = "Random Forest Regressor"
        best_model = rf
    else:
        best_model_name = "Linear Regression"
        best_model = lr

    # Fit best model on all available data for future forecasting
    X_all_s = scaler.fit_transform(X)
    lr.fit(X_all_s, y)
    rf.fit(X_all_s, y)

    # In-sample predictions across history
    valid_df["pred_lr"] = np.maximum(0.0, lr.predict(X_all_s)).round(2)
    valid_df["pred_rf"] = np.maximum(0.0, rf.predict(X_all_s)).round(2)

    # ── Next Month Forecast ──────────────────────────────────────────────────
    last_row = valid_df.iloc[-1]
    last_date = df["date"].max()
    if last_date.month == 12:
        next_month_date = last_date.replace(year=last_date.year + 1, month=1, day=1)
    else:
        next_month_date = last_date.replace(month=last_date.month + 1, day=1)

    next_feat = np.array([[
        next_month_date.month,
        next_month_date.day,
        next_month_date.weekday(),
        last_row["row_index"] + 1,
        last_row["kwh"],
        valid_df["kwh"].tail(3).mean(),
    ]])
    next_feat_s = scaler.transform(next_feat)
    next_month_lr = max(0.0, round(float(lr.predict(next_feat_s)[0]), 2))
    next_month_rf = max(0.0, round(float(rf.predict(next_feat_s)[0]), 2))

    # ── Next 7 Days / 7 Steps Recursive Forecast ──────────────────────────────
    seven_day_records = []
    curr_date = last_date
    curr_row_idx = last_row["row_index"]
    recent_kwh_window = list(valid_df["kwh"].tail(3).values)
    curr_lag = float(last_row["kwh"])

    for step in range(1, 8):
        curr_date = curr_date + pd.Timedelta(days=1)
        step_feat = np.array([[
            curr_date.month,
            curr_date.day,
            curr_date.weekday(),
            curr_row_idx + step,
            curr_lag,
            np.mean(recent_kwh_window[-3:]),
        ]])
        step_feat_s = scaler.transform(step_feat)
        step_pred_lr = max(0.0, round(float(lr.predict(step_feat_s)[0]), 2))
        step_pred_rf = max(0.0, round(float(rf.predict(step_feat_s)[0]), 2))
        selected_step_pred = step_pred_rf if best_model_name == "Random Forest Regressor" else step_pred_lr

        seven_day_records.append({
            "step": step,
            "date": curr_date.strftime("%Y-%m-%d"),
            "predicted_lr": step_pred_lr,
            "predicted_rf": step_pred_rf,
            "predicted_kwh": selected_step_pred,
        })
        # Recursive update for next step
        curr_lag = selected_step_pred
        recent_kwh_window.append(selected_step_pred)

    seven_day_df = pd.DataFrame(seven_day_records)

    test_comp_df = pd.DataFrame({
        "date": test_dates,
        "actual": y_test,
        "predicted_lr": y_pred_lr.round(2),
        "predicted_rf": y_pred_rf.round(2),
        "baseline": y_pred_baseline.round(2),
    })

    return {
        "status": "ok",
        "comparison_table": comp_df,
        "best_model": best_model_name,
        "lr_metrics": lr_metrics,
        "rf_metrics": rf_metrics,
        "baseline_metrics": baseline_metrics,
        "forecast_next_month": {
            "linear_regression": next_month_lr,
            "random_forest": next_month_rf,
            "best": next_month_rf if best_model_name == "Random Forest Regressor" else next_month_lr,
            "period": next_month_date.strftime("%B %Y"),
        },
        "forecast_7days": seven_day_df,
        "history_df": valid_df[["date", "kwh", "pred_lr", "pred_rf"]],
        "test_comparison_df": test_comp_df,
        "n_records": n,
        "n_train": len(X_train),
        "n_test": len(X_test),
        "has_eval_split": has_eval_split,
        "message": (
            f"Trained Linear Regression and Random Forest on {len(X_train)} time-ordered observations. "
            f"Evaluated on {len(X_test)} hold-out test periods. "
            f"Best performer: **{best_model_name}** (RMSE: {min(lr_metrics['rmse'], rf_metrics['rmse'])} kWh)."
        ),
    }


def train_and_predict(df: pd.DataFrame, model_type: str = "auto") -> dict:
    """
    Main prediction function ensuring full backwards-compatibility.
    Trains Linear Regression & Random Forest and returns the best or requested forecast.
    """
    comp = evaluate_and_compare_models(df)
    if comp["status"] != "ok":
        return comp

    best_name = comp["best_model"]
    if model_type.lower() == "linear_regression":
        pred_kwh = comp["forecast_next_month"]["linear_regression"]
        model_name = "Linear Regression"
        metrics = comp["lr_metrics"]
    elif model_type.lower() == "random_forest":
        pred_kwh = comp["forecast_next_month"]["random_forest"]
        model_name = "Random Forest Regressor"
        metrics = comp["rf_metrics"]
    else:
        pred_kwh = comp["forecast_next_month"]["best"]
        model_name = best_name
        metrics = comp["rf_metrics"] if best_name == "Random Forest Regressor" else comp["lr_metrics"]

    history = comp["history_df"].copy()
    history["predicted_kwh"] = history["pred_rf"] if model_name == "Random Forest Regressor" else history["pred_lr"]

    return {
        "predicted_kwh": pred_kwh,
        "mae": metrics["mae"],
        "mse": metrics["mse"],
        "rmse": metrics["rmse"],
        "r2": metrics["r2"],
        "model_used": model_name,
        "status": "ok",
        "message": (
            f"Predicted next-month consumption using **{model_name}**: **{pred_kwh} kWh**. "
            f"Test MAE: {metrics['mae']} kWh, RMSE: {metrics['rmse']} kWh."
        ),
        "history_df": history[["date", "kwh", "predicted_kwh"]],
        "forecast_7days": comp["forecast_7days"],
        "comparison_table": comp["comparison_table"],
        "test_comparison_df": comp["test_comparison_df"],
        "n_records": comp["n_records"],
        "next_period": comp["forecast_next_month"]["period"],
    }


def simple_average_prediction(df: pd.DataFrame) -> dict:
    """
    Fallback for 3–5 records using weighted moving average.
    """
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    n = len(df)

    if n < 3:
        return _insufficient_result(n)

    recent = df["kwh"].tail(min(n, 6)).values
    weights = np.arange(1, len(recent) + 1, dtype=float)
    weights /= weights.sum()
    predicted = float(np.dot(weights, recent))
    predicted = max(0.0, round(predicted, 2))

    last_date = df["date"].max()
    if last_date.month == 12:
        next_date = last_date.replace(year=last_date.year + 1, month=1, day=1)
    else:
        next_date = last_date.replace(month=last_date.month + 1, day=1)

    # 7-day placeholder for fallback
    seven_days = []
    for step in range(1, 8):
        d = last_date + pd.Timedelta(days=step)
        seven_days.append({
            "step": step,
            "date": d.strftime("%Y-%m-%d"),
            "predicted_lr": predicted,
            "predicted_rf": predicted,
            "predicted_kwh": predicted,
        })

    return {
        "predicted_kwh": predicted,
        "mae": None,
        "mse": None,
        "rmse": None,
        "r2": None,
        "model_used": "Weighted Moving Average (Fallback)",
        "status": "fallback",
        "message": (
            f"Predicted next-month consumption: **{predicted} kWh** "
            f"(weighted average across {len(recent)} records). "
            f"Add at least {MIN_RECORDS_FOR_PREDICTION} records to enable full ML model comparison."
        ),
        "history_df": df[["date", "kwh"]],
        "forecast_7days": pd.DataFrame(seven_days),
        "n_records": n,
        "next_period": next_date.strftime("%B %Y"),
    }


def get_prediction(df: pd.DataFrame) -> dict:
    """Main prediction entry point."""
    if df is None or df.empty:
        return _insufficient_result(0)

    n = len(df)
    if n < 3:
        return _insufficient_result(n)
    elif n < MIN_RECORDS_FOR_PREDICTION:
        return simple_average_prediction(df)
    else:
        return train_and_predict(df)


def _insufficient_result(n: int, reason: str = "") -> dict:
    """Return a standard 'insufficient data' response with explanation."""
    extra = f" ({reason})" if reason else ""
    return {
        "predicted_kwh": None,
        "mae": None,
        "mse": None,
        "rmse": None,
        "r2": None,
        "model_used": "None",
        "status": "insufficient_data",
        "message": (
            f"Insufficient historical data for machine learning forecasting{extra}. "
            f"Currently available: {n} record(s). "
            f"At least {MIN_RECORDS_FOR_PREDICTION} records are required to train Scikit-learn models "
            "and prevent misleading projections."
        ),
        "history_df": pd.DataFrame(),
        "forecast_7days": pd.DataFrame(),
        "comparison_table": pd.DataFrame(),
        "n_records": n,
        "next_period": "N/A",
    }
