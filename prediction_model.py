"""
prediction_model.py — WattWise ML Prediction & Forecasting Module
Implements Linear Regression (Ridge-regularized) and Random Forest Regressor for electricity consumption forecasting.
Includes cyclical time-series feature engineering, strict temporal train-test evaluation,
baseline comparison, and multi-horizon (7-day and next-month) forecasting.
"""

from __future__ import annotations

import pandas as pd
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from bill_calculator import calculate_simple_bill

# Minimum records needed to train a meaningful ML model
MIN_RECORDS_FOR_PREDICTION = 6
# Minimum records for time-ordered train/test split evaluation
MIN_RECORDS_FOR_EVAL = 10

FEATURE_COLS = ["month_sin", "month_cos", "row_index", "lag_1", "rolling_mean_3"]


def _sanitize_consumption_df(df: pd.DataFrame) -> pd.DataFrame:
    """Validate and clean raw consumption data, preserving chronological ordering."""
    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        return pd.DataFrame(columns=["date", "kwh", "tariff"])

    clean = df.copy()
    cols_lower = {str(c).lower().strip(): c for c in clean.columns}
    if "date" in cols_lower and cols_lower["date"] != "date":
        clean = clean.rename(columns={cols_lower["date"]: "date"})
    if "kwh" in cols_lower and cols_lower["kwh"] != "kwh":
        clean = clean.rename(columns={cols_lower["kwh"]: "kwh"})
    if "tariff" in cols_lower and cols_lower["tariff"] != "tariff":
        clean = clean.rename(columns={cols_lower["tariff"]: "tariff"})

    if "date" not in clean.columns or "kwh" not in clean.columns:
        return pd.DataFrame(columns=["date", "kwh", "tariff"])

    clean["date"] = pd.to_datetime(clean["date"], errors="coerce")
    clean["kwh"] = pd.to_numeric(clean["kwh"], errors="coerce")
    clean = clean.dropna(subset=["date", "kwh"])
    clean = clean[clean["kwh"] >= 0]

    if "tariff" in clean.columns:
        clean["tariff"] = pd.to_numeric(clean["tariff"], errors="coerce")
        valid_tariffs = clean["tariff"].dropna()
        fallback_tariff = float(valid_tariffs[valid_tariffs > 0].mean()) if (valid_tariffs > 0).any() else 6.50
        clean["tariff"] = clean["tariff"].where(clean["tariff"] > 0, fallback_tariff).fillna(fallback_tariff)
    else:
        clean["tariff"] = 6.50

    return clean.sort_values("date").reset_index(drop=True)


def _compute_effective_tariff(df: pd.DataFrame) -> float:
    """Compute kWh-weighted average tariff (fallback to simple mean or 6.50)."""
    if df is None or df.empty or "tariff" not in df.columns:
        return 6.50
    valid = df[(df["tariff"] > 0) & (df["kwh"] >= 0)]
    if valid.empty:
        return 6.50
    total_kwh = float(valid["kwh"].sum())
    if total_kwh > 0:
        return round(float((valid["kwh"] * valid["tariff"]).sum() / total_kwh), 2)
    return round(float(valid["tariff"].mean()), 2)


def _compute_cost(kwh: float, tariff: float) -> float:
    """Calculate electricity cost safely using bill_calculator."""
    safe_kwh = max(0.0, float(kwh))
    safe_tariff = max(0.01, float(tariff))
    return float(calculate_simple_bill(safe_kwh, safe_tariff)["total_bill"])


