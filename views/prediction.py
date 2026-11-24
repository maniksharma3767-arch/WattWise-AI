"""
views/prediction.py — WattWise Machine Learning Consumption Forecasting Page
Implements and compares Linear Regression and Random Forest Regressor on time-ordered data,
evaluates MAE, MSE, RMSE, and R2 against a Naive Baseline, and provides multi-horizon forecasts.
"""

from __future__ import annotations

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from prediction_model import evaluate_and_compare_models, MIN_RECORDS_FOR_PREDICTION
from ui.components import page_header
from ui.theme import apply_plotly_layout, chart_palette


def render_prediction():
    page_header(
        "🤖",
        "ML Consumption Forecasting",
        "Linear Regression & Random Forest models with time-ordered evaluation and multi-horizon forecasting.",
        badge="Scikit-Learn ML Engine",
    )
    colors = chart_palette()

    df = db.get_all_consumption()

    if df.empty:
        st.warning("No consumption data available. Please add records or load sample data from **Reports & Data**.")
        return

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    n = len(df)

    # ── Status and Evaluation Strategy ───────────────────────────────────────
    col_stat1, col_stat2, col_stat3 = st.columns([2, 1, 1])
    with col_stat1:
        if n < MIN_RECORDS_FOR_PREDICTION:
            st.error(
                f"**Data Limitation:** Currently {n} record(s) available. "
                f"A minimum of {MIN_RECORDS_FOR_PREDICTION} records is required to train reliable ML models "
                "without overfitting. Please add more records."
            )
        else:
            st.success(f"**ML Pipeline Ready:** {n} time-ordered records available for training & evaluation.")
    with col_stat2:
        st.metric("Total Records", n)
    with col_stat3:
        avg_tariff = float(df["tariff"].mean()) if not df.empty else 6.50
        st.metric("Avg Tariff", f"₹{avg_tariff:.2f}/kWh")

    if n < MIN_RECORDS_FOR_PREDICTION:
        return

    # ── Run Machine Learning Evaluation Pipeline ─────────────────────────────
    with st.spinner("Training Linear Regression and Random Forest models..."):
        ml_results = evaluate_and_compare_models(df)

    if ml_results["status"] != "ok":
        st.error(ml_results.get("message", "Could not complete ML forecasting."))
        return

    best_model_name = ml_results["best_model"]
    next_month_info = ml_results["forecast_next_month"]
    pred_best_kwh = next_month_info["best"]
    pred_best_bill = round(pred_best_kwh * avg_tariff, 2)
    seven_day_df = ml_results["forecast_7days"]
    comp_df = ml_results["comparison_table"]
    test_comp = ml_results["test_comparison_df"]

    # ── Top Prediction KPI Cards ─────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(
        f"Next Month ({next_month_info['period']})",
        f"{pred_best_kwh:,.1f} kWh",
        help=f"Forecasted using {best_model_name}",
    )
    c2.metric("Estimated Cost", f"₹{pred_best_bill:,.0f}")
    c3.metric("Top Model", best_model_name)
    best_rmse = min(ml_results["lr_metrics"]["rmse"], ml_results["rf_metrics"]["rmse"])
    c4.metric("Hold-out RMSE", f"{best_rmse} kWh")

    st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)

    # ── Section 1: Model Comparison Dashboard ────────────────────────────────
    st.subheader("📊 Model Performance Comparison (Hold-Out Test Evaluation)")
    st.markdown(
        "Models are evaluated on a **strict time-ordered test split** (no future data leakage, no random shuffling). "
        "The **Naive Baseline** represents predicting the previous observation ($y_{t-1}$) to objectively verify if ML outperforms simple persistence."
    )

    col_tbl, col_bars = st.columns([3, 2])

    with col_tbl:
        formatted_comp = comp_df.copy()
        formatted_comp.columns = ["Algorithm", "MAE (kWh)", "MSE", "RMSE (kWh)", "R² Score"]
        st.dataframe(formatted_comp, width="stretch", hide_index=True)

        if not ml_results["has_eval_split"]:
            st.caption("ℹ️ *Note: With fewer than 10 records, in-sample diagnostics are shown. Add ≥10 records for full hold-out split.*")
        else:
            st.caption(f"✓ *Evaluated on {ml_results['n_test']} hold-out test periods after training on {ml_results['n_train']} historical periods.*")

    with col_bars:
        fig_metrics = go.Figure()
        fig_metrics.add_trace(go.Bar(
            name="MAE (kWh)",
            x=comp_df["Model"],
            y=comp_df["mae"],
            marker_color=colors["primary"],
        ))
        fig_metrics.add_trace(go.Bar(
            name="RMSE (kWh)",
            x=comp_df["Model"],
            y=comp_df["rmse"],
            marker_color=colors["accent"],
        ))
        apply_plotly_layout(
            fig_metrics,
            height=260,
            yaxis_title="Error (kWh - Lower is Better)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        st.plotly_chart(fig_metrics, width="stretch")

    # ── Section 2: Actual vs Predicted Test Evaluation Chart ─────────────────
    st.subheader("📈 Test Set: Actual vs Predicted Predictions")
    fig_eval = go.Figure()

    fig_eval.add_trace(go.Scatter(
        x=[pd.to_datetime(d).strftime("%d %b %Y") for d in test_comp["date"]],
        y=test_comp["actual"],
        mode="lines+markers",
        name="Actual Consumption",
        line=dict(color=colors["text"], width=3),
        marker=dict(size=10, symbol="circle"),
    ))

    fig_eval.add_trace(go.Scatter(
        x=[pd.to_datetime(d).strftime("%d %b %Y") for d in test_comp["date"]],
        y=test_comp["predicted_rf"],
        mode="lines+markers",
        name="Random Forest",
        line=dict(color=colors["primary"], width=2.2, dash="dash"),
        marker=dict(size=8, symbol="square"),
    ))

    fig_eval.add_trace(go.Scatter(
        x=[pd.to_datetime(d).strftime("%d %b %Y") for d in test_comp["date"]],
        y=test_comp["predicted_lr"],
        mode="lines+markers",
        name="Linear Regression",
        line=dict(color=colors["info"], width=2.2, dash="dot"),
        marker=dict(size=8, symbol="diamond"),
    ))

    apply_plotly_layout(
        fig_eval,
        height=360,
        xaxis_title="Test Evaluation Period",
        yaxis_title="Consumption (kWh)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        hovermode="x unified",
    )
    st.plotly_chart(fig_eval, width="stretch")

    # ── Section 3: Next-Month & 7-Day Recursive Forecast ─────────────────────
    st.markdown("---")
    st.subheader(f"🔮 Multi-Horizon Projections: Next 7 Days & {next_month_info['period']}")

    tab_month, tab_7days = st.tabs(["Next Month Forecast", "Next 7-Day Daily Forecast"])

    with tab_month:
        cm1, cm2, cm3 = st.columns(3)
        with cm1:
            st.markdown("#### Linear Regression")
            st.metric("Forecasted kWh", f"{next_month_info['linear_regression']:.1f} kWh")
            st.metric("Estimated Cost", f"₹{next_month_info['linear_regression'] * avg_tariff:,.0f}")
        with cm2:
            st.markdown("#### Random Forest Regressor")
            st.metric("Forecasted kWh", f"{next_month_info['random_forest']:.1f} kWh")
            st.metric("Estimated Cost", f"₹{next_month_info['random_forest'] * avg_tariff:,.0f}")
        with cm3:
            st.markdown("#### Selected Optimal Forecast")
            st.metric(f"Best: {best_model_name}", f"{pred_best_kwh:.1f} kWh")
            st.metric("Estimated Cost", f"₹{pred_best_bill:,.0f}")

    with tab_7days:
        st.markdown("Next 7 sequential days forecast calculated autoregressively:")
        col_7_tbl, col_7_chart = st.columns([2, 3])

        with col_7_tbl:
            seven_display = seven_day_df.copy()
            seven_display["date"] = pd.to_datetime(seven_display["date"]).dt.strftime("%a, %d %b")
            seven_display["est_cost"] = (seven_display["predicted_kwh"] * avg_tariff).round(1)
            st.dataframe(
                seven_display[["date", "predicted_lr", "predicted_rf", "predicted_kwh", "est_cost"]].rename(columns={
                    "date": "Date", "predicted_lr": "Linear Reg (kWh)", "predicted_rf": "Random Forest (kWh)",
                    "predicted_kwh": "Selected (kWh)", "est_cost": "Est. Cost (₹)"
                }),
                width="stretch",
                hide_index=True,
            )

        with col_7_chart:
            fig_7d = go.Figure()
            fig_7d.add_trace(go.Bar(
                x=[pd.to_datetime(d).strftime("%a %d") for d in seven_day_df["date"]],
                y=seven_day_df["predicted_kwh"],
                marker_color=colors["primary"],
                text=seven_day_df["predicted_kwh"].round(1),
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Forecast: %{y:.1f} kWh<extra></extra>",
            ))
            apply_plotly_layout(fig_7d, height=280, xaxis_title="Forecast Date", yaxis_title="Predicted kWh")
            st.plotly_chart(fig_7d, width="stretch")

    # ── Section 4: Machine Learning Methodology & Features ───────────────────
    with st.expander("ℹ️ AI/ML Engineering Methodology & Input Features", expanded=False):
        st.markdown("""
        ### Feature Engineering & Modeling Architecture
        - **`month_num` (1–12):** Captures seasonal climate fluctuations (e.g. summer cooling and winter loads).
        - **`day` (1–31):** Identifies billing cycle progression and beginning/end-of-month patterns.
        - **`day_of_week` (0–6):** Captures weekly lifestyle divergence (weekday routine vs weekend occupancy).
        - **`row_index`:** Sequential chronological integer acting as a proxy for long-term growth or decline trend.
        - **`lag_1` ($y_{t-1}$):** Previous period's consumption (shifted strictly by 1 to eliminate data leakage).
        - **`rolling_mean_3`:** 3-period moving average of strictly prior observations.

        ### Model Validation
        - **No Random Shuffling:** Unlike standard cross-validation, time-series data requires strict chronological ordering. Future information is never leaked into training folds.
        - **Standardization:** `StandardScaler` is fitted solely on the training partition and applied to test and forward horizons.
        """)
