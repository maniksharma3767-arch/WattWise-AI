"""
pages/anomaly_detection.py — WattWise Anomaly Detection Page
Shows statistical analysis to identify unusually high consumption periods.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from anomaly_detector import detect_anomalies, Z_SCORE_THRESHOLD


def render_anomaly_detection():
    st.markdown("""
    <div style='background: linear-gradient(90deg, #1a6b3c 0%, #2e8b57 100%);
         padding: 1rem 1.5rem; border-radius: 12px; margin-bottom: 1.5rem;'>
        <h2 style='color:white; margin:0;'>🚨 Unusual Consumption Detection</h2>
        <p style='color:#c8f0d8; margin:0.2rem 0 0;'>
            Statistical analysis to identify periods with unusually high electricity usage.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.info(
        "ℹ️ **Disclaimer:** These are statistical anomaly indicators based on your "
        "historical consumption patterns. They are **not** confirmed electrical faults, "
        "meter errors, or equipment failures. Use them as a starting point for investigation.",
        icon="ℹ️"
    )

    df = db.get_all_consumption()

    if df.empty:
        st.warning("📭 No consumption data found. Add records or load sample data first.")
        return

    df["date"] = pd.to_datetime(df["date"])
    n = len(df)

    # ── Run Anomaly Detection ──────────────────────────────────────────────────
    result = detect_anomalies(df)

    # ── Status + Stats ─────────────────────────────────────────────────────────
    col1, col2, col3, col4 = st.columns(4)
    stats = result.get("stats", {})

    col1.metric("📊 Records Analyzed", n)
    col2.metric("⚡ Mean Consumption", f"{stats.get('global_mean', 0):.1f} kWh")
    col3.metric("📏 Std Deviation", f"{stats.get('global_std', 0):.1f} kWh")
    col4.metric("🚨 Anomalies Found",
                 str(len(result["anomalies"])) if not result["anomalies"].empty else "0",
                 delta_color="inverse")

    if result["status"] == "insufficient_data":
        st.error(result["message"])
        return

    # ── Detection Method Info ──────────────────────────────────────────────────
    with st.expander("ℹ️ Detection Method", expanded=False):
        st.markdown(f"""
        **Method:** {result['method']}

        **How it works:**
        1. For each consumption record, calculate the rolling average and
           standard deviation of the surrounding window.
        2. Compute a **Z-score**: how many standard deviations the value is above the mean.
        3. Flag records with Z-score > **{Z_SCORE_THRESHOLD}** as unusually high.

        **Z-score formula:** `Z = (consumption - rolling_mean) / rolling_std`

        A Z-score above {Z_SCORE_THRESHOLD} means the value is more than {Z_SCORE_THRESHOLD}σ
        above the rolling average — statistically unusual for your consumption pattern.
        """)

    # ── Main Chart ─────────────────────────────────────────────────────────────
    st.subheader("📈 Consumption Timeline with Anomaly Markers")

    full_df = result.get("full_df", df)
    anomalies = result.get("anomalies", pd.DataFrame())

    fig = go.Figure()

    # Normal consumption
    fig.add_trace(go.Scatter(
        x=full_df["date"], y=full_df["kwh"],
        mode="lines+markers",
        name="Consumption (kWh)",
        line=dict(color="#2e8b57", width=2),
        marker=dict(size=7),
        hovertemplate="<b>%{x|%d %b %Y}</b><br>%{y:.1f} kWh<extra></extra>"
    ))

    # Rolling mean (if available)
    if "roll_mean" in full_df.columns:
        fig.add_trace(go.Scatter(
            x=full_df["date"], y=full_df["roll_mean"],
            mode="lines",
            name="Rolling Mean",
            line=dict(color="#3498db", width=1.5, dash="dash"),
            hovertemplate="<b>Rolling Mean: %{y:.1f} kWh</b><extra></extra>"
        ))

    # Upper threshold line
    if "threshold" in full_df.columns:
        fig.add_trace(go.Scatter(
            x=full_df["date"], y=full_df["threshold"],
            mode="lines",
            name=f"Anomaly Threshold (>{Z_SCORE_THRESHOLD}σ)",
            line=dict(color="#e74c3c", width=1.5, dash="dot"),
            hovertemplate="<b>Threshold: %{y:.1f} kWh</b><extra></extra>"
        ))

    # Anomaly markers
    if not anomalies.empty:
        fig.add_trace(go.Scatter(
            x=anomalies["date"], y=anomalies["kwh"],
            mode="markers",
            name="⚠️ Unusual Consumption",
            marker=dict(color="red", size=14, symbol="x-open", line=dict(width=3)),
            hovertemplate="<b>⚠️ UNUSUAL: %{y:.1f} kWh</b><extra></extra>"
        ))

    fig.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        height=400,
        margin=dict(l=0, r=0, t=30, b=40),
        xaxis=dict(title="Date", showgrid=True, gridcolor="#f0f0f0"),
        yaxis=dict(title="kWh", showgrid=True, gridcolor="#f0f0f0"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        hovermode="x unified",
    )
    st.plotly_chart(fig, use_container_width=True)

    # ── Anomaly Alert Cards ────────────────────────────────────────────────────
    st.markdown("---")
    st.subheader("🚨 Anomaly Alerts")

    if anomalies.empty:
        st.success(
            "✅ No unusual consumption periods detected in your data. "
            "Your electricity usage appears consistent with historical patterns.",
            icon="✅"
        )
    else:
        st.warning(
            f"⚠️ Found **{len(anomalies)} unusual consumption period(s)**. "
            "Review the records below for possible causes.",
            icon="⚠️"
        )
        for i, row in anomalies.iterrows():
            with st.container():
                col_icon, col_detail = st.columns([0.1, 0.9])
                with col_icon:
                    st.markdown("### 🔴")
                with col_detail:
                    date_str = pd.to_datetime(row["date"]).strftime("%d %B %Y")
                    st.markdown(f"**{date_str}** — {row['kwh']:.1f} kWh")
                    st.caption(row.get("reason", "Above-average consumption detected."))
                    if "deviation_pct" in row:
                        pct = float(row["deviation_pct"])
                        st.progress(min(pct / 200, 1.0),
                                     text=f"Deviation: +{pct:.1f}% above rolling average")
                st.markdown("---")

    # ── Z-Score Distribution ───────────────────────────────────────────────────
    if "z_score" in full_df.columns:
        st.subheader("📊 Z-Score Distribution")
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            x=full_df["date"].dt.strftime("%d %b %Y"),
            y=full_df["z_score"],
            marker_color=[
                "#e74c3c" if z > Z_SCORE_THRESHOLD else "#2e8b57"
                for z in full_df["z_score"]
            ],
            hovertemplate="<b>%{x}</b><br>Z-score: %{y:.2f}<extra></extra>"
        ))
        fig2.add_hline(
            y=Z_SCORE_THRESHOLD, line_dash="dash", line_color="red",
            annotation_text=f"Threshold ({Z_SCORE_THRESHOLD}σ)",
            annotation_position="right"
        )
        fig2.update_layout(
            plot_bgcolor="white", paper_bgcolor="white",
            height=280,
            margin=dict(l=0, r=0, t=20, b=60),
            xaxis=dict(tickangle=-45),
            yaxis=dict(title="Z-Score"),
        )
        st.plotly_chart(fig2, use_container_width=True)

    # ── Detailed Table ─────────────────────────────────────────────────────────
    st.subheader("📋 All Records with Anomaly Flag")
    if "z_score" in full_df.columns and "is_anomaly" in full_df.columns:
        display = full_df[["date", "kwh", "z_score", "is_anomaly"]].copy()
        display["date"] = pd.to_datetime(display["date"]).dt.strftime("%d %b %Y")
        display["z_score"] = display["z_score"].round(2)
        display["status"] = display["is_anomaly"].apply(
            lambda x: "⚠️ Unusual" if x else "✅ Normal"
        )
        display = display.drop(columns=["is_anomaly"]).rename(columns={
            "date": "Date", "kwh": "kWh", "z_score": "Z-Score", "status": "Status"
        })
        st.dataframe(display, use_container_width=True, hide_index=True)
