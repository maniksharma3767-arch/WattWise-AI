"""
views/prediction.py — WattWise Consumption Forecast Page
Clean, consumer-friendly electricity consumption and cost forecasting view.
"""

from __future__ import annotations

import os
import sys

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from prediction_model import MIN_RECORDS_FOR_PREDICTION, evaluate_and_compare_models
from ui.components import page_header
from ui.theme import apply_plotly_layout, chart_palette


def _inject_forecast_card_styles() -> None:
    """Inject lightweight card CSS matching WattWise's existing surface/shadow tokens."""
    st.markdown(
        """
        <style>
        .ww-forecast-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 1rem;
            margin: 0.4rem 0 1.25rem;
        }
        .ww-forecast-card {
            background: var(--ww-surface);
            border: 1px solid var(--ww-border);
            border-radius: var(--ww-radius-md);
            box-shadow: var(--ww-shadow);
            padding: 1.15rem 1.25rem;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            gap: 0.7rem;
            transition: transform .18s var(--ww-ease), box-shadow .18s var(--ww-ease);
        }
        .ww-forecast-card:hover {
            box-shadow: var(--ww-shadow-hover);
            transform: translateY(-2px);
        }
        .ww-forecast-card-head {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.5rem;
        }
        .ww-forecast-card-title {
            color: var(--ww-text-muted);
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            margin: 0;
        }
        .ww-forecast-pill {
            background: var(--ww-primary-soft);
            color: var(--ww-primary);
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 650;
            padding: 0.22rem 0.6rem;
            white-space: nowrap;
        }
        .ww-forecast-pill.ready {
            background: var(--ww-success-soft);
            color: var(--ww-success);
        }
        .ww-forecast-main-val {
            color: var(--ww-text);
            font-size: clamp(1.55rem, 2.3vw, 1.95rem);
            font-weight: 780;
            letter-spacing: -0.03em;
            line-height: 1.15;
            margin: 0.1rem 0;
        }
        .ww-forecast-sub-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            border-top: 1px solid var(--ww-border);
            padding-top: 0.55rem;
            font-size: 0.84rem;
        }
        .ww-forecast-sub-label {
            color: var(--ww-text-muted);
            font-weight: 500;
        }
        .ww-forecast-sub-val {
            color: var(--ww-text);
            font-weight: 700;
        }
        @media (max-width: 900px) {
            .ww-forecast-grid {
                grid-template-columns: 1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_prediction() -> None:
    page_header(
        "🔮",
        "Consumption Forecast",
        "Estimated upcoming electricity usage and projected costs based on your historical records.",
        badge="Usage Projection",
    )
    _inject_forecast_card_styles()
    colors = chart_palette()

    df = db.get_all_consumption()

    if df is None or df.empty:
        st.info(
            "**No consumption data available.** "
            "Please add consumption records from **Add Consumption Data** or load sample data from **Reports & Data** to view your forecast."
        )
        return

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["kwh"] = pd.to_numeric(df["kwh"], errors="coerce")
    df = df.dropna(subset=["date", "kwh"])
    df = df[df["kwh"] >= 0].sort_values("date").reset_index(drop=True)

    n = len(df)
    if n < MIN_RECORDS_FOR_PREDICTION:
        st.warning(
            f"**More consumption data is required to generate a forecast.** "
            f"Currently {n} valid record(s) are available. Please add at least "
            f"{MIN_RECORDS_FOR_PREDICTION} records spanning multiple dates."
        )
        return

    with st.spinner("Calculating your consumption forecast..."):
        results = evaluate_and_compare_models(df)

    if results.get("status") != "ok":
        st.warning(
            results.get(
                "message",
                "More consumption data is required to generate a reliable forecast.",
            )
        )
        return

    next_month_info = results["forecast_next_month"]
    next_month_kwh = float(next_month_info["best"])
    next_month_cost = float(next_month_info["estimated_cost"])
    next_month_period = str(next_month_info["period"])

    seven_day_df = results["forecast_7days"].copy()
    seven_day_total_kwh = round(float(seven_day_df["predicted_kwh"].sum()), 1)
    seven_day_total_cost = round(float(seven_day_df["estimated_cost"].sum()), 2)

    start_7d = pd.to_datetime(seven_day_df["date"].iloc[0]).strftime("%d %b")
    end_7d = pd.to_datetime(seven_day_df["date"].iloc[-1]).strftime("%d %b %Y")
    seven_day_range = f"{start_7d} – {end_7d}"

    effective_tariff = float(results["effective_tariff"])
    accuracy_pct = results.get("accuracy_pct")
    has_eval_split = bool(results.get("has_eval_split"))
    forecast_status = "Verified Forecast" if has_eval_split else "Active Estimate"

    # ── Primary Section: Consumption Forecast (3 Cards) ──────────────────────
    st.subheader("Consumption Forecast")

    accuracy_row_html = ""
    if accuracy_pct is not None:
        accuracy_row_html = (
            '<div class="ww-forecast-sub-row">'
            '<span class="ww-forecast-sub-label">Forecast Accuracy</span>'
            f'<span class="ww-forecast-sub-val">{accuracy_pct:.1f}%</span>'
            '</div>'
        )
    else:
        accuracy_row_html = (
            '<div class="ww-forecast-sub-row">'
            '<span class="ww-forecast-sub-label">Tariff Applied</span>'
            f'<span class="ww-forecast-sub-val">₹{effective_tariff:.2f}/kWh</span>'
            '</div>'
        )

    cards_html = (
        '<div class="ww-forecast-grid">'
        # Card 1: Next 7 Days Forecast
        '<div class="ww-forecast-card">'
        '<div>'
        '<div class="ww-forecast-card-head">'
        '<p class="ww-forecast-card-title">Next 7 Days Forecast</p>'
        '<span class="ww-forecast-pill">7 Days</span>'
        '</div>'
        f'<div class="ww-forecast-main-val">{seven_day_total_kwh:,.1f} kWh</div>'
        '</div>'
        '<div>'
        '<div class="ww-forecast-sub-row">'
        '<span class="ww-forecast-sub-label">Estimated Cost</span>'
        f'<span class="ww-forecast-sub-val">₹{seven_day_total_cost:,.0f}</span>'
        '</div>'
        '<div class="ww-forecast-sub-row">'
        '<span class="ww-forecast-sub-label">Forecast Period</span>'
        f'<span class="ww-forecast-sub-val">{seven_day_range}</span>'
        '</div>'
        '</div>'
        '</div>'
        # Card 2: Next Month Forecast
        '<div class="ww-forecast-card">'
        '<div>'
        '<div class="ww-forecast-card-head">'
        '<p class="ww-forecast-card-title">Next Month Forecast</p>'
        f'<span class="ww-forecast-pill">{next_month_period}</span>'
        '</div>'
        f'<div class="ww-forecast-main-val">{next_month_kwh:,.1f} kWh</div>'
        '</div>'
        '<div>'
        '<div class="ww-forecast-sub-row">'
        '<span class="ww-forecast-sub-label">Estimated Cost</span>'
        f'<span class="ww-forecast-sub-val">₹{next_month_cost:,.0f}</span>'
        '</div>'
        '<div class="ww-forecast-sub-row">'
        '<span class="ww-forecast-sub-label">Forecast Period</span>'
        f'<span class="ww-forecast-sub-val">{next_month_period}</span>'
        '</div>'
        '</div>'
        '</div>'
        # Card 3: Forecast Summary
        '<div class="ww-forecast-card">'
        '<div>'
        '<div class="ww-forecast-card-head">'
        '<p class="ww-forecast-card-title">Forecast Summary</p>'
        f'<span class="ww-forecast-pill ready">{forecast_status}</span>'
        '</div>'
        f'<div class="ww-forecast-main-val">{next_month_kwh:,.1f} kWh</div>'
        '</div>'
        '<div>'
        '<div class="ww-forecast-sub-row">'
        '<span class="ww-forecast-sub-label">Historical Records</span>'
        f'<span class="ww-forecast-sub-val">{n} records</span>'
        '</div>'
        f'{accuracy_row_html}'
        '</div>'
        '</div>'
        '</div>'
    )
    st.markdown(cards_html, unsafe_allow_html=True)

    # ── Simple Historical vs Forecasted Bar Chart & Daily Forecast Table ─────
    col_chart, col_table = st.columns([3, 2])

    with col_chart:
        st.subheader("Historical vs. Forecasted Usage")
        monthly_hist = results.get("history_monthly_df", pd.DataFrame())

        if not monthly_hist.empty:
            recent_hist = monthly_hist.tail(8).copy()
            x_labels = list(recent_hist["month_label"]) + [next_month_period]
            y_values = list(recent_hist["total_kwh"]) + [round(next_month_kwh, 1)]
            bar_colors = [colors["primary"]] * len(recent_hist) + [colors["secondary"]]

            fig = go.Figure(
                go.Bar(
                    x=x_labels,
                    y=y_values,
                    marker_color=bar_colors,
                    text=[f"{v:,.0f} kWh" for v in y_values],
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate="<b>%{x}</b><br>Usage: %{y:,.1f} kWh<extra></extra>",
                )
            )
            apply_plotly_layout(
                fig,
                height=340,
                showlegend=False,
                xaxis_title="Period",
                yaxis_title="Consumption (kWh)",
            )
            fig.update_xaxes(showgrid=False)
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("Monthly history is not available for charting.")

    with col_table:
        st.subheader("Next 7 Days Breakdown")
        daily_table = pd.DataFrame(
            {
                "Date": pd.to_datetime(seven_day_df["date"]).dt.strftime("%a, %d %b %Y"),
                "Predicted Consumption": seven_day_df["predicted_kwh"].map(lambda v: f"{v:,.1f} kWh"),
                "Estimated Cost": seven_day_df["estimated_cost"].map(lambda c: f"₹{c:,.0f}"),
            }
        )
        st.dataframe(daily_table, width="stretch", hide_index=True)
