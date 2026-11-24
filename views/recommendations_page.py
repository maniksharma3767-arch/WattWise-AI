"""
views/recommendations_page.py — WattWise Energy Optimization & Recommendation Page
Rule-based intelligence engine analyzing household meter trends, appliance loads,
anomaly events, and user tariff to generate transparent, formula-driven savings plans.
"""

from __future__ import annotations

import streamlit as st
import plotly.express as px
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from recommendations import generate_recommendations
from anomaly_detector import detect_anomalies
from ui.components import page_header
from ui.theme import apply_plotly_layout

PRIORITY_COLORS = {
    "High": "#C53955",
    "Medium": "#C47810",
    "Low": "#0F9E9A",
}


def render_recommendations():
    page_header(
        "💡",
        "Energy Optimization Engine",
        "Data-driven, formula-backed energy conservation strategies and financial savings calculator.",
        badge="Rule-Based Intelligence",
    )

    st.info(
        "**Transparent Methodology:** Recommendations are **dynamically generated** by auditing your real "
        "consumption records, high-draw appliances, and detected anomaly events. Every projected saving "
        "includes its explicit mathematical formula and stated assumptions."
    )

    # Load records
    consumption_df = db.get_all_consumption()
    appliance_df = db.get_all_appliances()

    tariff = 6.50
    if not consumption_df.empty:
        tariff = float(consumption_df["tariff"].mean())

    # Detect anomalies to feed into recommendation rules
    anomalies_df = None
    if not consumption_df.empty and len(consumption_df) >= 3:
        anom_res = detect_anomalies(consumption_df)
        if anom_res["status"] == "ok":
            anomalies_df = anom_res["anomalies"]

    # Generate recommendations
    recs = generate_recommendations(
        consumption_df=consumption_df if not consumption_df.empty else None,
        appliance_df=appliance_df if not appliance_df.empty else None,
        tariff=tariff,
        anomalies_df=anomalies_df,
    )

    if not recs:
        st.success("✓ Your consumption patterns are highly optimized! No corrective recommendations required.")
        return

    # ── Summary Metrics Bar ──────────────────────────────────────────────────
    high_count = sum(1 for r in recs if r["priority"] == "High")
    med_count = sum(1 for r in recs if r["priority"] == "Medium")
    low_count = sum(1 for r in recs if r["priority"] == "Low")
    total_monthly_saving_inr = sum(r["monthly_savings_inr"] for r in recs)
    total_annual_saving_inr = sum(r["annual_savings_inr"] for r in recs)
    total_kwh_saving = sum(r["units_saved"] for r in recs)

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Actionable Strategies", len(recs))
    c2.metric("High Priority", high_count)
    c3.metric("Medium Priority", med_count)
    c4.metric("Potential Monthly Saving", f"₹{total_monthly_saving_inr:,.0f}/mo")
    c5.metric("Potential Annual Saving", f"₹{total_annual_saving_inr:,.0f}/yr", delta=f"{total_kwh_saving:,.0f} kWh/mo", delta_color="normal")

    st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)

    # ── Filter and Priority Selector ─────────────────────────────────────────
    col_f1, col_f2 = st.columns([3, 2])
    with col_f1:
        selected_priorities = st.multiselect(
            "Filter by Priority",
            options=["High", "Medium", "Low"],
            default=["High", "Medium", "Low"],
        )
    with col_f2:
        sort_by = st.selectbox(
            "Sort Strategies By",
            ["Priority (High → Low)", "Monthly Savings (Highest first)", "Units Saved (kWh first)"],
        )

    filtered_recs = [r for r in recs if r["priority"] in selected_priorities]

    if "Monthly Savings" in sort_by:
        filtered_recs.sort(key=lambda x: -x["monthly_savings_inr"])
    elif "Units Saved" in sort_by:
        filtered_recs.sort(key=lambda x: -x["units_saved"])
    else:
        p_order = {"High": 0, "Medium": 1, "Low": 2}
        filtered_recs.sort(key=lambda x: (p_order.get(x["priority"], 3), -x["monthly_savings_inr"]))

    if not filtered_recs:
        st.info("No strategies match the selected priority filter.")
        return

    # ── Recommendation Cards with Full Mathematical Transparency ────────────
    st.subheader(f"Recommended Strategies ({len(filtered_recs)} Available)")

    for i, r in enumerate(filtered_recs):
        priority = r["priority"]
        p_color = PRIORITY_COLORS.get(priority, "#888")

        with st.container():
            st.markdown(
                f"""
                <div style="border-left: 5px solid {p_color}; padding: 1rem 1.2rem; margin-bottom: 1.2rem;
                            background: rgba(255, 255, 255, 0.04); border-radius: 8px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.4rem;">
                        <h4 style="margin: 0; font-size: 1.05rem;">{r['title']}</h4>
                        <span style="background: {p_color}; color: #fff; padding: 0.2rem 0.6rem; border-radius: 999px;
                                     font-size: 0.72rem; font-weight: 700;">{priority} Priority</span>
                    </div>
                    <p style="margin: 0.3rem 0 0.8rem; font-size: 0.9rem; line-height: 1.5;">{r['description']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Savings metrics cards
            s1, s2, s3, s4 = st.columns(4)
            s1.metric("Current Consumption", f"{r['current_kwh']:.1f} kWh")
            s2.metric("Target Consumption", f"{r['suggested_kwh']:.1f} kWh")
            s3.metric("Estimated Units Saved", f"{r['units_saved']:.1f} kWh/mo")
            s4.metric("Financial Savings", f"₹{r['monthly_savings_inr']:,.0f}/mo", help=f"₹{r['annual_savings_inr']:,.0f} per year")

            # Mathematical Formula & Assumptions Expander
            with st.expander(f"📐 View Calculation Formula & Assumptions for: {r['title']}", expanded=False):
                st.markdown(f"**Mathematical Formula:** `{r['formula']}`")
                st.markdown(f"**Stated Assumptions:** *{r['assumption']}*")
                st.markdown(f"**Triggering Data Basis:** `{r['basis']}`")

            st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

    # ── Priority Distribution Visual ─────────────────────────────────────────
    st.markdown("---")
    st.subheader("Strategy Distribution by Priority")
    p_df = pd.DataFrame([
        {"Priority": "High", "Count": high_count, "Monthly Savings (₹)": sum(r["monthly_savings_inr"] for r in recs if r["priority"] == "High")},
        {"Priority": "Medium", "Count": med_count, "Monthly Savings (₹)": sum(r["monthly_savings_inr"] for r in recs if r["priority"] == "Medium")},
        {"Priority": "Low", "Count": low_count, "Monthly Savings (₹)": sum(r["monthly_savings_inr"] for r in recs if r["priority"] == "Low")},
    ])
    fig_p = px.bar(
        p_df,
        x="Priority",
        y="Monthly Savings (₹)",
        color="Priority",
        color_discrete_map=PRIORITY_COLORS,
        text="Monthly Savings (₹)",
    )
    apply_plotly_layout(fig_p, height=260, showlegend=False)
    fig_p.update_traces(texttemplate="₹%{y:,.0f}/mo", textposition="outside")
    st.plotly_chart(fig_p, width="stretch")
