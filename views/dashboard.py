"""
pages/dashboard.py — WattWise Main Dashboard
Displays KPI cards, consumption trend, and alerts.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from data_processor import compute_kpi, compute_period_change
from prediction_model import get_prediction
from anomaly_detector import detect_anomalies


def _kpi_card(label: str, value: str, delta: str = "", delta_color: str = "normal",
               icon: str = "") -> None:
    """Render a styled KPI metric using st.metric."""
    st.metric(label=f"{icon} {label}", value=value,
               delta=delta if delta else None,
               delta_color=delta_color)


def render_dashboard():
    st.markdown("""
    <div style='background: linear-gradient(90deg, #1a6b3c 0%, #2e8b57 100%);
         padding: 1.2rem 1.5rem; border-radius: 12px; margin-bottom: 1.5rem;'>
        <h1 style='color:white; margin:0; font-size:2rem;'>⚡ WattWise Dashboard</h1>
        <p style='color:#c8f0d8; margin:0.2rem 0 0; font-size:0.95rem;'>
            AI-Based Electricity Consumption Analyzer — Real-Time Overview
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ── Load data ─────────────────────────────────────────────────────────────
    df = db.get_all_consumption()
    appliance_df = db.get_all_appliances()

    if df.empty:
        st.info(
            "📭 **No consumption data found.** "
            "Go to **Add Consumption Data** to enter records, "
            "or use **Reports → Load Sample Data** for a quick demo.",
            icon="💡"
        )
        return

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")

    # ── KPI Computation ───────────────────────────────────────────────────────
    kpi = compute_kpi(df)
    pct_change = compute_period_change(df)
    pred_result = get_prediction(df)
    anomaly_result = detect_anomalies(df)

    # ── Row 1: Core KPI Cards ─────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        _kpi_card(
            "Total Consumption",
            f"{kpi['total_kwh']:,.1f} kWh",
            icon="⚡"
        )
    with c2:
        _kpi_card(
            "Estimated Bill",
            f"₹{kpi['total_bill']:,.0f}",
            icon="🧾"
        )
    with c3:
        delta_str = f"{pct_change:+.1f}% vs prev month" if pct_change != 0 else ""
        delta_color = "inverse" if pct_change > 0 else "normal"
        _kpi_card(
            "Avg per Record",
            f"{kpi['avg_daily_kwh']:,.1f} kWh",
            delta=delta_str,
            delta_color=delta_color,
            icon="📊"
        )
    with c4:
        if pred_result["predicted_kwh"] is not None:
            _kpi_card(
                f"Predicted ({pred_result['next_period']})",
                f"{pred_result['predicted_kwh']:,.1f} kWh",
                icon="🔮"
            )
        else:
            _kpi_card("ML Prediction", "Need more data", icon="🔮")

    st.markdown("---")

    # ── Row 2: Trend Chart + Anomaly Alerts ──────────────────────────────────
    col_chart, col_alerts = st.columns([2, 1])

    with col_chart:
        st.subheader("📈 Consumption Trend")
        fig = go.Figure()

        # Actual consumption
        fig.add_trace(go.Scatter(
            x=df["date"], y=df["kwh"],
            mode="lines+markers",
            name="Actual (kWh)",
            line=dict(color="#2e8b57", width=2.5),
            marker=dict(size=7, color="#2e8b57"),
            hovertemplate="<b>%{x|%d %b %Y}</b><br>%{y:.1f} kWh<extra></extra>"
        ))

        # Predicted overlay if available
        if pred_result["status"] == "ok" and not pred_result["history_df"].empty:
            hist = pred_result["history_df"]
            if "predicted_kwh" in hist.columns:
                fig.add_trace(go.Scatter(
                    x=hist["date"], y=hist["predicted_kwh"],
                    mode="lines",
                    name="Model Fit",
                    line=dict(color="#f4a261", width=1.5, dash="dot"),
                    hovertemplate="<b>Model: %{y:.1f} kWh</b><extra></extra>"
                ))

        # Anomaly markers
        anomalies = anomaly_result.get("anomalies", pd.DataFrame())
        if not anomalies.empty:
            fig.add_trace(go.Scatter(
                x=anomalies["date"], y=anomalies["kwh"],
                mode="markers",
                name="⚠️ Unusual",
                marker=dict(color="red", size=12, symbol="x"),
                hovertemplate="<b>⚠️ Unusual: %{y:.1f} kWh</b><extra></extra>"
            ))

        fig.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            height=350,
            margin=dict(l=0, r=0, t=20, b=40),
            xaxis=dict(title="Date", showgrid=True, gridcolor="#f0f0f0"),
            yaxis=dict(title="kWh", showgrid=True, gridcolor="#f0f0f0"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
            hovermode="x unified",
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_alerts:
        st.subheader("🚨 Alerts")
        if not anomalies.empty:
            for _, row in anomalies.iterrows():
                st.warning(
                    f"**{pd.to_datetime(row['date']).strftime('%d %b %Y')}**\n\n"
                    f"🔴 {row['kwh']:.1f} kWh — {row['deviation_pct']:.0f}% above avg",
                    icon="⚠️"
                )
        else:
            st.success("✅ No unusual consumption detected.", icon="✅")

        # Quick stats box
        st.markdown("#### 📋 Quick Stats")
        st.markdown(f"""
        | Metric | Value |
        |--------|-------|
        | Records | {kpi['record_count']} |
        | Months | {kpi['months_covered']} |
        | Avg Monthly | {kpi['avg_monthly_kwh']:.1f} kWh |
        | Max Record | {df['kwh'].max():.1f} kWh |
        | Min Record | {df['kwh'].min():.1f} kWh |
        """)

    st.markdown("---")

    # ── Row 3: Monthly Bar Chart + Category Breakdown ─────────────────────────
    col_bar, col_pie = st.columns(2)

    with col_bar:
        st.subheader("📅 Monthly Consumption")
        monthly = db.get_monthly_summary()
        if not monthly.empty:
            fig2 = go.Figure(go.Bar(
                x=monthly["month"],
                y=monthly["total_kwh"],
                marker_color="#2e8b57",
                hovertemplate="<b>%{x}</b><br>%{y:.1f} kWh<br>₹%{customdata:.0f}<extra></extra>",
                customdata=monthly["estimated_bill"],
                text=monthly["total_kwh"].round(0),
                textposition="outside",
            ))
            fig2.update_layout(
                plot_bgcolor="white",
                paper_bgcolor="white",
                height=300,
                margin=dict(l=0, r=0, t=20, b=60),
                xaxis=dict(title="Month", tickangle=-45),
                yaxis=dict(title="kWh"),
                showlegend=False,
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No monthly data available yet.")

    with col_pie:
        st.subheader("🏷️ Category Breakdown")
        if "category" in df.columns and df["category"].notna().any():
            cat_data = df.groupby("category")["kwh"].sum().reset_index()
            cat_data = cat_data[cat_data["kwh"] > 0]
            if not cat_data.empty:
                fig3 = px.pie(
                    cat_data,
                    names="category",
                    values="kwh",
                    color_discrete_sequence=px.colors.qualitative.Set2,
                    hole=0.4,
                )
                fig3.update_layout(
                    height=300,
                    margin=dict(l=0, r=0, t=20, b=20),
                    showlegend=True,
                    legend=dict(orientation="v"),
                )
                fig3.update_traces(
                    textposition="inside",
                    textinfo="percent+label",
                    hovertemplate="<b>%{label}</b><br>%{value:.1f} kWh (%{percent})<extra></extra>",
                )
                st.plotly_chart(fig3, use_container_width=True)
            else:
                st.info("No category data available.")
        else:
            st.info("No category data available.")

    # ── Row 4: Appliance Breakdown (if data exists) ───────────────────────────
    if not appliance_df.empty:
        st.markdown("---")
        st.subheader("🔌 Appliance Energy Overview")
        from bill_calculator import enrich_appliances_with_energy
        avg_tariff = df["tariff"].mean() if not df.empty else 6.5
        enriched = enrich_appliances_with_energy(appliance_df, tariff=avg_tariff)
        top_appliances = enriched.nlargest(10, "monthly_kwh")

        # Sample gradient colors so all bars (including 10th) render cleanly
        bar_colors = (
            px.colors.sample_colorscale("Greens_r", [i / max(len(top_appliances) - 1, 1) for i in range(len(top_appliances))])
            if len(top_appliances) > 1
            else ["#2e8b57"]
        )

        fig4 = go.Figure(go.Bar(
            x=top_appliances["monthly_kwh"],
            y=top_appliances["name"],
            orientation="h",
            marker_color=bar_colors,
            text=top_appliances["monthly_kwh"].round(1).astype(str) + " kWh",
            textposition="outside",
            textfont=dict(color="#FFFFFF", size=12, weight="bold"),
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>%{x:.1f} kWh/month<extra></extra>",
        ))
        fig4.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            height=360,
            margin=dict(l=0, r=120, t=10, b=40),
            xaxis=dict(
                title=dict(
                    text="Monthly kWh",
                    font=dict(color="#FFFFFF", size=13, weight="bold")
                ),
                tickfont=dict(color="#E0E0E0", size=11, weight="bold"),
                showgrid=True,
                gridcolor="rgba(255, 255, 255, 0.25)",
                zeroline=True,
                zerolinecolor="rgba(255, 255, 255, 0.3)",
            ),
            yaxis=dict(
                autorange="reversed",
                tickfont=dict(color="#FFFFFF", size=12, weight="bold"),
                showgrid=False,
            ),
        )
        st.plotly_chart(fig4, use_container_width=True)
