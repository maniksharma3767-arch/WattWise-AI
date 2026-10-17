"""
prediction_model.py — WattWise ML Prediction Module
Uses scikit-learn to forecast next-month electricity consumption.
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

# Minimum records needed to train a meaningful model
MIN_RECORDS_FOR_PREDICTION = 6
# Minimum records for train/test split evaluation
MIN_RECORDS_FOR_EVAL = 12


def _build_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Engineer features from a consumption DataFrame for time-series forecasting.
    Features used:
      - month_num: 1–12 (captures seasonality)
      - year: helps detect long-term trends
      - row_index: sequential index as a trend proxy
      - lag_1: previous record's kWh
      - rolling_mean_3: 3-record rolling average
    """
    df = df.copy().sort_values("date").reset_index(drop=True)
    df["date"] = pd.to_datetime(df["date"])
    df["month_num"] = df["date"].dt.month
    df["year"] = df["date"].dt.year
    df["row_index"] = df.index

    # Lag features (shifted — no data leakage)
    df["lag_1"] = df["kwh"].shift(1)
    df["rolling_mean_3"] = df["kwh"].shift(1).rolling(window=3).mean()

    return df


def train_and_predict(df: pd.DataFrame) -> dict:
    """
    Train a Ridge Regression model on historical consumption and
    predict the next period's consumption.

    Args:
        df: DataFrame with at least columns: date, kwh

    Returns:
        dict with keys:
          - predicted_kwh (float | None)
          - mae (float | None)
          - model_used (str)
          - status (str): 'ok' | 'insufficient_data' | 'fallback'
          - message (str): human-readable explanation
          - history_df (DataFrame): sorted df with predictions column
          - n_records (int)
    """
    if df is None or df.empty:
        return _insufficient_result(0)

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    n = len(df)

    if n < MIN_RECORDS_FOR_PREDICTION:
        return _insufficient_result(n)

    # Build features
    feat_df = _build_features(df)

    # Drop rows where lag features are NaN (first few rows)
    feat_df = feat_df.dropna(subset=["lag_1", "rolling_mean_3"])

    if len(feat_df) < 3:
        return _insufficient_result(n, reason="after feature engineering")

    feature_cols = ["month_num", "year", "row_index", "lag_1", "rolling_mean_3"]
    X = feat_df[feature_cols].values
    y = feat_df["kwh"].values

    # Choose evaluation strategy
    mae = None
    if n >= MIN_RECORDS_FOR_EVAL:
        # Time-aware split: last 20% as test
        split_idx = int(len(X) * 0.8)
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]

        scaler = StandardScaler()
        X_train_s = scaler.fit_transform(X_train)
        X_test_s = scaler.transform(X_test)

        model = Ridge(alpha=1.0)
        model.fit(X_train_s, y_train)
        y_pred_test = model.predict(X_test_s)
        mae = round(float(mean_absolute_error(y_test, y_pred_test)), 2)

        # Retrain on full data
        X_all_s = scaler.fit_transform(X)
        model.fit(X_all_s, y)
    else:
        # Train on all available data (no eval split)
        scaler = StandardScaler()
        X_s = scaler.fit_transform(X)
        model = Ridge(alpha=1.0)
        model.fit(X_s, y)

    # ── Predict next period ────────────────────────────────────────────────
    last_row = feat_df.iloc[-1]
    last_date = df["date"].max()

    # Next month date
    if last_date.month == 12:
        next_date = last_date.replace(year=last_date.year + 1, month=1, day=1)
    else:
        next_date = last_date.replace(month=last_date.month + 1, day=1)

    next_features = np.array([[
        next_date.month,          # month_num
        next_date.year,           # year
        last_row["row_index"] + 1,  # row_index
        last_row["kwh"],           # lag_1
        feat_df["kwh"].tail(3).mean(),  # rolling_mean_3
    ]])

    next_features_s = scaler.transform(next_features)
    predicted_kwh = float(model.predict(next_features_s)[0])
    predicted_kwh = max(0.0, round(predicted_kwh, 2))  # Never negative

    # Add in-sample predictions to history for chart
    all_X_s = scaler.transform(X)
    in_sample_preds = model.predict(all_X_s)
    feat_df["predicted_kwh"] = np.maximum(0, in_sample_preds).round(2)

    return {
        "predicted_kwh": predicted_kwh,
        "mae": mae,
        "model_used": "Ridge Regression",
        "status": "ok",
        "message": (
            f"Predicted next-month consumption: **{predicted_kwh} kWh**. "
            + (f"Model MAE on held-out data: {mae} kWh. " if mae else "")
            + "Prediction is an estimate based on historical patterns."
        ),
        "history_df": feat_df[["date", "kwh", "predicted_kwh"]],
        "n_records": n,
        "next_period": next_date.strftime("%B %Y"),
    }


def simple_average_prediction(df: pd.DataFrame) -> dict:
    """
    Fallback: predict using a weighted moving average of recent months.
    Used when there are 3–5 records — too few for regression.
    """
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    n = len(df)

    if n < 3:
        return _insufficient_result(n)

    # Weighted average: more recent = higher weight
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

    return {
        "predicted_kwh": predicted,
        "mae": None,
        "model_used": "Weighted Moving Average",
        "status": "fallback",
        "message": (
            f"Predicted next-month consumption: **{predicted} kWh** "
            f"(weighted average of last {len(recent)} records). "
            "Add more data (≥6 records) for ML-based prediction."
        ),
        "history_df": df[["date", "kwh"]],
        "n_records": n,
        "next_period": next_date.strftime("%B %Y"),
    }


def get_prediction(df: pd.DataFrame) -> dict:
    """
    Main prediction entry point. Selects the appropriate method
    based on available data.
    """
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
    """Return a standard 'not enough data' result."""
    extra = f" ({reason})" if reason else ""
    needed = MIN_RECORDS_FOR_PREDICTION
    return {
        "predicted_kwh": None,
        "mae": None,
        "model_used": "None",
        "status": "insufficient_data",
        "message": (
            f"Not enough data to make a prediction{extra}. "
            f"You have {n} record(s). Please add at least {needed} "
            "consumption records to enable ML prediction."
        ),
        "history_df": pd.DataFrame(),
        "n_records": n,
        "next_period": "N/A",
    }
