"""
views/dashboard.py — WattWise Main Dashboard
Displays KPI cards, consumption trend, monthly analysis, alerts, category breakdown,
quick stats, and appliance energy overview with full multi-mode visibility.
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
from ui.components import empty_state, page_header
from ui.theme import apply_plotly_layout, chart_palette


def _kpi_card(label: str, value: str, delta: str = "", delta_color: str = "normal",
               icon: str = "") -> None:
    """Render a styled KPI metric using st.metric."""
    display_label = f"{icon} {label}".strip() if icon else label
    st.metric(label=display_label, value=value,
               delta=delta if delta else None,
               delta_color=delta_color)


def render_dashboard():
    page_header(
        "zap",
        "WattWise Dashboard",
        "Overview of your electricity usage and estimated costs.",
        badge="Live",
        badge_live=True,
    )
    colors = chart_palette()

    # ── Load data ──────────────────────────────────────────────────────────────
    df = db.get_all_consumption()
    appliance_df = db.get_all_appliances()

    if df.empty:
        st.info(
            "**No consumption data found.** "
            "Go to **Add Consumption Data** to enter records, "
            "or use **Reports & Data → Load Sample Data** for an instant demo."
        )
        return

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")

    # ── KPI Computation ────────────────────────────────────────────────────────
    kpi = compute_kpi(df)
    pct_change = compute_period_change(df)
    pred_result = get_prediction(df)
    anomaly_result = detect_anomalies(df)

    # ── Row 1: Core KPI Cards ──────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        _kpi_card(
            "Total Consumption",
            f"{kpi['total_kwh']:,.1f} kWh"
        )
    with c2:
        _kpi_card(
            "Estimated Bill",
            f"₹{kpi['total_bill']:,.0f}"
        )
    with c3:
        delta_str = f"{pct_change:+.1f}% vs prev month" if pct_change != 0 else ""
        delta_color = "inverse" if pct_change > 0 else "normal"
        _kpi_card(
            "Avg per Record",
            f"{kpi['avg_daily_kwh']:,.1f} kWh",
            delta=delta_str,
            delta_color=delta_color
        )
    with c4:
        if pred_result["status"] == "ok" and pred_result["predicted_kwh"] is not None:
            _kpi_card(
                f"Predicted ({pred_result['next_period']})",
                f"{pred_result['predicted_kwh']:,.1f} kWh"
            )
        else:
            _kpi_card("Next Month Forecast", "Needs More Data")

    st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

    # ── Row 2: Charts (Left) & Side Panel (Right) ──────────────────────────────
    col_charts, col_side = st.columns([7, 5])

    with col_charts:
        # Chart 1: Consumption Trend
        st.subheader("Consumption Trend")
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=df["date"], y=df["kwh"],
            mode="lines+markers",
            name="Actual (kWh)",
            line=dict(color=colors["primary"], width=2.5),
            marker=dict(size=7, color=colors["primary"]),
            hovertemplate="<b>%{x|%d %b %Y}</b><br>%{y:.1f} kWh<extra></extra>"
        ))

        if pred_result["status"] == "ok" and not pred_result["history_df"].empty:
            hist = pred_result["history_df"]
            if "predicted_kwh" in hist.columns:
                fig.add_trace(go.Scatter(
                    x=hist["date"], y=hist["predicted_kwh"],
                    mode="lines",
                    name="Projected Trend",
                    line=dict(color=colors["accent"], width=2, dash="dot"),
                    hovertemplate="<b>Projected: %{y:.1f} kWh</b><extra></extra>"
                ))

        anomalies = anomaly_result.get("anomalies", pd.DataFrame())
        if not anomalies.empty:
            fig.add_trace(go.Scatter(
                x=anomalies["date"], y=anomalies["kwh"],
                mode="markers",
                name="Unusual",
                marker=dict(color=colors["danger"], size=11, symbol="x"),
                hovertemplate="<b>Unusual: %{y:.1f} kWh</b><extra></extra>"
            ))

        apply_plotly_layout(
            fig,
            height=340,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            hovermode="x unified",
            xaxis_title="Date",
            yaxis_title="kWh",
        )
        st.plotly_chart(fig, width="stretch")

        # Chart 2: Monthly Consumption
        st.subheader("Monthly Consumption")
        monthly = db.get_monthly_summary()
        if not monthly.empty:
            fig2 = go.Figure(go.Bar(
                x=monthly["month"],
                y=monthly["total_kwh"],
                marker_color=colors["primary"],
                hovertemplate="<b>%{x}</b><br>%{y:.1f} kWh<br>₹%{customdata:.0f}<extra></extra>",
                customdata=monthly["estimated_bill"],
                text=monthly["total_kwh"].round(0).astype(int).astype(str) + " kWh",
                textposition="outside",
                textfont=dict(size=11, weight="bold"),
                cliponaxis=False,
            ))
            apply_plotly_layout(
                fig2,
                height=300,
                showlegend=False,
                xaxis_title="Month",
                yaxis_title="kWh",
            )
            fig2.update_xaxes(tickangle=-45, showgrid=False)
            st.plotly_chart(fig2, width="stretch")
        else:
            st.info("No monthly data available yet.")

    with col_side:
        # Side Component 1: Alerts
        st.subheader("Consumption Alerts")
        if not anomalies.empty:
            alerts_items = []
            for _, row in anomalies.iterrows():
                dev_pct = float(row.get("deviation_pct", 0.0))
                direction = "above" if dev_pct >= 0 else "below"
                alerts_items.append(
                    f'<div class="alert-card warning">'
                    f'<div class="alert-head">'
                    f'<span class="alert-tag">UNUSUAL USAGE</span>'
                    f'<span class="alert-date">{pd.to_datetime(row["date"]).strftime("%d %b %Y")}</span>'
                    f'</div>'
                    f'<p class="alert-desc">'
                    f'Recorded <strong>{row["kwh"]:.1f} kWh</strong> ({abs(dev_pct):.0f}% {direction} recent average).'
                    f'</p>'
                    f'</div>'
                )
            alerts_html = f'<div class="alerts-container">{"".join(alerts_items)}</div>'
            st.markdown(alerts_html, unsafe_allow_html=True)
        else:
            normal_html = (
                '<div class="alerts-container">'
                '<div class="alert-card success">'
                '<div class="alert-head">'
                '<span class="alert-tag">CONSUMPTION NORMAL</span>'
                '<span class="alert-date">Current Cycle</span>'
                '</div>'
                '<p class="alert-desc">No unusual electricity consumption spikes detected.</p>'
                '</div>'
                '</div>'
            )
            st.markdown(normal_html, unsafe_allow_html=True)

        # Side Component 2: Category Breakdown Donut
        st.subheader("Category Breakdown")
        if "category" in df.columns and df["category"].notna().any():
            cat_data = df.groupby("category")["kwh"].sum().reset_index()
            cat_data = cat_data[cat_data["kwh"] > 0]
            if not cat_data.empty:
                fig3 = px.pie(
                    cat_data,
                    names="category",
                    values="kwh",
                    color_discrete_sequence=["#635BFF", "#159F9B", "#7C73FF", "#C47810", "#4A90E2", "#A78BFA"],
                    hole=0.55,
                )
                apply_plotly_layout(
                    fig3,
                    height=270,
                    legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5),
                )
                fig3.update_traces(
                    textposition="inside",
                    textinfo="percent",
                    hovertemplate="<b>%{label}</b><br>%{value:.1f} kWh (%{percent})<extra></extra>",
                )
                st.plotly_chart(fig3, width="stretch")
            else:
                st.info("No category data available.")
        else:
            st.info("No category data available.")

        # Side Component 3: Quick Stats
        st.subheader("Quick Stats")
        stats_html = (
            f'<div class="quick-stats-panel">'
            f'<div class="stat-row">'
            f'<span class="stat-row-label">Records Logged</span>'
            f'<span class="stat-row-value">{kpi["record_count"]}</span>'
            f'</div>'
            f'<div class="stat-row">'
            f'<span class="stat-row-label">Months Tracked</span>'
            f'<span class="stat-row-value">{kpi["months_covered"]}</span>'
            f'</div>'
            f'<div class="stat-row">'
            f'<span class="stat-row-label">Avg Monthly Usage</span>'
            f'<span class="stat-row-value">{kpi["avg_monthly_kwh"]:.1f} kWh</span>'
            f'</div>'
            f'<div class="stat-row">'
            f'<span class="stat-row-label">Highest Record</span>'
            f'<span class="stat-row-value">{df["kwh"].max():.1f} kWh</span>'
            f'</div>'
            f'<div class="stat-row">'
            f'<span class="stat-row-label">Lowest Record</span>'
            f'<span class="stat-row-value">{df["kwh"].min():.1f} kWh</span>'
            f'</div>'
            f'</div>'
        )
        st.markdown(stats_html, unsafe_allow_html=True)

    # ── Row 3: Appliance Breakdown ─────────────────────────────────────────────
    if not appliance_df.empty:
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        st.subheader("Appliance Energy Overview")
        from bill_calculator import enrich_appliances_with_energy
        avg_tariff = df["tariff"].mean() if not df.empty else 6.5
        enriched = enrich_appliances_with_energy(appliance_df, tariff=avg_tariff)
        top_appliances = enriched.nlargest(10, "monthly_kwh")

        bar_colors = (
            px.colors.sample_colorscale("Purples", [i / max(len(top_appliances) - 1, 1) for i in range(len(top_appliances))])
            if len(top_appliances) > 1
            else [colors["primary"]]
        )

        fig4 = go.Figure(go.Bar(
            x=top_appliances["monthly_kwh"],
            y=top_appliances["name"],
            orientation="h",
            marker_color=bar_colors,
            text=top_appliances["monthly_kwh"].round(1).astype(str) + " kWh",
            textposition="outside",
            textfont=dict(size=12, weight="bold"),
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>%{x:.1f} kWh/month<extra></extra>",
        ))
        apply_plotly_layout(fig4, height=360, margin=dict(l=12, r=130, t=15, b=45), xaxis_title="Monthly kWh")
        fig4.update_yaxes(autorange="reversed", showgrid=False)
        st.plotly_chart(fig4, width="stretch")
