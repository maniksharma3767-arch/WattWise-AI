"""
pages/prediction.py — WattWise ML Prediction Page
Shows historical patterns and ML-based next-month consumption forecast.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from prediction_model import get_prediction, MIN_RECORDS_FOR_PREDICTION


def render_prediction():
    st.markdown("""
    <div style='background: linear-gradient(90deg, #1a6b3c 0%, #2e8b57 100%);
         padding: 1rem 1.5rem; border-radius: 12px; margin-bottom: 1.5rem;'>
        <h2 style='color:white; margin:0;'>🔮 ML-Based Consumption Prediction</h2>
        <p style='color:#c8f0d8; margin:0.2rem 0 0;'>
            Ridge Regression model trained on your historical data to forecast
            next month's electricity usage.
        </p>
    </div>
    """, unsafe_allow_html=True)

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
            st.error(f"❌ Need at least 3 records to predict. You have {n}.")
        elif n < MIN_RECORDS_FOR_PREDICTION:
            st.warning(
                f"⚠️ You have {n} records. A weighted average will be used "
                f"(ML model activates at {MIN_RECORDS_FOR_PREDICTION}+ records)."
            )
        else:
            st.success(
                f"✅ {n} records available — ML model (Ridge Regression) is active."
            )
    with col_count:
        st.metric("Records Available", n, help=f"Need ≥{MIN_RECORDS_FOR_PREDICTION} for full ML mode")

    # ── Run prediction ─────────────────────────────────────────────────────────
    with st.spinner("Training model on your data..."):
        result = get_prediction(df)

    # ── Model Info ─────────────────────────────────────────────────────────────
    with st.expander("ℹ️ How This Model Works", expanded=False):
        st.markdown(f"""
        **Model:** {result['model_used']}

        **Features used:**
        - `month_num` — Month of the year (1–12), captures seasonality
        - `year` — Calendar year (captures long-term trends)
        - `row_index` — Sequential position (proxy for time trend)
        - `lag_1` — Previous period's consumption (most informative)
        - `rolling_mean_3` — 3-period rolling average (smoothed signal)

        **Train/test strategy:**
        - When ≥{MIN_RECORDS_FOR_PREDICTION} records: last 20% used for evaluation (time-aware split)
        - When <{MIN_RECORDS_FOR_PREDICTION} records: weighted moving average fallback

        **Evaluation metric:** MAE (Mean Absolute Error) — lower is better.

        **⚠️ Disclaimer:** Predictions are estimates based on historical patterns.
        Accuracy improves with more data. Real-world factors (appliance changes,
        seasonal extremes, occupancy) may cause actual consumption to differ.
        """)

    if result["status"] == "insufficient_data":
        st.error(result["message"])
        return

    # ── Prediction Result Display ──────────────────────────────────────────────
    st.markdown("---")
    st.subheader("📊 Prediction Results")

    pred_kwh = result["predicted_kwh"]
    # Use the average tariff for cost estimate
    avg_tariff = df["tariff"].mean()
    pred_bill = round(pred_kwh * avg_tariff, 2)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(
        f"🔮 Predicted ({result['next_period']})",
        f"{pred_kwh:,.1f} kWh"
    )
    c2.metric("💰 Estimated Bill", f"₹{pred_bill:,.0f}")
    c3.metric("📈 Avg Historical", f"{df['kwh'].mean():.1f} kWh")
    if result["mae"] is not None:
        c4.metric("📉 Model MAE", f"{result['mae']:.1f} kWh",
                   help="Mean Absolute Error on held-out test data. Lower is better.")
    else:
        c4.metric("🔄 Method", result["model_used"])

    # Status message
    st.info(result["message"].replace("**", ""))

    st.markdown("---")

    # ── Forecast Chart ─────────────────────────────────────────────────────────
    st.subheader("📈 Historical + Forecast Chart")

    hist_df = result.get("history_df", pd.DataFrame())

    fig = go.Figure()

    # Historical actual values
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["kwh"],
        mode="lines+markers",
        name="Actual Consumption",
        line=dict(color="#2e8b57", width=2.5),
        marker=dict(size=8, color="#2e8b57"),
        hovertemplate="<b>%{x|%d %b %Y}</b><br>Actual: %{y:.1f} kWh<extra></extra>"
    ))

    # Model fit line (if available)
    if not hist_df.empty and "predicted_kwh" in hist_df.columns:
        fig.add_trace(go.Scatter(
            x=hist_df["date"], y=hist_df["predicted_kwh"],
            mode="lines",
            name="Model Fit",
            line=dict(color="#f4a261", width=2, dash="dot"),
            hovertemplate="<b>%{x|%d %b %Y}</b><br>Model: %{y:.1f} kWh<extra></extra>"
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
        marker=dict(color="#e74c3c", size=15, symbol="star"),
        hovertemplate=f"<b>Forecast: {pred_kwh:.1f} kWh</b><extra></extra>"
    ))

    # Shaded uncertainty band (±MAE if available)
    if result["mae"] is not None:
        mae = result["mae"]
        fig.add_trace(go.Scatter(
            x=[next_date, next_date],
            y=[max(0, pred_kwh - mae), pred_kwh + mae],
            mode="lines",
            name=f"±MAE Range ({mae:.1f} kWh)",
            line=dict(color="rgba(231,76,60,0.3)", width=0),
            fill="tonexty",
            fillcolor="rgba(231,76,60,0.15)",
            showlegend=True,
        ))

    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        height=400,
        margin=dict(l=0, r=0, t=30, b=40),
        xaxis=dict(title="Date", showgrid=True, gridcolor="#f0f0f0"),
        yaxis=dict(title="kWh", showgrid=True, gridcolor="#f0f0f0"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        hovermode="x unified",
    )
    st.plotly_chart(fig, use_container_width=True)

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
        marker_color="#2e8b57",
        text=monthly_avg["kwh"].round(1),
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>Avg: %{y:.1f} kWh<extra></extra>"
    ))
    fig2.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        height=300,
        margin=dict(l=0, r=0, t=20, b=40),
        xaxis=dict(title="Month"),
        yaxis=dict(title="Avg kWh"),
    )
    st.plotly_chart(fig2, use_container_width=True)
