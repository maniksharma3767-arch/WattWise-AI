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
    # ── Scoped Dashboard Responsive & Contrast CSS ────────────────────────────
    st.markdown("""
    <style>
        .dashboard-header {
            background: linear-gradient(135deg, #0d381e 0%, #155730 50%, #2e8b57 100%);
            border: 1px solid rgba(74, 222, 128, 0.3);
            border-radius: var(--card-radius);
            padding: 1.15rem 1.6rem;
            margin-bottom: 1.4rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.85rem;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
        }
        .header-main {
            display: flex;
            align-items: center;
            gap: 0.9rem;
            flex-wrap: wrap;
        }
        .header-icon-wrap {
            font-size: 2.1rem;
            line-height: 1;
            background: rgba(255, 255, 255, 0.15);
            padding: 0.45rem;
            border-radius: 10px;
        }
        .header-title {
            color: #ffffff !important;
            font-size: clamp(1.35rem, 2.2vw, 1.95rem) !important;
            font-weight: 700 !important;
            margin: 0 !important;
            letter-spacing: -0.4px;
            line-height: 1.2 !important;
        }
        .header-subtitle {
            color: #d1fae5 !important;
            font-size: clamp(0.8rem, 1.1vw, 0.92rem) !important;
            margin: 0.2rem 0 0 !important;
        }
        .header-badge {
            background: rgba(255, 255, 255, 0.12);
            border: 1px solid rgba(255, 255, 255, 0.22);
            color: #ffffff;
            font-size: 0.8rem;
            font-weight: 600;
            padding: 0.35rem 0.85rem;
            border-radius: 20px;
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
        }
        .live-pulse {
            width: 8px;
            height: 8px;
            background-color: #4ade80;
            border-radius: 50%;
            box-shadow: 0 0 8px #4ade80;
            display: inline-block;
            animation: pulse-dot 2s infinite ease-in-out;
        }
        @keyframes pulse-dot {
            0%, 100% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.5; transform: scale(0.85); }
        }

        .alerts-container {
            display: flex;
            flex-direction: column;
            gap: 0.65rem;
            margin-bottom: 0.5rem;
        }
        .alert-card {
            border-radius: 10px;
            padding: 0.85rem 1rem;
            border: 1px solid var(--border-subtle);
            background: var(--bg-surface);
            box-shadow: var(--card-shadow);
            transition: transform 0.2s ease, border-color 0.2s ease;
        }
        .alert-card:hover {
            transform: translateY(-1px);
            border-color: var(--border-medium);
        }
        .alert-card.warning {
            background: rgba(234, 179, 8, 0.08);
            border-color: rgba(234, 179, 8, 0.35);
        }
        .alert-card.success {
            background: rgba(34, 197, 94, 0.08);
            border-color: rgba(34, 197, 94, 0.3);
        }
        .alert-head {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.35rem;
            font-size: 0.82rem;
        }
        .alert-tag {
            font-weight: 700;
            display: inline-flex;
            align-items: center;
            gap: 0.3rem;
        }
        .alert-card.warning .alert-tag { color: #facc15; }
        .alert-card.success .alert-tag { color: #4ade80; }
        @media (prefers-color-scheme: light) {
            .alert-card.warning .alert-tag { color: #b45309; }
            .alert-card.success .alert-tag { color: #15803d; }
        }
        .alert-date {
            color: var(--text-muted);
            font-size: 0.78rem;
        }
        .alert-desc {
            color: var(--text-primary);
            font-size: 0.88rem;
            margin: 0;
            line-height: 1.4;
        }
        .alert-desc strong {
            color: var(--accent-green-light);
        }
        @media (prefers-color-scheme: light) {
            .alert-desc strong {
                color: #166534;
            }
        }

        .quick-stats-panel {
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: 10px;
            padding: 0.75rem 1rem;
            box-shadow: var(--card-shadow);
            margin-top: 0.4rem;
        }
        .stat-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.45rem 0;
            border-bottom: 1px solid var(--border-subtle);
            font-size: 0.86rem;
        }
        .stat-row:last-child {
            border-bottom: none;
        }
        .stat-row-label {
            color: var(--text-secondary);
            font-weight: 500;
            display: flex;
            align-items: center;
            gap: 0.4rem;
        }
        .stat-row-value {
            color: var(--text-primary);
            font-weight: 700;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }
    </style>
    """, unsafe_allow_html=True)

    # ── Header ────────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="dashboard-header">
        <div class="header-main">
            <div class="header-icon-wrap">⚡</div>
            <div class="header-titles">
                <h1 class="header-title">WattWise Dashboard</h1>
                <p class="header-subtitle">AI-Based Electricity Consumption Analyzer — Real-Time Overview</p>
            </div>
        </div>
        <div class="header-badge">
            <span class="live-pulse"></span> System Active
        </div>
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

    # ── Row 1: Core KPI Cards (Responsive Multi-Line Flex/Grid) ────────────────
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

    # ── Row 2: Charts Grid (Left) & Side Panel Components (Right) ──────────────
    col_charts, col_side = st.columns([7, 5])

    # ══════════════════════════════════════════════════════════════════════════
    # Left Column: Charts Grid (Consumption Trend + Monthly Consumption)
    # ══════════════════════════════════════════════════════════════════════════
    with col_charts:
        # Chart 1: Consumption Trend
        st.subheader("📈 Consumption Trend")
        fig = go.Figure()

        # Actual consumption trace
        fig.add_trace(go.Scatter(
            x=df["date"], y=df["kwh"],
            mode="lines+markers",
            name="Actual (kWh)",
            line=dict(color="#2e8b57", width=2.5),
            marker=dict(size=7, color="#2e8b57"),
            hovertemplate="<b>%{x|%d %b %Y}</b><br>%{y:.1f} kWh<extra></extra>"
        ))

        # Predicted overlay trace
        if pred_result["status"] == "ok" and not pred_result["history_df"].empty:
            hist = pred_result["history_df"]
            if "predicted_kwh" in hist.columns:
                fig.add_trace(go.Scatter(
                    x=hist["date"], y=hist["predicted_kwh"],
                    mode="lines",
                    name="Model Fit",
                    line=dict(color="#f4a261", width=2, dash="dot"),
                    hovertemplate="<b>Model: %{y:.1f} kWh</b><extra></extra>"
                ))

        # Anomaly markers
        anomalies = anomaly_result.get("anomalies", pd.DataFrame())
        if not anomalies.empty:
            fig.add_trace(go.Scatter(
                x=anomalies["date"], y=anomalies["kwh"],
                mode="markers",
                name="⚠️ Unusual",
                marker=dict(color="#ef4444", size=11, symbol="x"),
                hovertemplate="<b>⚠️ Unusual: %{y:.1f} kWh</b><extra></extra>"
            ))

        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            height=340,
            margin=dict(l=10, r=20, t=25, b=40),
            xaxis=dict(
                title=dict(text="Date", font=dict(size=12, weight="bold")),
                showgrid=True,
                gridcolor="rgba(128, 128, 128, 0.2)",
                tickfont=dict(size=11),
            ),
            yaxis=dict(
                title=dict(text="kWh", font=dict(size=12, weight="bold")),
                showgrid=True,
                gridcolor="rgba(128, 128, 128, 0.2)",
                tickfont=dict(size=11),
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
                font=dict(size=11)
            ),
            hovermode="x unified",
        )
        st.plotly_chart(fig, use_container_width=True)

        # Chart 2: Monthly Consumption
        st.subheader("📅 Monthly Consumption")
        monthly = db.get_monthly_summary()
        if not monthly.empty:
            fig2 = go.Figure(go.Bar(
                x=monthly["month"],
                y=monthly["total_kwh"],
                marker_color="#2e8b57",
                hovertemplate="<b>%{x}</b><br>%{y:.1f} kWh<br>₹%{customdata:.0f}<extra></extra>",
                customdata=monthly["estimated_bill"],
                text=monthly["total_kwh"].round(0).astype(int).astype(str) + " kWh",
                textposition="outside",
                textfont=dict(size=11, weight="bold"),
                cliponaxis=False,
            ))
            fig2.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                height=300,
                margin=dict(l=10, r=20, t=20, b=55),
                xaxis=dict(
                    title=dict(text="Month", font=dict(size=12, weight="bold")),
                    tickangle=-45,
                    showgrid=False,
                    tickfont=dict(size=11),
                ),
                yaxis=dict(
                    title=dict(text="kWh", font=dict(size=12, weight="bold")),
                    showgrid=True,
                    gridcolor="rgba(128, 128, 128, 0.2)",
                    tickfont=dict(size=11),
                ),
                showlegend=False,
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No monthly data available yet.")

    # ══════════════════════════════════════════════════════════════════════════
    # Right Column: Side Panel Components (Alerts + Category + Quick Stats)
    # ══════════════════════════════════════════════════════════════════════════
    with col_side:
        # Side Component 1: Alerts Card
        st.subheader("🚨 Consumption Alerts")
        if not anomalies.empty:
            alerts_html = '<div class="alerts-container">'
            for _, row in anomalies.iterrows():
                alerts_html += f"""
                <div class="alert-card warning">
                    <div class="alert-head">
                        <span class="alert-tag">⚠️ UNUSUAL USAGE</span>
                        <span class="alert-date">{pd.to_datetime(row['date']).strftime('%d %b %Y')}</span>
                    </div>
                    <p class="alert-desc">
                        Recorded <strong>{row['kwh']:.1f} kWh</strong> ({row['deviation_pct']:.0f}% above 5-period rolling average).
                    </p>
                </div>
                """
            alerts_html += '</div>'
            st.markdown(alerts_html, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="alerts-container">
                <div class="alert-card success">
                    <div class="alert-head">
                        <span class="alert-tag">✅ CONSUMPTION NORMAL</span>
                        <span class="alert-date">Current Cycle</span>
                    </div>
                    <p class="alert-desc">
                        No unusual electricity consumption spikes detected.
                    </p>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Side Component 2: Category Breakdown Donut Chart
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
                    hole=0.55,
                )
                fig3.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    height=270,
                    margin=dict(l=10, r=10, t=10, b=25),
                    showlegend=True,
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=-0.22,
                        xanchor="center",
                        x=0.5,
                        font=dict(size=11)
                    ),
                )
                fig3.update_traces(
                    textposition="inside",
                    textinfo="percent",
                    hovertemplate="<b>%{label}</b><br>%{value:.1f} kWh (%{percent})<extra></extra>",
                )
                st.plotly_chart(fig3, use_container_width=True)
            else:
                st.info("No category data available.")
        else:
            st.info("No category data available.")

        # Side Component 3: Quick Stats Data Table
        st.subheader("📋 Quick Stats")
        stats_html = f"""
        <div class="quick-stats-panel">
            <div class="stat-row">
                <span class="stat-row-label">📁 Records Logged</span>
                <span class="stat-row-value">{kpi['record_count']}</span>
            </div>
            <div class="stat-row">
                <span class="stat-row-label">🗓️ Months Tracked</span>
                <span class="stat-row-value">{kpi['months_covered']}</span>
            </div>
            <div class="stat-row">
                <span class="stat-row-label">⚡ Avg Monthly Usage</span>
                <span class="stat-row-value">{kpi['avg_monthly_kwh']:.1f} kWh</span>
            </div>
            <div class="stat-row">
                <span class="stat-row-label">🔺 Highest Record</span>
                <span class="stat-row-value">{df['kwh'].max():.1f} kWh</span>
            </div>
            <div class="stat-row">
                <span class="stat-row-label">🔻 Lowest Record</span>
                <span class="stat-row-value">{df['kwh'].min():.1f} kWh</span>
            </div>
        </div>
        """
        st.markdown(stats_html, unsafe_allow_html=True)

    # ── Row 3: Appliance Breakdown (Full Viewport Width) ──────────────────────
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
            textfont=dict(size=12, weight="bold"),
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>%{x:.1f} kWh/month<extra></extra>",
        ))
        fig4.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            height=360,
            margin=dict(l=10, r=130, t=15, b=45),
            xaxis=dict(
                title=dict(
                    text="Monthly kWh",
                    font=dict(size=13, weight="bold")
                ),
                tickfont=dict(size=11, weight="bold"),
                showgrid=True,
                gridcolor="rgba(128, 128, 128, 0.22)",
                zeroline=True,
                zerolinecolor="rgba(128, 128, 128, 0.35)",
            ),
            yaxis=dict(
                autorange="reversed",
                tickfont=dict(size=12, weight="bold"),
                showgrid=False,
            ),
        )
        st.plotly_chart(fig4, use_container_width=True)