def _build_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Engineer cyclical and lagged time-series features without data leakage.
    Features used:
      - month_sin / month_cos: cyclical month encoding (eliminates Dec->Jan cliff)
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
    df["month_sin"] = np.sin(2.0 * np.pi * df["month_num"] / 12.0)
    df["month_cos"] = np.cos(2.0 * np.pi * df["month_num"] / 12.0)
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
          - forecast_next_month: dict with predictions per model and period
          - forecast_7days: DataFrame with 7-day daily forecast & cost
          - history_monthly_df: aggregated monthly history for simple charts
          - test_comparison_df: DataFrame with actual vs predicted test values
          - effective_tariff: weighted tariff (₹/kWh)
          - accuracy_pct: hold-out forecast accuracy (%) when reliably available, else None
          - status: 'ok' | 'insufficient_data'
    """
    clean_df = _sanitize_consumption_df(df)
    if clean_df.empty:
        return _insufficient_result(0)

    n = len(clean_df)
    if n < MIN_RECORDS_FOR_PREDICTION:
        return _insufficient_result(n)

    unique_dates = clean_df["date"].dt.normalize().nunique()
    if unique_dates < 3:
        return _insufficient_result(
            n,
            reason=f"records span only {unique_dates} distinct date(s); at least 3 distinct dates are required",
        )

    effective_tariff = _compute_effective_tariff(clean_df)

    # Aggregate monthly history for clean visual comparison
    monthly_hist = (
        clean_df.assign(month_period=clean_df["date"].dt.to_period("M"))
        .groupby("month_period", as_index=False)
        .agg(total_kwh=("kwh", "sum"))
        .sort_values("month_period")
    )
    monthly_hist["month_label"] = monthly_hist["month_period"].dt.strftime("%b %Y")
    monthly_hist["total_kwh"] = monthly_hist["total_kwh"].round(1)

    feat_df = _build_features(clean_df)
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

    # ── Model 1: Regularized Linear Regression (prevents small-sample blow-up) ─
    alpha = 2.0 if len(X_train) < 15 else 0.5
    lr = Ridge(alpha=alpha)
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

    comp_rows = [
        {"Model": "Linear Regression", **lr_metrics},
        {"Model": "Random Forest Regressor", **rf_metrics},
        {"Model": "Naive Baseline (Previous Obs)", **baseline_metrics},
    ]
    comp_df = pd.DataFrame(comp_rows)

    # Fit on all available data for future forecasting
    X_all_s = scaler.fit_transform(X)
    lr.fit(X_all_s, y)
    rf.fit(X_all_s, y)

    valid_df["pred_lr"] = np.maximum(0.0, lr.predict(X_all_s)).round(2)
    valid_df["pred_rf"] = np.maximum(0.0, rf.predict(X_all_s)).round(2)

    # ── Cadence & Horizon Scaling ─────────────────────────────────────────────
    last_row = valid_df.iloc[-1]
    last_date = clean_df["date"].max()
    if last_date.month == 12:
        next_month_date = last_date.replace(year=last_date.year + 1, month=1, day=1)
    else:
        next_month_date = last_date.replace(month=last_date.month + 1, day=1)

    days_in_next_month = int(next_month_date.days_in_month)
    unique_sorted = np.sort(clean_df["date"].dt.normalize().unique())
    span_days = max(1, int((pd.Timestamp(unique_sorted[-1]) - pd.Timestamp(unique_sorted[0])).days) + 1)
    median_gap_days = (
        float(pd.Series(unique_sorted).diff().dt.days.dropna().median())
        if len(unique_sorted) > 1
        else 30.0
    )
    n_months = max(1, int(clean_df["date"].dt.to_period("M").nunique()))

    if median_gap_days >= 20.0:
        # Monthly-resolution series (1 record ≈ 1 month)
        monthly_scale = 1.0
        daily_divisor = float(days_in_next_month)
    elif median_gap_days <= 2.0 and span_days >= 5:
        # Daily-resolution series
        days_per_obs = max(1.0, span_days / n)
        monthly_scale = days_in_next_month / days_per_obs
        daily_divisor = days_per_obs
    else:
        # Irregular / multi-entry series
        days_per_obs = max(1.0, span_days / n)
        records_per_month = n / n_months
        monthly_scale = max(1.0, min(days_in_next_month / days_per_obs, records_per_month))
        daily_divisor = days_per_obs

    # ── Next Month Raw Model Forecast ─────────────────────────────────────────
    next_feat = np.array([[
        np.sin(2.0 * np.pi * next_month_date.month / 12.0),
        np.cos(2.0 * np.pi * next_month_date.month / 12.0),
        last_row["row_index"] + 1,
        last_row["kwh"],
        valid_df["kwh"].tail(3).mean(),
    ]])
    next_feat_s = scaler.transform(next_feat)
    raw_next_lr = max(0.0, float(lr.predict(next_feat_s)[0]))
    raw_next_rf = max(0.0, float(rf.predict(next_feat_s)[0]))

    next_month_lr = round(raw_next_lr * monthly_scale, 2)
    next_month_rf = round(raw_next_rf * monthly_scale, 2)

    # Choose best model based on lowest RMSE while guarding against collapsed 0.0 when history > 0
    hist_positive = float(valid_df["kwh"].mean()) > 0.0
    if hist_positive and next_month_lr <= 0.0 and next_month_rf > 0.0:
        best_model_name = "Random Forest Regressor"
    elif hist_positive and next_month_rf <= 0.0 and next_month_lr > 0.0:
        best_model_name = "Linear Regression"
    elif rf_metrics["rmse"] <= lr_metrics["rmse"]:
        best_model_name = "Random Forest Regressor"
    else:
        best_model_name = "Linear Regression"

    best_next_month_kwh = next_month_rf if best_model_name == "Random Forest Regressor" else next_month_lr

    # ── Next 7 Days Daily Recursive Forecast ──────────────────────────────────
    seven_day_records = []
    curr_date = last_date
    curr_row_idx = last_row["row_index"]
    recent_kwh_window = list(valid_df["kwh"].tail(3).values)
    curr_lag = float(last_row["kwh"])

    for step in range(1, 8):
        curr_date = curr_date + pd.Timedelta(days=1)
        step_feat = np.array([[
            np.sin(2.0 * np.pi * curr_date.month / 12.0),
            np.cos(2.0 * np.pi * curr_date.month / 12.0),
            curr_row_idx + step,
            curr_lag,
            np.mean(recent_kwh_window[-3:]),
        ]])
        step_feat_s = scaler.transform(step_feat)
        raw_step_lr = max(0.0, float(lr.predict(step_feat_s)[0]))
        raw_step_rf = max(0.0, float(rf.predict(step_feat_s)[0]))
        raw_selected = raw_step_rf if best_model_name == "Random Forest Regressor" else raw_step_lr

        daily_lr = round(raw_step_lr / daily_divisor, 2)
        daily_rf = round(raw_step_rf / daily_divisor, 2)
        daily_selected = round(raw_selected / daily_divisor, 2)

        seven_day_records.append({
            "step": step,
            "date": curr_date.strftime("%Y-%m-%d"),
            "predicted_lr": daily_lr,
            "predicted_rf": daily_rf,
            "predicted_kwh": daily_selected,
            "estimated_cost": _compute_cost(daily_selected, effective_tariff),
        })
        # Recursive update at the model's native scale
        curr_lag = raw_selected
        recent_kwh_window.append(raw_selected)

    seven_day_df = pd.DataFrame(seven_day_records)

    test_comp_df = pd.DataFrame({
        "date": test_dates,
        "actual": y_test,
        "predicted_lr": y_pred_lr.round(2),
        "predicted_rf": y_pred_rf.round(2),
        "baseline": y_pred_baseline.round(2),
    })

    # Compute hold-out accuracy only when a real temporal hold-out split exists
    accuracy_pct = None
    if has_eval_split and len(y_test) > 0 and float(np.mean(y_test)) > 0:
        best_test_preds = y_pred_rf if best_model_name == "Random Forest Regressor" else y_pred_lr
        nonzero_mask = y_test > 0
        if nonzero_mask.any():
            mape = float(np.mean(np.abs((y_test[nonzero_mask] - best_test_preds[nonzero_mask]) / y_test[nonzero_mask])) * 100.0)
            accuracy_pct = round(max(0.0, min(99.9, 100.0 - mape)), 1)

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
            "best": best_next_month_kwh,
            "estimated_cost": _compute_cost(best_next_month_kwh, effective_tariff),
            "period": next_month_date.strftime("%B %Y"),
        },
        "forecast_7days": seven_day_df,
        "history_df": valid_df[["date", "kwh", "pred_lr", "pred_rf"]],
        "history_monthly_df": monthly_hist,
        "test_comparison_df": test_comp_df,
        "effective_tariff": effective_tariff,
        "accuracy_pct": accuracy_pct,
        "n_records": n,
        "n_train": len(X_train),
        "n_test": len(X_test),
        "has_eval_split": has_eval_split,
        "message": (
            f"Forecast generated from {n} historical consumption records."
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
        "estimated_cost": _compute_cost(pred_kwh, comp["effective_tariff"]),
        "effective_tariff": comp["effective_tariff"],
        "mae": metrics["mae"],
        "mse": metrics["mse"],
        "rmse": metrics["rmse"],
        "r2": metrics["r2"],
        "model_used": model_name,
        "status": "ok",
        "message": f"Estimated next-month consumption: {pred_kwh} kWh.",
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
    clean_df = _sanitize_consumption_df(df)
    n = len(clean_df)

    if n < 3:
        return _insufficient_result(n)

    effective_tariff = _compute_effective_tariff(clean_df)
    recent = clean_df["kwh"].tail(min(n, 6)).values
    weights = np.arange(1, len(recent) + 1, dtype=float)
    weights /= weights.sum()
    predicted = float(np.dot(weights, recent))
    predicted = max(0.0, round(predicted, 2))

    last_date = clean_df["date"].max()
    if last_date.month == 12:
        next_date = last_date.replace(year=last_date.year + 1, month=1, day=1)
    else:
        next_date = last_date.replace(month=last_date.month + 1, day=1)

    days_in_month = int(next_date.days_in_month)
    daily_est = round(predicted / max(days_in_month, 1), 2)

    seven_days = []
    for step in range(1, 8):
        d = last_date + pd.Timedelta(days=step)
        seven_days.append({
            "step": step,
            "date": d.strftime("%Y-%m-%d"),
            "predicted_lr": daily_est,
            "predicted_rf": daily_est,
            "predicted_kwh": daily_est,
            "estimated_cost": _compute_cost(daily_est, effective_tariff),
        })

    return {
        "predicted_kwh": predicted,
        "estimated_cost": _compute_cost(predicted, effective_tariff),
        "effective_tariff": effective_tariff,
        "mae": None,
        "mse": None,
        "rmse": None,
        "r2": None,
        "model_used": "Weighted Moving Average (Fallback)",
        "status": "fallback",
        "message": (
            f"Estimated next-month consumption: {predicted} kWh based on {len(recent)} recent records. "
            f"Add at least {MIN_RECORDS_FOR_PREDICTION} records for a full consumption forecast."
        ),
        "history_df": clean_df[["date", "kwh"]],
        "forecast_7days": pd.DataFrame(seven_days),
        "n_records": n,
        "next_period": next_date.strftime("%B %Y"),
    }


def get_prediction(df: pd.DataFrame) -> dict:
    """Main prediction entry point."""
    clean_df = _sanitize_consumption_df(df)
    if clean_df.empty:
        return _insufficient_result(0)

    n = len(clean_df)
    if n < 3:
        return _insufficient_result(n)
    elif n < MIN_RECORDS_FOR_PREDICTION:
        return simple_average_prediction(clean_df)
    else:
        return train_and_predict(clean_df)


def _insufficient_result(n: int, reason: str = "") -> dict:
    """Return a standard 'insufficient data' response with neutral consumer explanation."""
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
            f"More consumption data is required to generate a reliable forecast{extra}. "
            f"Currently available: {n} valid record(s); at least {MIN_RECORDS_FOR_PREDICTION} records "
            "spanning 3 or more distinct dates are needed."
        ),
        "history_df": pd.DataFrame(),
        "forecast_7days": pd.DataFrame(),
        "comparison_table": pd.DataFrame(),
        "n_records": n,
        "next_period": "N/A",
    }
