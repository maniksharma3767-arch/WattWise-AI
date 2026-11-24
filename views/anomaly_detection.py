"""
views/anomaly_detection.py — WattWise Anomaly Detection & Usage Monitoring Page
Dual-engine anomaly detection using Statistical (Rolling Z-Score) and Machine Learning (Isolation Forest).
Identifies high-consumption spikes and unusually low readings with explainable diagnostic indicators.
"""

from __future__ import annotations

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from anomaly_detector import detect_anomalies, Z_SCORE_HIGH_THRESHOLD, Z_SCORE_LOW_THRESHOLD
from ui.components import page_header
from ui.theme import apply_plotly_layout, chart_palette


def render_anomaly_detection():
    page_header(
        "🚨",
        "Unusual Usage & Anomaly Detection",
        "Statistical (Rolling Z-Score) and Machine Learning (Isolation Forest) anomaly identification.",
        badge="Dual-Engine Detection",
    )
    colors = chart_palette()
    warning_color = colors.get("warning", "#F59E0B")
    danger_color = colors.get("danger", "#EF4444")
    info_color = colors.get("info", "#3B82F6")
    primary_color = colors.get("primary", "#4F46E5")

    st.info(
        "**Engineering Note & Disclaimer:** Detected anomalies represent **statistical and behavioral divergence indicators** "
        "calculated against your historical baseline. They are **not** accusations of electricity theft or verified electrical equipment faults. "
        "They are designed to prompt targeted investigation."
    )

    df = db.get_all_consumption()

    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        st.warning("No consumption data available. Please add records or load sample data from **Reports & Data**.")
        return

    # Normalize column names defensively
    cols_lower = {str(c).lower().strip(): c for c in df.columns}
    if "date" in cols_lower and cols_lower["date"] != "date":
        df = df.rename(columns={cols_lower["date"]: "date"})
    if "kwh" in cols_lower and cols_lower["kwh"] != "kwh":
        df = df.rename(columns={cols_lower["kwh"]: "kwh"})

    if "date" not in df.columns or "kwh" not in df.columns:
        st.warning("Consumption data must contain 'date' and 'kwh' columns.")
        return

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["kwh"] = pd.to_numeric(df["kwh"], errors="coerce")
    df = df.dropna(subset=["date", "kwh"])
    df = df.sort_values("date").reset_index(drop=True)
    n = len(df)

    if n < 3:
        st.info(f"Anomaly detection requires at least 3 valid records (current dataset has {n}). Please add more records or load sample data from **Reports & Data**.")
        return

    # ── Detection Method & Sensitivity Controls ──────────────────────────────
    col_sel, col_mode = st.columns([3, 2])
    with col_sel:
        engine_choice = st.radio(
            "Anomaly Detection Engine",
            ["Combined (Statistical + Isolation Forest)", "Statistical Only (Z-Score)", "Isolation Forest Only (ML)"],
            horizontal=True,
            key="anom_engine_choice",
        )
    engine_key = "combined" if "Combined" in engine_choice else "statistical" if "Statistical" in engine_choice else "isolation_forest"

    with col_mode:
        z_thresh = st.slider(
            "Sensitivity Threshold (σ)",
            min_value=1.0,
            max_value=3.0,
            value=float(Z_SCORE_HIGH_THRESHOLD),
            step=0.1,
            help="Lower σ values increase detection sensitivity to smaller spikes/dips; higher values isolate only extreme anomalies.",
            key="anom_sensitivity_slider",
        )

    # ── Run Detection ────────────────────────────────────────────────────────
    result = detect_anomalies(df, method=engine_key, z_threshold_high=z_thresh, z_threshold_low=-z_thresh)

    if result["status"] == "insufficient_data":
        st.info(result["message"])
        return
    elif result["status"] == "missing_columns":
        st.warning(result["message"])
        return

    counts = result["counts"]
    stats = result["stats"]
    anomalies = result["anomalies"]
    high_anomalies = result["high_anomalies"]
    low_anomalies = result["low_anomalies"]
    full_df = result["full_df"]

    # ── Top Summary KPIs ─────────────────────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Records Analyzed", n)
    c2.metric("Total Anomalies", counts["total_anomalies"], delta_color="inverse")
    peak_val = counts.get("peak_spike_kwh", 0.0)
    peak_str = f"Peak: {peak_val:.1f} kWh" if peak_val > 0 else "None"
    c3.metric(
        "High-Usage Alerts",
        counts["high_alerts"],
        delta=peak_str,
        delta_color="inverse" if counts["high_alerts"] > 0 else "off",
    )
    c4.metric(
        "Low-Usage Alerts",
        counts["low_alerts"],
        delta=f"{counts['low_alerts']} dips" if counts["low_alerts"] > 0 else "None",
        delta_color="normal" if counts["low_alerts"] > 0 else "off",
    )
    c5.metric("Model Agreement", f"{counts['method_agreement']} records", help="Observations flagged by BOTH Statistical and Isolation Forest")

    st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)

    # ── Main Consumption & Anomaly Timeline Chart ────────────────────────────
    st.subheader("Interactive Consumption Timeline with Anomaly Highlights")

    fig = go.Figure()

    # Normal Consumption line
    fig.add_trace(go.Scatter(
        x=full_df["date"], y=full_df["kwh"],
        mode="lines+markers",
        name="Consumption (kWh)",
        line=dict(color=primary_color, width=2.5),
        marker=dict(size=7, color=primary_color),
        hovertemplate="<b>%{x|%d %b %Y}</b><br>Consumption: %{y:.1f} kWh<extra></extra>",
    ))

    # Rolling baseline mean
    if "roll_mean" in full_df.columns:
        fig.add_trace(go.Scatter(
            x=full_df["date"], y=full_df["roll_mean"],
            mode="lines",
            name="Rolling Baseline Mean",
            line=dict(color=info_color, width=1.8, dash="dash"),
            hovertemplate="Baseline: %{y:.1f} kWh<extra></extra>",
        ))

    # Statistical Upper Threshold line
    if "threshold_high" in full_df.columns:
        fig.add_trace(go.Scatter(
            x=full_df["date"], y=full_df["threshold_high"],
            mode="lines",
            name=f"High Threshold (+{z_thresh:.1f}σ)",
            line=dict(color=danger_color, width=1.5, dash="dot"),
            hovertemplate="High Threshold: %{y:.1f} kWh<extra></extra>",
        ))

    # Statistical Lower Threshold line
    if "threshold_low" in full_df.columns and full_df["threshold_low"].max() > 0:
        fig.add_trace(go.Scatter(
            x=full_df["date"], y=full_df["threshold_low"],
            mode="lines",
            name=f"Low Threshold (-{z_thresh:.1f}σ)",
            line=dict(color=warning_color, width=1.5, dash="dot"),
            hovertemplate="Low Threshold: %{y:.1f} kWh<extra></extra>",
        ))

    # High Anomalies Scatter (Spikes)
    if not high_anomalies.empty:
        fig.add_trace(go.Scatter(
            x=high_anomalies["date"], y=high_anomalies["kwh"],
            mode="markers",
            name="High Usage Spike",
            marker=dict(color="#EF4444", size=13, symbol="triangle-up", line=dict(width=2, color="#991B1B")),
            hovertemplate="<b>HIGH SPIKE: %{y:.1f} kWh</b><br>%{x|%d %b %Y}<extra></extra>",
        ))

    # Low Anomalies Scatter (Dips)
    if not low_anomalies.empty:
        fig.add_trace(go.Scatter(
            x=low_anomalies["date"], y=low_anomalies["kwh"],
            mode="markers",
            name="Low Usage Dip",
            marker=dict(color="#F59E0B", size=13, symbol="triangle-down", line=dict(width=2, color="#B45309")),
            hovertemplate="<b>LOW DIP: %{y:.1f} kWh</b><br>%{x|%d %b %Y}<extra></extra>",
        ))

    apply_plotly_layout(
        fig,
        height=420,
        xaxis_title="Date",
        yaxis_title="Consumption (kWh)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        hovermode="x unified",
    )
    st.plotly_chart(fig, width="stretch")

    # ── Detailed Anomaly Alerts & Diagnostic Inspections ─────────────────────
    st.markdown("---")
    st.subheader(f"Detailed Anomaly Alerts & Explainability ({len(anomalies)} Flagged Observations)")

    if anomalies.empty:
        st.success("✓ No unusual consumption patterns detected. All records remain within standard operational bounds.")
    else:
        for idx, row in anomalies.iterrows():
            date_str = pd.to_datetime(row["date"]).strftime("%A, %d %B %Y")
            dev_val = float(row.get("deviation_pct", 0.0))
            z_val = float(row.get("z_score", 0.0))
            score_val = float(row.get("anomaly_score", 0.0))

            with st.container():
                st.markdown(
                    f"#### ⚠️ {row['alert_type']}: **{row['kwh']:.1f} kWh** on {date_str}"
                )
                col_m1, col_m2, col_m3 = st.columns(3)
                col_m1.metric("Deviation vs Baseline", f"{dev_val:+.1f}%")
                col_m2.metric("Statistical Z-Score", f"{z_val:+.2f}σ")
                col_m3.metric("Isolation Forest Score", f"{score_val:.3f}", help="Scores < 0 denote multidimensional ML outliers")

                st.markdown(f"**Diagnostic Root Cause:** {row['reason']}")
                st.markdown("---")

    # ── Full Audited Records Table ───────────────────────────────────────────
    with st.expander("📋 View Complete Dataset with Anomaly Flags & Scores", expanded=False):
        expected_cols = ["date", "kwh", "roll_mean", "z_score", "anomaly_score", "alert_type", "stat_anomaly", "iforest_anomaly"]
        avail_cols = [c for c in expected_cols if c in full_df.columns]
        audit_table = full_df[avail_cols].copy()
        if "date" in audit_table.columns:
            audit_table["date"] = pd.to_datetime(audit_table["date"]).dt.strftime("%Y-%m-%d")
        if "kwh" in audit_table.columns:
            audit_table["kwh"] = audit_table["kwh"].round(1)
        if "roll_mean" in audit_table.columns:
            audit_table["roll_mean"] = audit_table["roll_mean"].round(1)
        if "z_score" in audit_table.columns:
            audit_table["z_score"] = audit_table["z_score"].round(2)
        if "anomaly_score" in audit_table.columns:
            audit_table["anomaly_score"] = audit_table["anomaly_score"].round(3)

        col_name_map = {
            "date": "Date",
            "kwh": "kWh",
            "roll_mean": "Rolling Mean",
            "z_score": "Z-Score",
            "anomaly_score": "IForest Score",
            "alert_type": "Classification",
            "stat_anomaly": "Stat Flag",
            "iforest_anomaly": "ML Flag",
        }
        audit_table = audit_table.rename(columns={c: col_name_map[c] for c in audit_table.columns if c in col_name_map})
        st.dataframe(audit_table, width="stretch", hide_index=True)

