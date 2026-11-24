"""
views/analytics_page.py — WattWise Comprehensive Consumption Analytics
Calculates dynamic statistics, MoM trends, seasonal patterns, and interactive Plotly visualizations.
"""

from __future__ import annotations

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from data_processor import compute_advanced_analytics
from ui.components import page_header
from ui.theme import apply_plotly_layout, chart_palette


def render_analytics():
    page_header(
        "📈",
        "Consumption Analytics",
        "Comprehensive statistical and time-series analysis powered by Pandas and NumPy.",
        badge="Pandas & NumPy Engine",
    )
    colors = chart_palette()

    df = db.get_all_consumption()

    if df.empty:
        st.info("No consumption data available. Please add records or load sample data from **Reports & Data**.")
        return

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    df["year"] = df["date"].dt.year
    df["month_str"] = df["date"].dt.strftime("%b %Y")

    # ── Interactive Filter Bar ───────────────────────────────────────────────
    with st.expander("🔍 Filter Analytics Data", expanded=True):
        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            all_years = sorted(df["year"].unique())
            selected_years = st.multiselect("Filter by Year", options=all_years, default=all_years)
        with col_f2:
            all_cats = sorted(df["category"].unique())
            selected_cats = st.multiselect("Filter by Category", options=all_cats, default=all_cats)
        with col_f3:
            min_date = df["date"].min().date()
            max_date = df["date"].max().date()
            if min_date != max_date:
                date_range = st.date_input("Date Range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
            else:
                date_range = (min_date, max_date)

    # Apply filters
    filtered_df = df[df["year"].isin(selected_years) & df["category"].isin(selected_cats)]
    if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
        start_d, end_d = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
        filtered_df = filtered_df[(filtered_df["date"] >= start_d) & (filtered_df["date"] <= end_d)]

    if filtered_df.empty:
        st.warning("No records match the selected filter criteria. Please adjust your filters.")
        return

    # Compute advanced analytics
    analytics = compute_advanced_analytics(filtered_df)
    summary = analytics["summary"]
    mom_df = analytics["mom_df"]
    seasonal_df = analytics["seasonal_df"]
    category_df = analytics["category_df"]
    trend_df = analytics["trend_df"]
    peak_periods = analytics["peak_periods"]

    # ── Row 1: Key Statistical KPIs ──────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Consumption", f"{summary['total_kwh']:,.1f} kWh")
    c2.metric("Avg Daily Usage", f"{summary['avg_daily_kwh']:,.1f} kWh/day")
    c3.metric("Avg Monthly Usage", f"{summary['avg_monthly_kwh']:,.1f} kWh/mo")
    c4.metric("Std Deviation (σ)", f"{summary['std_kwh']:,.1f} kWh")

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Peak Consumption", f"{summary['max_kwh']:,.1f} kWh", help=f"Recorded on {summary['max_date']}")
    c6.metric("Lowest Consumption", f"{summary['min_kwh']:,.1f} kWh", help=f"Recorded on {summary['min_date']}")
    c7.metric("Median Consumption", f"{summary['median_kwh']:,.1f} kWh")
    c8.metric("Records Filtered", f"{summary['record_count']} of {len(df)}")

    st.markdown("<div style='height: 0.8rem;'></div>", unsafe_allow_html=True)

    # ── Row 2: Daily Line Chart & Historical Moving Averages ───────────────────
    st.subheader("Historical Consumption Trend & Moving Averages")
    fig_trend = go.Figure()

    # Actual points and line
    fig_trend.add_trace(go.Scatter(
        x=trend_df["date"], y=trend_df["kwh"],
        mode="lines+markers",
        name="Actual (kWh)",
        line=dict(color=colors["primary"], width=2.5),
        marker=dict(size=7),
        hovertemplate="<b>%{x|%d %b %Y}</b><br>Actual: %{y:.1f} kWh<extra></extra>",
    ))

    # 3-period moving average
    fig_trend.add_trace(go.Scatter(
        x=trend_df["date"], y=trend_df["rolling_3"],
        mode="lines",
        name="3-Period Moving Avg",
        line=dict(color=colors["secondary"], width=2, dash="dash"),
        hovertemplate="3-Period MA: %{y:.1f} kWh<extra></extra>",
    ))

    # 7-period moving average
    if len(trend_df) >= 7:
        fig_trend.add_trace(go.Scatter(
            x=trend_df["date"], y=trend_df["rolling_7"],
            mode="lines",
            name="7-Period Moving Avg",
            line=dict(color=colors["accent"], width=1.8, dash="dot"),
            hovertemplate="7-Period MA: %{y:.1f} kWh<extra></extra>",
        ))

    apply_plotly_layout(
        fig_trend,
        height=380,
        xaxis_title="Date",
        yaxis_title="Electricity Consumption (kWh)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        hovermode="x unified",
    )
    st.plotly_chart(fig_trend, width="stretch")

    # ── Row 3: Monthly Consumption Bar Chart & MoM Analysis ────────────────────
    col_mom_bar, col_mom_waterfall = st.columns(2)

    with col_mom_bar:
        st.subheader("Monthly Consumption (kWh)")
        if not mom_df.empty:
            fig_mon = go.Figure(go.Bar(
                x=mom_df["month_name"],
                y=mom_df["total_kwh"],
                marker_color=colors["primary"],
                text=mom_df["total_kwh"].round(1),
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Total: %{y:.1f} kWh<br>Bill: ₹%{customdata:,.0f}<extra></extra>",
                customdata=mom_df["total_bill"],
            ))
            apply_plotly_layout(fig_mon, height=320, xaxis_title="Month", yaxis_title="Total kWh")
            fig_mon.update_xaxes(tickangle=-30)
            st.plotly_chart(fig_mon, width="stretch")

    with col_mom_waterfall:
        st.subheader("Month-over-Month (% Change)")
        if not mom_df.empty and len(mom_df) > 1:
            mom_filtered = mom_df.iloc[1:].copy()
            bar_colors = [
                colors["danger"] if pct > 0 else colors["success"]
                for pct in mom_filtered["mom_pct_change"]
            ]
            fig_pct = go.Figure(go.Bar(
                x=mom_filtered["month_name"],
                y=mom_filtered["mom_pct_change"],
                marker_color=bar_colors,
                text=[f"{p:+.1f}%" for p in mom_filtered["mom_pct_change"]],
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>MoM Change: %{y:+.1f}%<extra></extra>",
            ))
            fig_pct.add_hline(y=0, line_dash="solid", line_color="rgba(150,150,150,0.5)")
            apply_plotly_layout(fig_pct, height=320, xaxis_title="Month", yaxis_title="% Increase / Decrease")
            fig_pct.update_xaxes(tickangle=-30)
            st.plotly_chart(fig_pct, width="stretch")

    # ── Row 4: Seasonal Breakdown & Consumption Distribution ───────────────────
    col_season, col_dist = st.columns(2)

    with col_season:
        st.subheader("Seasonal Consumption Distribution")
        if not seasonal_df.empty:
            fig_season = px.pie(
                seasonal_df,
                names="season",
                values="total_kwh",
                color_discrete_sequence=[colors["primary"], colors["secondary"], colors["accent"], colors["info"]],
                hole=0.4,
            )
            apply_plotly_layout(fig_season, height=300, margin=dict(l=10, r=10, t=20, b=20))
            fig_season.update_traces(textposition="inside", textinfo="percent+label")
            st.plotly_chart(fig_season, width="stretch")

    with col_dist:
        st.subheader("Consumption Value Distribution")
        fig_dist = go.Figure()
        fig_dist.add_trace(go.Histogram(
            x=filtered_df["kwh"],
            nbinsx=12,
            marker_color=colors["info"],
            opacity=0.8,
            name="Distribution",
            hovertemplate="Range: %{x} kWh<br>Count: %{y}<extra></extra>",
        ))
        apply_plotly_layout(fig_dist, height=300, xaxis_title="kWh Bins", yaxis_title="Frequency")
        st.plotly_chart(fig_dist, width="stretch")

    # ── Row 5: Peak Consumption Audit Table ───────────────────────────────────
    st.subheader("Peak Consumption Records (Top 5 Periods)")
    if not peak_periods.empty:
        display_peaks = peak_periods.copy()
        display_peaks["date"] = pd.to_datetime(display_peaks["date"]).dt.strftime("%d %b %Y")
        display_peaks["estimated_bill"] = (display_peaks["kwh"] * display_peaks["tariff"]).round(2)
        display_peaks["deviation"] = display_peaks["deviation_from_median_pct"].apply(lambda v: f"+{v:.1f}%" if v > 0 else f"{v:.1f}%")
        st.dataframe(
            display_peaks[["date", "kwh", "tariff", "estimated_bill", "deviation", "category", "notes"]].rename(columns={
                "date": "Date", "kwh": "kWh", "tariff": "₹/kWh", "estimated_bill": "Estimated Bill (₹)",
                "deviation": "vs Median", "category": "Category", "notes": "Notes"
            }),
            width="stretch",
            hide_index=True,
        )
