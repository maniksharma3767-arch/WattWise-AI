"""
views/appliance_analyzer.py — WattWise Appliance Energy Intelligence Page
Calculates individual and household appliance energy consumption, provides full CRUD
(Add, Edit, Delete), and features an interactive 'What-If' Efficiency Insight Simulator.
"""

from __future__ import annotations

import html
import os
import sys

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from bill_calculator import enrich_appliances_with_energy
from ui.components import page_header
from ui.theme import apply_plotly_layout, chart_palette


APPLIANCE_PRESETS = {
    "-- Custom --": (0, 0, 30),
    "Air Conditioner (1.5 Ton)": (1500, 8.0, 30),
    "Air Conditioner (1.0 Ton)": (1000, 8.0, 30),
    "Refrigerator (Double Door)": (180, 24.0, 30),
    "Refrigerator (Single Door)": (100, 24.0, 30),
    "Washing Machine": (800, 1.5, 20),
    "Water Heater (Geyser)": (2000, 1.0, 25),
    "Ceiling Fan": (75, 10.0, 30),
    "LED Lights (Set of 10)": (100, 6.0, 30),
    "LED TV (55\")": (120, 5.0, 30),
    "Induction Cooktop": (1800, 1.5, 30),
    "Microwave Oven": (1200, 0.5, 25),
    "Desktop PC + Monitor": (300, 4.0, 25),
    "Laptop Computer": (65, 6.0, 26),
    "Electric Iron": (1000, 0.5, 16),
    "Wi-Fi Router": (15, 24.0, 30),
    "Electric Kettle": (1500, 0.3, 30),
}

CATEGORIES = [
    "Cooling",
    "Kitchen",
    "Laundry",
    "Lighting",
    "Entertainment",
    "Electronics",
    "Water Heating",
    "General",
]


