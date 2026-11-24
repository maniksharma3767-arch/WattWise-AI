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

    st.info(
        "**Engineering Note & Disclaimer:** Detected anomalies represent **statistical and behavioral divergence indicators** "
        "calculated against your historical baseline. They are **not** accusations of electricity theft or verified electrical equipment faults. "
        "They are designed to prompt targeted investigation."
    )

    df = db.get_all_consumption()

    if df.empty:
        st.warning("No consumption data available. Please add records or load sample data from **Reports & Data**.")
        return

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    n = len(df)

    # ── Detection Method Selector ────────────────────────────────────────────
    col_sel, col_mode = st.columns([2, 2])
    with col_sel:
        engine_choice = st.radio(
            "Anomaly Detection Engine",
            ["Combined (Statistical + Isolation Forest)", "Statistical Only (Z-Score)", "Isolation Forest Only (ML)"],
            horizontal=True,
        )
    engine_key = "combined" if "Combined" in engine_choice else "statistical" if "Statistical" in engine_choice else "isolation_forest"

    # ── Run Detection ────────────────────────────────────────────────────────
    result = detect_anomalies(df, method=engine_key)

    if result["status"] == "insufficient_data":
        st.error(result["message"])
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
    c3.metric("High-Usage Alerts", counts["high_alerts"], delta=f"{counts['high_alerts']} spikes", delta_color="inverse")
    c4.metric("Low-Usage Alerts", counts["low_alerts"], delta=f"{counts['low_alerts']} dips", delta_color="normal")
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
        line=dict(color=colors["primary"], width=2.5),
        marker=dict(size=7, color=colors["primary"]),
        hovertemplate="<b>%{x|%d %b %Y}</b><br>Consumption: %{y:.1f} kWh<extra></extra>",
    ))

    # Rolling baseline mean
    if "roll_mean" in full_df.columns:
        fig.add_trace(go.Scatter(
            x=full_df["date"], y=full_df["roll_mean"],
            mode="lines",
            name="Rolling Baseline Mean",
            line=dict(color=colors["info"], width=1.8, dash="dash"),
            hovertemplate="Baseline: %{y:.1f} kWh<extra></extra>",
        ))

    # Statistical Upper Threshold line (+1.8σ)
    if "threshold_high" in full_df.columns:
        fig.add_trace(go.Scatter(
            x=full_df["date"], y=full_df["threshold_high"],
            mode="lines",
            name=f"High Threshold (+{Z_SCORE_HIGH_THRESHOLD}σ)",
            line=dict(color=colors["danger"], width=1.5, dash="dot"),
            hovertemplate="High Threshold: %{y:.1f} kWh<extra></extra>",
        ))

    # Statistical Lower Threshold line (-1.8σ)
    if "threshold_low" in full_df.columns and full_df["threshold_low"].max() > 0:
        fig.add_trace(go.Scatter(
            x=full_df["date"], y=full_df["threshold_low"],
            mode="lines",
            name=f"Low Threshold ({Z_SCORE_LOW_THRESHOLD}σ)",
            line=dict(color=colors["warning"], width=1.5, dash="dot"),
            hovertemplate="Low Threshold: %{y:.1f} kWh<extra></extra>",
        ))

    # High Anomalies Scatter
    if not high_anomalies.empty:
        fig.add_trace(go.Scatter(
            x=high_anomalies["date"], y=high_anomalies["kwh"],
            mode="markers",
            name="High Usage Spike",
            marker=dict(color="red", size=13, symbol="triangle-up", line=dict(width=2, color="darkred")),
            hovertemplate="<b>HIGH SPIKE: %{y:.1f} kWh</b><br>%{x|%d %b %Y}<extra></extra>",
        ))

    # Low Anomalies Scatter
    if not low_anomalies.empty:
        fig.add_trace(go.Scatter(
            x=low_anomalies["date"], y=low_anomalies["kwh"],
            mode="markers",
            name="Low Usage Dip",
            marker=dict(color="orange", size=13, symbol="triangle-down", line=dict(width=2, color="darkorange")),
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
            is_high = row["alert_type"] == "High Usage"
            alert_color = "red" if is_high else "orange"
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
        audit_table = full_df[["date", "kwh", "roll_mean", "z_score", "anomaly_score", "alert_type", "stat_anomaly", "iforest_anomaly"]].copy()
        audit_table["date"] = pd.to_datetime(audit_table["date"]).dt.strftime("%Y-%m-%d")
        audit_table["kwh"] = audit_table["kwh"].round(1)
        audit_table["roll_mean"] = audit_table["roll_mean"].round(1)
        audit_table["z_score"] = audit_table["z_score"].round(2)
        audit_table["anomaly_score"] = audit_table["anomaly_score"].round(3)
        audit_table.columns = ["Date", "kWh", "Rolling Mean", "Z-Score", "IForest Score", "Classification", "Stat Flag", "ML Flag"]
        st.dataframe(audit_table, width="stretch", hide_index=True)
