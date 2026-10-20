"""
pages/prediction.py — WattWise Consumption Prediction Page
Shows historical patterns and next-month consumption forecast.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from prediction_model import get_prediction
from ui.components import page_header
from ui.theme import apply_plotly_layout, chart_palette


def render_prediction():
    page_header(
        "🔮",
        "Consumption Prediction",
        "Next-month electricity usage forecast based on your historical patterns.",
    )
    colors = chart_palette()

    df = db.get_all_consumption()

    if df.empty:
        st.warning(
            "📭 No consumption data available. "
            "Please add consumption records or load sample data first."
        )
        return

    df["date"] = pd.to_datetime(df["date"])
    n = len(df)

    # Status indicator
    col_status, col_count = st.columns([3, 1])
    with col_status:
        if n < 3:
            st.error(f"❌ Need at least 3 records to generate a forecast. You have {n}.")
        else:
            st.success(f"✅ {n} consumption records ready for forecasting.")
    with col_count:
        st.metric("Records Available", n)

    # ── Run prediction ─────────────────────────────────────────────────────────
    with st.spinner("Generating consumption forecast..."):
        result = get_prediction(df)

    if result["status"] == "insufficient_data":
        st.error(result["message"])
        return

    # ── Prediction Result Display ──────────────────────────────────────────────
    st.markdown("---")
    st.subheader("📊 Prediction Results")

    pred_kwh = result["predicted_kwh"]
    avg_tariff = df["tariff"].mean()
    pred_bill = round(pred_kwh * avg_tariff, 2)

    c1, c2, c3 = st.columns(3)
    c1.metric(
        f"🔮 Predicted ({result['next_period']})",
        f"{pred_kwh:,.1f} kWh"
    )
    c2.metric("💰 Estimated Bill", f"₹{pred_bill:,.0f}")
    c3.metric("📈 Avg Historical", f"{df['kwh'].mean():.1f} kWh")

    st.markdown("---")

    # ── Forecast Chart ─────────────────────────────────────────────────────────
    st.subheader("📈 Historical + Forecast Chart")

    fig = go.Figure()

    # Historical actual values
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["kwh"],
        mode="lines+markers",
        name="Actual Consumption",
        line=dict(color=colors["primary"], width=2.5),
        marker=dict(size=8, color=colors["primary"]),
        hovertemplate="<b>%{x|%d %b %Y}</b><br>Actual: %{y:.1f} kWh<extra></extra>"
    ))

    # Forecast point
    next_date_str = result.get("next_period", "")
    try:
        next_date = pd.to_datetime("01 " + next_date_str, format="%d %B %Y")
    except Exception:
        next_date = df["date"].max() + pd.DateOffset(months=1)

    fig.add_trace(go.Scatter(
        x=[next_date], y=[pred_kwh],
        mode="markers",
        name=f"Forecast ({result['next_period']})",
        marker=dict(color=colors["danger"], size=15, symbol="star"),
        hovertemplate=f"<b>Forecast: {pred_kwh:.1f} kWh</b><extra></extra>"
    ))

    apply_plotly_layout(
        fig,
        height=400,
        xaxis_title="Date",
        yaxis_title="kWh",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        hovermode="x unified",
    )
    st.plotly_chart(fig, width="stretch")

    # ── Monthly Pattern ────────────────────────────────────────────────────────
    st.markdown("---")
    st.subheader("📅 Average Consumption by Month")
    df["month_num"] = df["date"].dt.month
    df["month_name"] = df["date"].dt.strftime("%b")
    monthly_avg = df.groupby(["month_num", "month_name"])["kwh"].mean().reset_index()
    monthly_avg = monthly_avg.sort_values("month_num")

    fig2 = go.Figure(go.Bar(
        x=monthly_avg["month_name"],
        y=monthly_avg["kwh"].round(1),
        marker_color=colors["primary"],
        text=monthly_avg["kwh"].round(1),
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>Avg: %{y:.1f} kWh<extra></extra>"
    ))
    apply_plotly_layout(fig2, height=300, xaxis_title="Month", yaxis_title="Avg kWh")
    st.plotly_chart(fig2, width="stretch")