def _inject_appliance_ui_styles() -> None:
    """Apply readable typography, responsive wrapping tabs, and overflow-safe layout scoped to this page."""
    st.markdown(
        """
        <style>
        /* Prevent horizontal overflow across containers and columns */
        section[data-testid="stMain"],
        section[data-testid="stMain"] [data-testid="stMainBlockContainer"],
        section[data-testid="stMain"] [data-testid="stHorizontalBlock"],
        section[data-testid="stMain"] [data-testid="stColumn"] {
            max-width: 100% !important;
            min-width: 0 !important;
            box-sizing: border-box !important;
        }
        section[data-testid="stMain"] [data-testid="stMainBlockContainer"] {
            overflow-x: clip !important;
        }

        /* Page Header Typography (28-32px main heading, 16px subtitle) */
        section[data-testid="stMain"] .ww-page-header-titles h1 {
            font-size: clamp(1.72rem, 2.3vw, 1.98rem) !important;
            line-height: 1.2 !important;
        }
        section[data-testid="stMain"] .ww-page-header-titles p {
            font-size: 1rem !important;
            line-height: 1.55 !important;
        }

        /* Responsive, clearly visible Tabs (16-18px) */
        section[data-testid="stMain"] .stTabs [data-baseweb="tab-list"] {
            display: flex !important;
            flex-wrap: wrap !important;
            align-items: center !important;
            gap: 0.45rem 0.9rem !important;
            border-bottom: 2px solid var(--ww-border) !important;
            padding: 0.25rem 0 0.2rem !important;
            margin-bottom: 1rem !important;
            overflow: visible !important;
            max-width: 100% !important;
        }
        section[data-testid="stMain"] .stTabs [data-baseweb="tab"] {
            flex: 0 0 auto !important;
            height: auto !important;
            min-height: 46px !important;
            padding: 0.65rem 1.05rem !important;
            margin: 0 !important;
            border-radius: 10px 10px 0 0 !important;
            color: var(--ww-text-muted) !important;
            white-space: nowrap !important;
            overflow: visible !important;
        }
        section[data-testid="stMain"] .stTabs [data-baseweb="tab"] p,
        section[data-testid="stMain"] .stTabs [data-baseweb="tab"] span {
            font-size: 1.06rem !important;
            font-weight: 650 !important;
            line-height: 1.35 !important;
            margin: 0 !important;
        }
        section[data-testid="stMain"] .stTabs [data-baseweb="tab"]:hover {
            background: var(--ww-surface-hover) !important;
            color: var(--ww-text) !important;
        }
        section[data-testid="stMain"] .stTabs [data-baseweb="tab"][aria-selected="true"],
        section[data-testid="stMain"] .stTabs [data-baseweb="tab"][aria-selected="true"] p {
            color: var(--ww-primary) !important;
            font-weight: 720 !important;
        }
        section[data-testid="stMain"] .stTabs [data-baseweb="tab-highlight"] {
            height: 3px !important;
            background-color: var(--ww-primary) !important;
        }

        /* Section & Card Headings + Body Typography */
        section[data-testid="stMain"] h2,
        section[data-testid="stMain"] h3 {
            font-size: clamp(1.38rem, 1.8vw, 1.58rem) !important;
            line-height: 1.3 !important;
            margin-top: 0.4rem !important;
            margin-bottom: 0.6rem !important;
        }
        section[data-testid="stMain"] h4 {
            font-size: 1.15rem !important;
            line-height: 1.35 !important;
        }
        section[data-testid="stMain"] [data-testid="stMarkdownContainer"] p,
        section[data-testid="stMain"] [data-testid="stMarkdownContainer"] li,
        section[data-testid="stMain"] [data-testid="stAlert"] p {
            font-size: 1rem !important;
            line-height: 1.6 !important;
            overflow-wrap: anywhere !important;
            word-break: break-word !important;
        }
        section[data-testid="stMain"] label,
        section[data-testid="stMain"] [data-testid="stWidgetLabel"] p {
            font-size: 0.98rem !important;
            font-weight: 650 !important;
            line-height: 1.4 !important;
        }
        section[data-testid="stMain"] .stSelectbox [data-baseweb="select"] *,
        section[data-testid="stMain"] .stTextInput input,
        section[data-testid="stMain"] .stNumberInput input,
        section[data-testid="stMain"] .stTextArea textarea {
            font-size: 1rem !important;
        }
        section[data-testid="stMain"] .stButton > button,
        section[data-testid="stMain"] [data-testid="stFormSubmitButton"] > button {
            font-size: 0.98rem !important;
            min-height: 2.7rem !important;
        }
        section[data-testid="stMain"] [data-testid="stCaptionContainer"] p,
        section[data-testid="stMain"] small {
            font-size: 0.875rem !important;
            line-height: 1.45 !important;
        }
        section[data-testid="stMain"] [data-testid="stMetricLabel"] p {
            font-size: 0.9rem !important;
        }
        section[data-testid="stMain"] [data-testid="stMetricValue"] {
            font-size: clamp(1.45rem, 2.1vw, 1.8rem) !important;
        }
        section[data-testid="stMain"] [data-testid="stSlider"] {
            padding: 0 0.35rem !important;
        }
        section[data-testid="stMain"] [data-testid="stSlider"] [data-testid="stTickBarMin"],
        section[data-testid="stMain"] [data-testid="stSlider"] [data-testid="stTickBarMax"],
        section[data-testid="stMain"] [data-testid="stThumbValue"] {
            font-size: 0.92rem !important;
            font-weight: 650 !important;
        }

        /* Appliance Inventory Cards Grid */
        .ww-inv-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 1rem;
            margin: 0.65rem 0 1.35rem;
        }
        .ww-inv-card {
            background: var(--ww-surface);
            border: 1px solid var(--ww-border);
            border-radius: var(--ww-radius-md);
            box-shadow: var(--ww-shadow);
            padding: 1.15rem 1.25rem;
            display: flex;
            flex-direction: column;
            gap: 0.7rem;
            min-width: 0;
            transition: transform .18s var(--ww-ease), box-shadow .18s var(--ww-ease);
        }
        .ww-inv-card:hover {
            box-shadow: var(--ww-shadow-hover);
            transform: translateY(-2px);
        }
        .ww-inv-head {
            display: flex;
            align-items: flex-start;
            justify-content: space-between;
            gap: 0.5rem;
        }
        .ww-inv-title {
            color: var(--ww-text);
            font-size: 1.125rem;
            font-weight: 720;
            line-height: 1.3;
            margin: 0;
            overflow-wrap: anywhere;
        }
        .ww-inv-badge {
            background: var(--ww-primary-soft);
            color: var(--ww-primary);
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 680;
            padding: 0.22rem 0.65rem;
            white-space: nowrap;
            flex-shrink: 0;
        }
        .ww-inv-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.6rem;
            border-top: 1px solid var(--ww-border);
            padding-top: 0.5rem;
            font-size: 0.96rem;
        }
        .ww-inv-k {
            color: var(--ww-text-muted);
            font-weight: 500;
        }
        .ww-inv-v {
            color: var(--ww-text);
            font-weight: 700;
            text-align: right;
        }

        /* Simulator Styled Panels */
        .ww-sim-panel {
            background: var(--ww-surface);
            border: 1px solid var(--ww-border);
            border-radius: var(--ww-radius-md);
            box-shadow: var(--ww-shadow);
            padding: 1.2rem 1.3rem;
            margin-top: 0.5rem;
            min-width: 0;
        }
        .ww-sim-panel h4 {
            color: var(--ww-text) !important;
            font-size: 1.15rem !important;
            font-weight: 720 !important;
            margin: 0 0 0.65rem !important;
        }
        .ww-sim-formula {
            background: var(--ww-surface-muted);
            border: 1px solid var(--ww-border);
            border-radius: 12px;
            padding: 0.9rem 1rem;
            margin-top: 0.85rem;
            font-size: 0.95rem;
            line-height: 1.55;
            color: var(--ww-text);
            overflow-wrap: anywhere;
        }
        .ww-sim-formula-row {
            margin: 0.35rem 0 0;
            font-size: 0.94rem;
            color: var(--ww-text-muted);
        }
        .ww-sim-formula-row strong {
            color: var(--ww-text);
        }
        .ww-sim-impact-box {
            background: var(--ww-success-soft);
            border: 1px solid color-mix(in srgb, var(--ww-success) 35%, var(--ww-border));
            border-radius: 12px;
            padding: 1rem 1.15rem;
            margin-bottom: 0.85rem;
        }
        .ww-sim-impact-box.increase {
            background: var(--ww-warning-soft);
            border-color: color-mix(in srgb, var(--ww-warning) 35%, var(--ww-border));
        }
        .ww-sim-impact-label {
            font-size: 0.875rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: var(--ww-success);
            margin: 0 0 0.25rem;
        }
        .ww-sim-impact-box.increase .ww-sim-impact-label {
            color: var(--ww-warning);
        }
        .ww-sim-impact-val {
            font-size: 1.55rem;
            font-weight: 780;
            color: var(--ww-text);
            margin: 0;
        }
        .ww-sim-stats-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 0.75rem;
        }
        .ww-sim-stat {
            background: var(--ww-surface-muted);
            border: 1px solid var(--ww-border);
            border-radius: 12px;
            padding: 0.85rem 1rem;
        }
        .ww-sim-stat-label {
            color: var(--ww-text-muted);
            font-size: 0.875rem;
            font-weight: 600;
            margin: 0 0 0.25rem;
        }
        .ww-sim-stat-val {
            color: var(--ww-text);
            font-size: 1.35rem;
            font-weight: 760;
            margin: 0;
        }

        @media (max-width: 1100px) {
            .ww-inv-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
        }
        @media (max-width: 720px) {
            .ww-inv-grid,
            .ww-sim-stats-grid {
                grid-template-columns: 1fr;
            }
            section[data-testid="stMain"] .stTabs [data-baseweb="tab"] {
                padding: 0.55rem 0.75rem !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_appliance_analyzer() -> None:
    page_header(
        "🔌",
        "Appliance Energy Intelligence",
        "Appliance-level power auditing, cost breakdown, and what-if efficiency simulation.",
        badge="Energy Math Engine",
    )
    _inject_appliance_ui_styles()
    colors = chart_palette()

    cons_df = db.get_all_consumption()
    tariff = float(cons_df["tariff"].mean()) if not cons_df.empty else 6.50

    tab_overview, tab_add, tab_edit, tab_simulator = st.tabs([
        "📊 Appliance Inventory & Breakdown",
        "➕ Add Appliance",
        "✏️ Edit / Delete",
        "💡 Efficiency 'What-If' Simulator",
    ])

    df = db.get_all_appliances()
    enriched = enrich_appliances_with_energy(df, tariff=tariff) if not df.empty else pd.DataFrame()

    # ── Tab 1: Appliance Inventory & Visual Breakdown ─────────────────────────
    with tab_overview:
        st.info(
            "ℹ️ **How estimates are calculated:** Appliance figures are engineering estimates using rated wattage, "
            "quantity, and operating schedule: Energy (kWh) = (Watts × Quantity × Hours/Day × Days/Month) ÷ 1000."
        )

        if enriched.empty:
            st.warning("No appliances recorded yet. Use the **Add Appliance** tab or load sample data from **Reports & Data**.")
        else:
            total_daily_kwh = float(enriched["daily_kwh"].sum())
            total_kwh = float(enriched["monthly_kwh"].sum())
            total_cost = float(enriched["monthly_cost"].sum())
            highest_app = enriched.loc[enriched["monthly_kwh"].idxmax()]

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Appliances Profiled", len(enriched))
            c2.metric("Daily / Monthly Usage", f"{total_kwh:,.1f} kWh/mo", f"{total_daily_kwh:,.2f} kWh/day")
            c3.metric("Estimated Monthly Cost", f"₹{total_cost:,.0f}", help=f"Calculated at ₹{tariff:.2f}/kWh")
            c4.metric("Top Energy Consumer", str(highest_app["name"]), f"{highest_app['pct_share']:.1f}% of load")

            st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)

            # Spacious Appliance Breakdown Cards
            st.subheader("Appliance Breakdown Cards")
            sorted_cards = enriched.sort_values("monthly_kwh", ascending=False)
            cards_parts = ['<div class="ww-inv-grid">']
            for _, row in sorted_cards.iterrows():
                safe_name = html.escape(str(row["name"]))
                safe_cat = html.escape(str(row.get("category", "General")))
                qty = int(row["quantity"])
                watts = float(row["power_watts"])
                hrs = float(row["hours_per_day"])
                days_mo = int(row.get("days_per_month", 30))
                daily_kwh = float(row["daily_kwh"])
                monthly_kwh = float(row["monthly_kwh"])
                monthly_cost = float(row["monthly_cost"])
                share_pct = float(row["pct_share"])
                qty_note = f" × {qty}" if qty > 1 else ""

                cards_parts.append(
                    '<div class="ww-inv-card">'
                    '<div class="ww-inv-head">'
                    f'<p class="ww-inv-title">{safe_name}{qty_note}</p>'
                    f'<span class="ww-inv-badge">{safe_cat} ({share_pct:.1f}%)</span>'
                    '</div>'
                    '<div class="ww-inv-row">'
                    '<span class="ww-inv-k">Power Rating</span>'
                    f'<span class="ww-inv-v">{watts:,.0f} W</span>'
                    '</div>'
                    '<div class="ww-inv-row">'
                    '<span class="ww-inv-k">Daily Operating Hours</span>'
                    f'<span class="ww-inv-v">{hrs:.1f} hrs/day ({days_mo}d/mo)</span>'
                    '</div>'
                    '<div class="ww-inv-row">'
                    '<span class="ww-inv-k">Daily Energy Consumption</span>'
                    f'<span class="ww-inv-v">{daily_kwh:,.2f} kWh/day</span>'
                    '</div>'
                    '<div class="ww-inv-row">'
                    '<span class="ww-inv-k">Monthly Energy Consumption</span>'
                    f'<span class="ww-inv-v">{monthly_kwh:,.1f} kWh/mo</span>'
                    '</div>'
                    '<div class="ww-inv-row">'
                    '<span class="ww-inv-k">Estimated Electricity Cost</span>'
                    f'<span class="ww-inv-v">₹{monthly_cost:,.0f}/month</span>'
                    '</div>'
                    '</div>'
                )
            cards_parts.append('</div>')
            st.markdown("".join(cards_parts), unsafe_allow_html=True)

            # Chart Row: Pareto Ranking & Cost Contribution Pie
            col_chart1, col_chart2 = st.columns([3, 2])

            with col_chart1:
                st.subheader("Monthly kWh by Appliance (Ranked)")
                sorted_apps = enriched.sort_values("monthly_kwh", ascending=True)
                fig_bar = go.Figure(go.Bar(
                    x=sorted_apps["monthly_kwh"],
                    y=sorted_apps["name"],
                    orientation="h",
                    marker_color=colors["primary"],
                    text=[f"{v:.1f} kWh ({s:.1f}%)" for v, s in zip(sorted_apps["monthly_kwh"], sorted_apps["pct_share"])],
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate="<b>%{y}</b><br>Energy: %{x:.1f} kWh/mo<br>Cost: ₹%{customdata:,.0f}<extra></extra>",
                    customdata=sorted_apps["monthly_cost"],
                ))
                apply_plotly_layout(
                    fig_bar,
                    height=max(320, len(enriched) * 42),
                    margin=dict(l=10, r=90, t=20, b=40),
                    xaxis_title="Estimated Monthly Energy (kWh)",
                )
                fig_bar.update_xaxes(automargin=True)
                fig_bar.update_yaxes(showgrid=False, automargin=True)
                st.plotly_chart(fig_bar, width="stretch")

            with col_chart2:
                st.subheader("Cost Contribution (%)")
                fig_pie = px.pie(
                    enriched,
                    names="name",
                    values="monthly_cost",
                    color_discrete_sequence=px.colors.qualitative.Plotly,
                    hole=0.4,
                )
                apply_plotly_layout(fig_pie, height=320, margin=dict(l=10, r=10, t=20, b=20))
                fig_pie.update_traces(textposition="inside", textinfo="percent+label")
                st.plotly_chart(fig_pie, width="stretch")

            # Detail Table
            st.subheader("Detailed Appliance Inventory Table")
            display_tbl = enriched[[
                "rank", "name", "category", "power_watts", "quantity",
                "hours_per_day", "days_per_month", "daily_kwh", "monthly_kwh", "monthly_cost", "pct_share"
            ]].copy()
            display_tbl["power_watts"] = display_tbl["power_watts"].round(0).astype(int)
            display_tbl["daily_kwh"] = display_tbl["daily_kwh"].round(2)
            display_tbl["monthly_kwh"] = display_tbl["monthly_kwh"].round(1)
            display_tbl["monthly_cost"] = display_tbl["monthly_cost"].round(0).astype(int)
            display_tbl.columns = [
                "Rank", "Appliance Name", "Category", "Power Rating (W)", "Qty",
                "Hours/Day", "Days/Month", "Daily Energy (kWh)", "Monthly Energy (kWh)", "Est. Cost (₹/mo)", "Share (%)"
            ]
            st.dataframe(display_tbl, width="stretch", hide_index=True)

    # ── Tab 2: Add Appliance ─────────────────────────────────────────────────
    with tab_add:
        st.markdown("### Add New Household Appliance")
        preset = st.selectbox(
            "Choose an Appliance Preset to Autofill (Optional)",
            options=list(APPLIANCE_PRESETS.keys()),
        )
        p_watts, p_hours, p_days = APPLIANCE_PRESETS.get(preset, (100.0, 4.0, 30))

        with st.form("add_appliance_form", clear_on_submit=True):
            col_a1, col_a2 = st.columns(2)
            with col_a1:
                new_name = st.text_input(
                    "Appliance Name",
                    value="" if preset == "-- Custom --" else preset,
                    placeholder="e.g. Master Bedroom Inverter AC",
                )
                new_cat = st.selectbox("Category", CATEGORIES)
                new_watts = st.number_input(
                    "Rated Power (Watts)",
                    min_value=1.0, max_value=50000.0,
                    value=float(p_watts) if p_watts > 0 else 100.0,
                    step=10.0, format="%.0f",
                    help="Check device rating label or user manual.",
                )
            with col_a2:
                new_qty = st.number_input("Quantity", min_value=1, max_value=50, value=1)
                new_hours = st.number_input(
                    "Daily Operating Hours (hrs/day)",
                    min_value=0.1, max_value=24.0,
                    value=float(p_hours) if p_hours > 0 else 4.0,
                    step=0.5, format="%.1f",
                )
                new_days = st.number_input(
                    "Days Used per Month",
                    min_value=1, max_value=31,
                    value=int(p_days) if p_days > 0 else 30,
                    step=1,
                    help="Standard is 30 days for daily appliances, or fewer for laundry/ironing.",
                )
            new_notes = st.text_area("Notes (optional)", max_chars=200, placeholder="e.g. 5-star inverter rated")
            add_submitted = st.form_submit_button("Save Appliance Record", width="stretch")

        if add_submitted:
            if not new_name.strip():
                st.error("Please provide an appliance name.")
            else:
                ok = db.insert_appliance(
                    name=new_name.strip(),
                    power_watts=new_watts,
                    quantity=new_qty,
                    hours_per_day=new_hours,
                    days_per_month=new_days,
                    category=new_cat,
                    notes=new_notes.strip(),
                    is_sample=0,
                )
                if ok:
                    est_kwh = (new_watts * new_qty * new_hours * new_days) / 1000.0
                    st.success(f"✓ **{new_name}** added! Estimated consumption: **{est_kwh:.1f} kWh/month** (~₹{est_kwh * tariff:,.0f}/mo).")
                    st.rerun()
                else:
                    st.error("Failed to insert appliance record.")

    # ── Tab 3: Edit / Delete Appliance ───────────────────────────────────────
    with tab_edit:
        st.markdown("### Edit or Delete Existing Appliance Records")
        if df.empty:
            st.info("No appliances available to edit or delete.")
        else:
            app_options = {f"{r['name']} (ID: {r['id']}, {r['power_watts']}W)": r["id"] for _, r in df.iterrows()}
            selected_app_label = st.selectbox("Select Appliance to Modify", options=list(app_options.keys()))
            selected_app_id = app_options[selected_app_label]
            curr_record = df[df["id"] == selected_app_id].iloc[0]

            with st.form("edit_appliance_form"):
                ce1, ce2 = st.columns(2)
                with ce1:
                    e_name = st.text_input("Appliance Name", value=str(curr_record["name"]))
                    e_cat = st.selectbox(
                        "Category",
                        CATEGORIES,
                        index=CATEGORIES.index(curr_record["category"])
                        if curr_record["category"] in CATEGORIES else CATEGORIES.index("General"),
                    )
                    e_watts = st.number_input("Rated Power (Watts)", min_value=1.0, value=float(curr_record["power_watts"]), step=10.0)
                with ce2:
                    e_qty = st.number_input("Quantity", min_value=1, max_value=50, value=int(curr_record["quantity"]))
                    e_hours = st.number_input("Daily Operating Hours", min_value=0.1, max_value=24.0, value=float(curr_record["hours_per_day"]), step=0.5)
                    e_days = st.number_input("Days Used per Month", min_value=1, max_value=31, value=int(curr_record.get("days_per_month", 30)), step=1)
                e_notes = st.text_area("Notes", value=str(curr_record.get("notes", "")))

                col_btn1, col_btn2 = st.columns(2)
                with col_btn1:
                    update_clicked = st.form_submit_button("Update Appliance Details", width="stretch")
                with col_btn2:
                    delete_clicked = st.form_submit_button("Delete This Appliance", width="stretch", type="secondary")

            if update_clicked:
                if db.update_appliance(
                    record_id=selected_app_id,
                    name=e_name.strip(),
                    power_watts=e_watts,
                    quantity=e_qty,
                    hours_per_day=e_hours,
                    days_per_month=e_days,
                    category=e_cat,
                    notes=e_notes.strip(),
                ):
                    st.success(f"✓ **{e_name}** successfully updated!")
                    st.rerun()
                else:
                    st.error("Failed to update appliance.")

            if delete_clicked:
                if db.delete_appliance(selected_app_id):
                    st.success("✓ Appliance deleted.")
                    st.rerun()
                else:
                    st.error("Could not delete appliance.")

    # ── Tab 4: Interactive 'What-If' Efficiency Insight Simulator ────────────
    with tab_simulator:
        st.markdown("### 💡 Interactive Appliance Efficiency Simulator ('What-If' Analysis)")
        st.markdown(
            "Test energy conservation scenarios in real time. Select an appliance and adjust daily operating hours "
            "to simulate energy savings in kilowatt-hours and monthly cost reduction."
        )

        if enriched.empty:
            st.info("Please profile appliances first to run what-if simulations.")
        else:
            sim_options = {f"{r['name']} ({r['hours_per_day']} hrs/day, {r['power_watts']}W)": r["id"] for _, r in enriched.iterrows()}
            selected_sim_label = st.selectbox("Select Appliance to Simulate", options=list(sim_options.keys()))
            sim_app = enriched[enriched["id"] == sim_options[selected_sim_label]].iloc[0]

            sim_watts = float(sim_app["power_watts"])
            sim_qty = int(sim_app["quantity"])
            sim_days = int(sim_app.get("days_per_month", 30))
            sim_orig_hrs = float(sim_app["hours_per_day"])
            sim_orig_kwh = float(sim_app["monthly_kwh"])

            col_sim1, col_sim2 = st.columns([1, 1], gap="large")

            with col_sim1:
                st.markdown(f"#### Adjust Daily Usage for {sim_app['name']}")
                default_sim_hrs = max(0.5, sim_orig_hrs - 2.0) if sim_orig_hrs >= 2.0 else round(sim_orig_hrs * 0.5, 1)
                new_sim_hours = st.slider(
                    "Simulated Operating Hours per Day",
                    min_value=0.0,
                    max_value=24.0,
                    value=float(default_sim_hrs),
                    step=0.5,
                )

                new_sim_kwh = round((sim_watts * new_sim_hours * sim_qty * sim_days) / 1000.0, 2)
                saved_kwh = round(sim_orig_kwh - new_sim_kwh, 2)
                saved_monthly_cost = round(saved_kwh * tariff, 2)
                saved_annual_cost = round(saved_monthly_cost * 12, 2)

                formula_html = (
                    '<div class="ww-sim-formula">'
                    '<strong>Mathematical Calculation</strong>'
                    f'<p class="ww-sim-formula-row"><strong>Original:</strong> ({sim_watts:.0f}W × {sim_orig_hrs:.1f} hrs × {sim_qty} unit(s) × {sim_days} days) ÷ 1000 = <strong>{sim_orig_kwh:.1f} kWh/mo</strong></p>'
                    f'<p class="ww-sim-formula-row"><strong>Simulated:</strong> ({sim_watts:.0f}W × {new_sim_hours:.1f} hrs × {sim_qty} unit(s) × {sim_days} days) ÷ 1000 = <strong>{new_sim_kwh:.1f} kWh/mo</strong></p>'
                    '</div>'
                )
                st.markdown(formula_html, unsafe_allow_html=True)

            with col_sim2:
                st.markdown("#### Projected Savings Impact")
                if saved_kwh > 0:
                    impact_html = (
                        '<div class="ww-sim-impact-box">'
                        '<p class="ww-sim-impact-label">Monthly Energy Reduction</p>'
                        f'<p class="ww-sim-impact-val">{saved_kwh:,.1f} kWh saved / month</p>'
                        '</div>'
                        '<div class="ww-sim-stats-grid">'
                        '<div class="ww-sim-stat">'
                        '<p class="ww-sim-stat-label">Monthly Cost Savings</p>'
                        f'<p class="ww-sim-stat-val">₹{saved_monthly_cost:,.0f}</p>'
                        '</div>'
                        '<div class="ww-sim-stat">'
                        '<p class="ww-sim-stat-label">Annual Cost Savings</p>'
                        f'<p class="ww-sim-stat-val">₹{saved_annual_cost:,.0f}/yr</p>'
                        '</div>'
                        '</div>'
                    )
                    st.markdown(impact_html, unsafe_allow_html=True)
                    st.caption(f"Calculated at ₹{tariff:.2f}/kWh tariff over {sim_days} days per month.")
                elif saved_kwh < 0:
                    inc_kwh = abs(saved_kwh)
                    inc_cost = abs(saved_monthly_cost)
                    inc_annual = abs(saved_annual_cost)
                    impact_html = (
                        '<div class="ww-sim-impact-box increase">'
                        '<p class="ww-sim-impact-label">Projected Usage Increase</p>'
                        f'<p class="ww-sim-impact-val">+{inc_kwh:,.1f} kWh / month</p>'
                        '</div>'
                        '<div class="ww-sim-stats-grid">'
                        '<div class="ww-sim-stat">'
                        '<p class="ww-sim-stat-label">Added Monthly Cost</p>'
                        f'<p class="ww-sim-stat-val">+₹{inc_cost:,.0f}</p>'
                        '</div>'
                        '<div class="ww-sim-stat">'
                        '<p class="ww-sim-stat-label">Added Annual Cost</p>'
                        f'<p class="ww-sim-stat-val">+₹{inc_annual:,.0f}/yr</p>'
                        '</div>'
                        '</div>'
                    )
                    st.markdown(impact_html, unsafe_allow_html=True)
                    st.caption(f"Calculated at ₹{tariff:.2f}/kWh tariff over {sim_days} days per month.")
                else:
                    st.info("Adjust the operating hours slider to see projected monthly energy and cost savings.")
