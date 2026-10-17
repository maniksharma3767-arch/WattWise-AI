"""
anomaly_detector.py — WattWise Anomaly Detection Module
Identifies unusually high electricity consumption using statistical methods.
"""

import pandas as pd
import numpy as np

# Minimum records required to compute meaningful statistics
MIN_RECORDS_FOR_ANOMALY = 5

# Z-score threshold: values more than this many std devs above mean are anomalous
Z_SCORE_THRESHOLD = 2.0

# IQR multiplier (used when std dev method isn't available)
IQR_MULTIPLIER = 1.5


def detect_anomalies(df: pd.DataFrame) -> dict:
    """
    Detect unusually high electricity consumption records.

    Method:
      - If ≥ MIN_RECORDS_FOR_ANOMALY: use rolling Z-score (window=5)
      - If 3–4 records: use global Z-score
      - If < 3 records: return insufficient data

    Args:
        df: DataFrame with columns: date, kwh (and optionally id)

    Returns:
        dict with:
          - anomalies (DataFrame): flagged records
          - method (str): detection method used
          - status (str): 'ok' | 'insufficient_data'
          - message (str): human-readable explanation
          - threshold (float): upper bound used
          - stats (dict): mean, std, median
    """
    if df is None or df.empty:
        return _insufficient()

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    n = len(df)

    if n < 3:
        return _insufficient(n)

    if n >= MIN_RECORDS_FOR_ANOMALY:
        return _rolling_zscore(df)
    else:
        return _global_zscore(df)


def _rolling_zscore(df: pd.DataFrame) -> dict:
    """
    Detect anomalies using a rolling window Z-score.
    Each point is compared against its recent neighborhood.
    """
    window = min(5, len(df) - 1)  # Adaptive window size

    df["roll_mean"] = df["kwh"].rolling(window=window, min_periods=2).mean().shift(1)
    df["roll_std"] = df["kwh"].rolling(window=window, min_periods=2).std().shift(1)

    # Fill initial rows where rolling stats aren't available with global stats
    global_mean = df["kwh"].mean()
    global_std = df["kwh"].std()
    df["roll_mean"] = df["roll_mean"].fillna(global_mean)
    df["roll_std"] = df["roll_std"].fillna(global_std if global_std > 0 else 1.0)

    df["z_score"] = (df["kwh"] - df["roll_mean"]) / df["roll_std"].replace(0, 1.0)
    df["is_anomaly"] = df["z_score"] > Z_SCORE_THRESHOLD
    df["threshold"] = df["roll_mean"] + Z_SCORE_THRESHOLD * df["roll_std"]

    # Compute deviation percentage for display
    df["deviation_pct"] = ((df["kwh"] - df["roll_mean"]) / df["roll_mean"].replace(0, 1)) * 100
    df["deviation_pct"] = df["deviation_pct"].round(1)

    anomalies = df[df["is_anomaly"]].copy()

    # Build alert reasons; always ensure 'reason' column exists
    if not anomalies.empty:
        anomalies["reason"] = anomalies.apply(
            lambda r: (
                f"Consumption ({r['kwh']:.1f} kWh) is {r['deviation_pct']:.1f}% "
                f"above the recent rolling average ({r['roll_mean']:.1f} kWh). "
                f"Z-score: {r['z_score']:.2f}"
            ),
            axis=1
        )
    else:
        anomalies["reason"] = pd.Series(dtype=str)

    stats = {
        "global_mean": round(df["kwh"].mean(), 2),
        "global_std": round(df["kwh"].std(), 2),
        "median": round(df["kwh"].median(), 2),
        "max": round(df["kwh"].max(), 2),
        "min": round(df["kwh"].min(), 2),
    }

    return {
        "anomalies": anomalies[["date", "kwh", "z_score", "deviation_pct",
                                  "threshold", "reason"]].reset_index(drop=True),
        "full_df": df,
        "method": f"Rolling Z-Score (window={window}, threshold={Z_SCORE_THRESHOLD}σ)",
        "status": "ok",
        "message": (
            f"Analyzed {len(df)} records using rolling Z-score method. "
            f"Found {len(anomalies)} unusually high consumption period(s). "
            "These are statistical indicators, not confirmed electrical faults."
        ),
        "stats": stats,
    }


def _global_zscore(df: pd.DataFrame) -> dict:
    """
    Detect anomalies using global mean and standard deviation.
    Used when there are too few records for rolling window.
    """
    mean = df["kwh"].mean()
    std = df["kwh"].std()

    if std == 0 or pd.isna(std):
        # All values are identical — no anomalies possible
        return {
            "anomalies": pd.DataFrame(),
            "full_df": df,
            "method": "Global Z-Score",
            "status": "ok",
            "message": "All consumption values are identical. No anomalies detected.",
            "stats": {"global_mean": mean, "global_std": 0,
                       "median": mean, "max": mean, "min": mean},
        }

    df["z_score"] = (df["kwh"] - mean) / std
    df["is_anomaly"] = df["z_score"] > Z_SCORE_THRESHOLD
    df["threshold"] = mean + Z_SCORE_THRESHOLD * std
    df["deviation_pct"] = ((df["kwh"] - mean) / mean * 100).round(1)

    anomalies = df[df["is_anomaly"]].copy()
    if not anomalies.empty:
        anomalies["reason"] = anomalies.apply(
            lambda r: (
                f"Consumption ({r['kwh']:.1f} kWh) is {r['deviation_pct']:.1f}% "
                f"above the average ({mean:.1f} kWh). Z-score: {r['z_score']:.2f}"
            ),
            axis=1
        )
    else:
        anomalies["reason"] = pd.Series(dtype=str)

    stats = {
        "global_mean": round(mean, 2),
        "global_std": round(std, 2),
        "median": round(df["kwh"].median(), 2),
        "max": round(df["kwh"].max(), 2),
        "min": round(df["kwh"].min(), 2),
    }

    return {
        "anomalies": anomalies[["date", "kwh", "z_score", "deviation_pct",
                                  "threshold", "reason"]].reset_index(drop=True),
        "full_df": df,
        "method": f"Global Z-Score (threshold={Z_SCORE_THRESHOLD}σ)",
        "status": "ok",
        "message": (
            f"Analyzed {len(df)} records. Found {len(anomalies)} unusually "
            "high consumption period(s). These are statistical indicators only."
        ),
        "stats": stats,
    }


def _insufficient(n: int = 0) -> dict:
    """Return a standard 'not enough data' result."""
    return {
        "anomalies": pd.DataFrame(),
        "full_df": pd.DataFrame(),
        "method": "None",
        "status": "insufficient_data",
        "message": (
            f"Not enough data for anomaly detection (have {n} record(s), "
            f"need at least 3). Please add more consumption records."
        ),
        "stats": {},
    }
