"""
views/appliance_analyzer.py — WattWise Appliance Energy Intelligence Page
Calculates individual and household appliance energy consumption, provides full CRUD
(Add, Edit, Delete), and features an interactive 'What-If' Efficiency Insight Simulator.
"""

from __future__ import annotations

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from bill_calculator import calculate_appliance_energy, enrich_appliances_with_energy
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


def render_appliance_analyzer():
    page_header(
        "🔌",
        "Appliance Energy Intelligence",
        "Appliance-level power auditing, cost breakdown, and what-if efficiency simulation.",
        badge="Energy Math Engine",
    )
    colors = chart_palette()

    # Determine default tariff from consumption records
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
            "ℹ️ **Distinction Note:** Appliance metrics are **calculated engineering estimates** derived from rated power, quantity, "
            "and operating duration: `Energy (kWh) = (Watts × Quantity × Hours/Day × Days/Month) / 1000`. "
            "Actual monthly meter readings may diverge due to standby power, ambient temperature, and compressor cycling."
        )

        if enriched.empty:
            st.warning("No appliances recorded yet. Use the **Add Appliance** tab or load sample data from **Reports & Data**.")
        else:
            total_kwh = float(enriched["monthly_kwh"].sum())
            total_cost = float(enriched["monthly_cost"].sum())
            highest_app = enriched.loc[enriched["monthly_kwh"].idxmax()]

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Appliances Profiled", len(enriched))
            c2.metric("Total Monthly Estimate", f"{total_kwh:,.1f} kWh")
            c3.metric("Estimated Monthly Cost", f"₹{total_cost:,.0f}", help=f"Calculated at ₹{tariff:.2f}/kWh")
            c4.metric("Top Energy Consumer", highest_app["name"], f"{highest_app['pct_share']:.1f}% of load")

            st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

            # Chart Row: Pareto Ranking & Category Pie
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
                    hovertemplate="<b>%{y}</b><br>Energy: %{x:.1f} kWh/mo<br>Cost: ₹%{customdata:,.0f}<extra></extra>",
                    customdata=sorted_apps["monthly_cost"],
                ))
                apply_plotly_layout(
                    fig_bar,
                    height=max(320, len(enriched) * 35),
                    margin=dict(l=10, r=120, t=20, b=40),
                    xaxis_title="Estimated Monthly Energy (kWh)",
                )
                fig_bar.update_yaxes(showgrid=False)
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
            st.subheader("Appliance Inventory Table")
            display_tbl = enriched[[
                "rank", "name", "category", "power_watts", "quantity",
                "hours_per_day", "days_per_month", "monthly_kwh", "monthly_cost", "pct_share"
            ]].copy()
            display_tbl.columns = [
                "Rank", "Appliance Name", "Category", "Rated Watts", "Qty",
                "Hours/Day", "Days/Month", "Monthly kWh", "Est. ₹/Month", "Share (%)"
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
                new_cat = st.selectbox(
                    "Category",
                    ["Cooling", "Kitchen", "Laundry", "Lighting", "Entertainment", "Electronics", "Water Heating", "General"],
                )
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
                        ["Cooling", "Kitchen", "Laundry", "Lighting", "Entertainment", "Electronics", "Water Heating", "General"],
                        index=["Cooling", "Kitchen", "Laundry", "Lighting", "Entertainment", "Electronics", "Water Heating", "General"].index(curr_record["category"])
                        if curr_record["category"] in ["Cooling", "Kitchen", "Laundry", "Lighting", "Entertainment", "Electronics", "Water Heating", "General"] else 7,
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
                    st.success(f"✓ Appliance deleted.")
                    st.rerun()
                else:
                    st.error("Could not delete appliance.")

    # ── Tab 4: Interactive 'What-If' Efficiency Insight Simulator ────────────
    with tab_simulator:
        st.markdown("### 💡 Interactive Appliance Efficiency Simulator ('What-If' Analysis)")
        st.markdown(
            "Test energy conservation scenarios in real time. Select an appliance and adjust daily operating hours "
            "to instantly simulate energy savings in kilowatt-hours and financial cost reduction."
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
            sim_orig_cost = float(sim_app["monthly_cost"])

            st.write("")
            col_sim1, col_sim2 = st.columns([3, 2])

            with col_sim1:
                st.markdown(f"#### Adjust Daily Usage for **{sim_app['name']}**")
                new_sim_hours = st.slider(
                    "Simulated Operating Hours per Day",
                    min_value=0.0,
                    max_value=24.0,
                    value=max(0.5, sim_orig_hrs - 2.0) if sim_orig_hrs >= 2.0 else sim_orig_hrs * 0.5,
                    step=0.5,
                )

                new_sim_kwh = round((sim_watts * new_sim_hours * sim_qty * sim_days) / 1000.0, 2)
                new_sim_cost = round(new_sim_kwh * tariff, 2)
                saved_kwh = round(sim_orig_kwh - new_sim_kwh, 2)
                saved_monthly_cost = round(saved_kwh * tariff, 2)
                saved_annual_cost = round(saved_monthly_cost * 12, 2)

                st.markdown(f"""
                **Mathematical Calculation:**
                - Original: `({sim_watts:.0f}W × {sim_orig_hrs:.1f} hrs × {sim_qty} unit(s) × {sim_days} days) / 1000 = {sim_orig_kwh:.1f} kWh`
                - Simulated: `({sim_watts:.0f}W × {new_sim_hours:.1f} hrs × {sim_qty} unit(s) × {sim_days} days) / 1000 = {new_sim_kwh:.1f} kWh`
                """)

            with col_sim2:
                st.markdown("#### Projected Savings Impact")
                if saved_kwh > 0:
                    st.success(f"**Energy Reduction:** {saved_kwh:,.1f} kWh/month")
                    st.metric("Monthly Savings", f"₹{saved_monthly_cost:,.0f}", delta=f"{saved_kwh:.1f} kWh", delta_color="normal")
                    st.metric("Annual Savings", f"₹{saved_annual_cost:,.0f}/year")
                    st.caption(f"Calculated at ₹{tariff:.2f}/kWh tariff over {sim_days} days per month.")
                elif saved_kwh < 0:
                    st.warning(f"Increased usage: +{abs(saved_kwh):.1f} kWh/month (+₹{abs(saved_monthly_cost):,.0f}/mo).")
                else:
                    st.info("No change in operating duration.")
