"""
anomaly_detector.py — WattWise Anomaly Detection & Usage Monitoring Module
Combines Statistical (Rolling Z-Score) and Machine Learning (Isolation Forest)
to detect both unusually high and unusually low electricity consumption patterns.
"""

from __future__ import annotations

import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest

# Minimum records required to compute meaningful statistics
MIN_RECORDS_FOR_ANOMALY = 5
# Minimum records to train Isolation Forest
MIN_RECORDS_FOR_IFOREST = 8

# Z-score thresholds
Z_SCORE_HIGH_THRESHOLD = 1.8
Z_SCORE_LOW_THRESHOLD = -1.8


def detect_anomalies(
    df: pd.DataFrame,
    method: str = "combined",
    z_threshold_high: float = Z_SCORE_HIGH_THRESHOLD,
    z_threshold_low: float = Z_SCORE_LOW_THRESHOLD,
) -> dict:
    """
    Detect unusual electricity consumption records using Statistical and/or Isolation Forest methods.

    Args:
        df: DataFrame with at least: date, kwh
        method: 'combined' | 'statistical' | 'isolation_forest'
        z_threshold_high: Z-score threshold for upper spike anomalies (default +1.8σ)
        z_threshold_low: Z-score threshold for lower dip anomalies (default -1.8σ)

    Returns:
        dict with:
          - anomalies: DataFrame of all flagged records with alert type and reasons
          - high_anomalies: DataFrame of unusually high records
          - low_anomalies: DataFrame of unusually low records
          - full_df: complete DataFrame with z-scores, thresholds, and ML scores
          - method: description of method
          - status: 'ok' | 'insufficient_data' | 'missing_columns'
          - message: human-readable summary
          - stats: dictionary of global statistics
          - counts: summary counts (total, high, low, agreement, peak_spike_kwh)
    """
    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        return _insufficient(0)

    df = df.copy()

    # Normalize column names case-insensitively
    cols_lower = {str(c).lower().strip(): c for c in df.columns}
    if "date" in cols_lower and cols_lower["date"] != "date":
        df = df.rename(columns={cols_lower["date"]: "date"})
    if "kwh" in cols_lower and cols_lower["kwh"] != "kwh":
        df = df.rename(columns={cols_lower["kwh"]: "kwh"})

    if "date" not in df.columns or "kwh" not in df.columns:
        return {
            "anomalies": pd.DataFrame(),
            "high_anomalies": pd.DataFrame(),
            "low_anomalies": pd.DataFrame(),
            "full_df": pd.DataFrame(),
            "method": "None",
            "status": "missing_columns",
            "message": "Uploaded data is missing required 'date' or 'kwh' columns.",
            "stats": {},
            "counts": {
                "total_anomalies": 0,
                "high_alerts": 0,
                "low_alerts": 0,
                "method_agreement": 0,
                "total_records": 0,
                "peak_spike_kwh": 0.0,
            },
        }

    # Defensive parsing of date and kwh
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["kwh"] = pd.to_numeric(df["kwh"], errors="coerce")
    df = df.dropna(subset=["date", "kwh"])
    df = df.sort_values("date").reset_index(drop=True)
    n = len(df)

    if n < 3:
        return _insufficient(n)

    # Resolve dynamic threshold boundaries
    z_high = abs(float(z_threshold_high)) if z_threshold_high else Z_SCORE_HIGH_THRESHOLD
    z_low = -abs(float(z_threshold_low)) if z_threshold_low else Z_SCORE_LOW_THRESHOLD

    # ── 1. Statistical Analysis (Rolling & Global Z-Score) ─────────────────────
    global_mean = float(df["kwh"].mean())
    global_std = float(df["kwh"].std()) if n > 1 else 0.0
    global_median = float(df["kwh"].median())

    if n >= MIN_RECORDS_FOR_ANOMALY and global_std > 0:
        window = min(5, n - 1)
        df["roll_mean"] = df["kwh"].rolling(window=window, min_periods=2).mean().shift(1)
        df["roll_std"] = df["kwh"].rolling(window=window, min_periods=2).std().shift(1)
        df["roll_mean"] = df["roll_mean"].fillna(global_mean)
        df["roll_std"] = df["roll_std"].fillna(global_std if global_std > 0 else 1.0)
    else:
        df["roll_mean"] = global_mean
        df["roll_std"] = global_std if global_std > 0 else 1.0

    min_meaningful_std = max(global_std, global_mean * 0.05, 1.0)
    safe_std = df["roll_std"].where(df["roll_std"] > 0, min_meaningful_std).fillna(min_meaningful_std)
    df["z_score"] = (df["kwh"] - df["roll_mean"]) / safe_std
    df["threshold_high"] = df["roll_mean"] + z_high * safe_std
    df["threshold_low"] = np.maximum(0.0, df["roll_mean"] + z_low * safe_std)
    df["deviation_pct"] = np.where(
        df["roll_mean"] > 0,
        ((df["kwh"] - df["roll_mean"]) / df["roll_mean"] * 100).round(1),
        0.0
    )

    df["stat_high"] = df["z_score"] > z_high
    df["stat_low"] = df["z_score"] < z_low
    df["stat_anomaly"] = df["stat_high"] | df["stat_low"]

    # ── 2. Machine Learning: Isolation Forest ─────────────────────────────────
    if n >= MIN_RECORDS_FOR_IFOREST and global_std > 0:
        # Features: kwh, difference from lag, ratio to rolling mean
        lag_kwh = df["kwh"].shift(1).fillna(global_mean)
        diff_kwh = (df["kwh"] - lag_kwh).values
        ratio_kwh = (df["kwh"] / df["roll_mean"].replace(0, 1.0)).values
        X_iso = np.column_stack([df["kwh"].values, diff_kwh, ratio_kwh])

        contamination = min(0.20, max(0.05, 2.0 / n))
        iso = IsolationForest(contamination=contamination, random_state=42, n_estimators=100)
        iso.fit(X_iso)

        # -1 = anomaly, 1 = normal
        iso_preds = iso.predict(X_iso)
        iso_scores = iso.decision_function(X_iso)  # Lower is more abnormal

        df["iforest_anomaly"] = iso_preds == -1
        df["anomaly_score"] = iso_scores.round(3)
    else:
        df["iforest_anomaly"] = False
        df["anomaly_score"] = 0.0

    # ── 3. Combine Detections & Flagging ──────────────────────────────────────
    if method == "statistical":
        df["is_anomaly"] = df["stat_anomaly"]
    elif method == "isolation_forest" and n >= MIN_RECORDS_FOR_IFOREST:
        df["is_anomaly"] = df["iforest_anomaly"]
    else:  # Combined
        df["is_anomaly"] = df["stat_anomaly"] | df["iforest_anomaly"]

    # Classify direction: High vs Low
    def classify_alert_type(r) -> str:
        if not r["is_anomaly"]:
            return "Normal"
        if r["kwh"] >= r["roll_mean"]:
            return "High Usage"
        else:
            return "Low Usage"

    df["alert_type"] = df.apply(classify_alert_type, axis=1)

    # Explainability: Why was this record flagged?
    def explain_flag(r) -> str:
        if not r["is_anomaly"]:
            return "Normal consumption within standard expected range."
        reasons = []
        if r["stat_high"]:
            reasons.append(
                f"Statistically high: {r['kwh']:.1f} kWh is +{r['deviation_pct']:.1f}% above "
                f"recent average ({r['roll_mean']:.1f} kWh) with Z-score of {r['z_score']:.2f} (>+{z_high:.1f}σ)."
            )
        elif r["stat_low"]:
            reasons.append(
                f"Statistically low: {r['kwh']:.1f} kWh is {r['deviation_pct']:.1f}% below "
                f"recent average ({r['roll_mean']:.1f} kWh) with Z-score of {r['z_score']:.2f} (<{z_low:.1f}σ)."
            )
        if r.get("iforest_anomaly", False):
            reasons.append(
                f"Isolation Forest flagged multidimensional anomaly (Decision score: {r.get('anomaly_score', 0):.3f})."
            )
        return " | ".join(reasons)

    df["reason"] = df.apply(explain_flag, axis=1)

    anomalies = df[df["is_anomaly"]].copy().reset_index(drop=True)
    high_anomalies = df[df["alert_type"] == "High Usage"].copy().reset_index(drop=True)
    low_anomalies = df[df["alert_type"] == "Low Usage"].copy().reset_index(drop=True)

    agreement_count = int((df["stat_anomaly"] & df["iforest_anomaly"]).sum())
    peak_spike = float(high_anomalies["kwh"].max()) if not high_anomalies.empty else 0.0

    stats = {
        "global_mean": round(global_mean, 2),
        "global_std": round(global_std, 2),
        "median": round(global_median, 2),
        "max": round(float(df["kwh"].max()), 2),
        "min": round(float(df["kwh"].min()), 2),
    }

    counts = {
        "total_anomalies": len(anomalies),
        "high_alerts": len(high_anomalies),
        "low_alerts": len(low_anomalies),
        "method_agreement": agreement_count,
        "total_records": n,
        "peak_spike_kwh": round(peak_spike, 1),
    }

    return {
        "anomalies": anomalies[[
            "date", "kwh", "alert_type", "z_score", "deviation_pct",
            "anomaly_score", "reason"
        ]],
        "high_anomalies": high_anomalies,
        "low_anomalies": low_anomalies,
        "full_df": df,
        "method": f"Dual Detection: Statistical (Z-Score ±{z_high:.1f}σ) + ML (Isolation Forest)",
        "status": "ok",
        "message": (
            f"Analyzed {n} records. Identified {len(anomalies)} unusual consumption period(s) "
            f"({len(high_anomalies)} high, {len(low_anomalies)} low). "
            "These are unusual consumption indicators requiring investigation, not confirmed faults."
        ),
        "stats": stats,
        "counts": counts,
    }


def _insufficient(n: int = 0) -> dict:
    """Return standard insufficient data dict."""
    return {
        "anomalies": pd.DataFrame(),
        "high_anomalies": pd.DataFrame(),
        "low_anomalies": pd.DataFrame(),
        "full_df": pd.DataFrame(),
        "method": "None",
        "status": "insufficient_data",
        "message": (
            f"Insufficient data for anomaly detection ({n} record(s) available, need at least 3). "
            "Please record additional consumption data to establish an operational baseline."
        ),
        "stats": {},
        "counts": {
            "total_anomalies": 0,
            "high_alerts": 0,
            "low_alerts": 0,
            "method_agreement": 0,
            "total_records": n,
            "peak_spike_kwh": 0.0,
        },
    }
