"""
pages/appliance_analyzer.py — WattWise Appliance Energy Analyzer
Lets users add appliances and see their energy consumption breakdown.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from bill_calculator import calculate_appliance_energy, enrich_appliances_with_energy


APPLIANCE_PRESETS = {
    "-- Custom --": (0, 0),
    "Air Conditioner (1 Ton)": (1000, 8),
    "Air Conditioner (1.5 Ton)": (1500, 8),
    "Refrigerator (Single Door)": (100, 24),
    "Refrigerator (Double Door)": (180, 24),
    "Washing Machine": (800, 1.5),
    "Ceiling Fan": (75, 10),
    "LED Bulb (9W)": (9, 6),
    "LED TV (32\")": (70, 5),
    "LED TV (55\")": (120, 5),
    "Water Heater / Geyser": (2000, 1),
    "Microwave Oven": (1200, 0.5),
    "Induction Cooktop": (1800, 1.5),
    "Laptop": (65, 6),
    "Desktop PC + Monitor": (300, 4),
    "Electric Iron": (1000, 0.5),
    "Wi-Fi Router": (15, 24),
    "Electric Kettle": (1500, 0.3),
    "Mixer / Grinder": (750, 0.3),
    "Exhaust Fan": (40, 4),
}


def render_appliance_analyzer():
    st.markdown("""
    <div style='background: linear-gradient(90deg, #1a6b3c 0%, #2e8b57 100%);
         padding: 1rem 1.5rem; border-radius: 12px; margin-bottom: 1.5rem;'>
        <h2 style='color:white; margin:0;'>🔌 Appliance Energy Analyzer</h2>
        <p style='color:#c8f0d8; margin:0.2rem 0 0;'>
            Calculate and compare energy consumption of your household appliances.
        </p>
    </div>
    """, unsafe_allow_html=True)

    tab_add, tab_list, tab_quick = st.tabs(["➕ Add Appliance", "📋 My Appliances", "⚡ Quick Calculator"])

    # ── Tab 1: Add Appliance ───────────────────────────────────────────────────
    with tab_add:
        st.markdown("### Add an Appliance")

        preset = st.selectbox(
            "🔧 Select Appliance Preset (optional)",
            options=list(APPLIANCE_PRESETS.keys()),
            help="Choose a preset to auto-fill power rating and hours."
        )

        preset_watts, preset_hours = APPLIANCE_PRESETS.get(preset, (0, 0))

        with st.form("appliance_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input(
                    "🏷️ Appliance Name",
                    value=preset if preset != "-- Custom --" else "",
                    placeholder="e.g. Bedroom AC"
                )
                power_watts = st.number_input(
                    "⚡ Rated Power (Watts)",
                    min_value=1.0, max_value=50000.0,
                    value=float(preset_watts) if preset_watts > 0 else 100.0,
                    step=10.0, format="%.0f",
                    help="Check the appliance label or manual for rated power."
                )
                quantity = st.number_input(
                    "🔢 Quantity",
                    min_value=1, max_value=100, value=1,
                    help="How many of this appliance do you have?"
                )
            with col2:
                hours_per_day = st.number_input(
                    "🕐 Daily Usage (hours/day)",
                    min_value=0.0, max_value=24.0,
                    value=float(preset_hours) if preset_hours > 0 else 4.0,
                    step=0.5, format="%.1f",
                    help="Average hours of use per day."
                )
                category = st.text_input(
                    "📂 Category",
                    value="General",
                    placeholder="e.g. Cooling, Kitchen, Lighting"
                )
                tariff_for_calc = st.number_input(
                    "💰 Tariff (₹/kWh)",
                    min_value=0.01, max_value=50.0,
                    value=6.50, step=0.25, format="%.2f"
                )
            notes = st.text_area("📝 Notes (optional)", max_chars=200)
            submitted = st.form_submit_button("💾 Add Appliance", use_container_width=True)

        if submitted:
            if not name.strip():
                st.error("❌ Appliance name is required.")
            elif power_watts <= 0:
                st.error("❌ Power rating must be greater than 0.")
            else:
                energy = calculate_appliance_energy(power_watts, hours_per_day, quantity)
                monthly_cost = round(energy["monthly_kwh"] * tariff_for_calc, 2)
                ok = db.insert_appliance(
                    name=name.strip(),
                    power_watts=power_watts,
                    quantity=quantity,
                    hours_per_day=hours_per_day,
                    category=category or "General",
                    notes=notes,
                    is_sample=0,
                )
                if ok:
                    st.success(
                        f"✅ **{name}** added! "
                        f"Estimated monthly usage: **{energy['monthly_kwh']:.1f} kWh** "
                        f"(~₹{monthly_cost:,.0f}/month)"
                    )
                else:
                    st.error("❌ Failed to add appliance.")

    # ── Tab 2: My Appliances ───────────────────────────────────────────────────
    with tab_list:
        st.markdown("### My Appliance List")

        df = db.get_all_appliances()
        if df.empty:
            st.info("No appliances added yet. Use the 'Add Appliance' tab to get started.")
            return

        # Get tariff from consumption data for accurate cost
        cons_df = db.get_all_consumption()
        tariff = cons_df["tariff"].mean() if not cons_df.empty else 6.50

        enriched = enrich_appliances_with_energy(df, tariff=tariff)

        # Summary KPIs
        total_monthly_kwh = enriched["monthly_kwh"].sum()
        total_monthly_cost = enriched["monthly_cost"].sum()
        c1, c2, c3 = st.columns(3)
        c1.metric("🔌 Appliances Tracked", len(enriched))
        c2.metric("⚡ Total Monthly kWh", f"{total_monthly_kwh:.1f} kWh")
        c3.metric("💰 Total Monthly Cost", f"₹{total_monthly_cost:,.0f}")

        # Bar chart: top consumers
        st.subheader("📊 Monthly kWh by Appliance")
        fig = go.Figure(go.Bar(
            x=enriched.sort_values("monthly_kwh", ascending=True)["monthly_kwh"],
            y=enriched.sort_values("monthly_kwh", ascending=True)["name"],
            orientation="h",
            marker_color="#2e8b57",
            text=enriched.sort_values("monthly_kwh", ascending=True)["monthly_kwh"]
                 .round(1).astype(str) + " kWh",
            textposition="outside",
            textfont=dict(color="#FFFFFF", size=12, weight="bold"),
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>%{x:.1f} kWh/month<extra></extra>",
        ))
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            height=max(300, len(enriched) * 40),
            margin=dict(l=0, r=100, t=20, b=40),
            xaxis=dict(
                title=dict(
                    text="kWh/month",
                    font=dict(color="#FFFFFF", size=13, weight="bold")
                ),
                tickfont=dict(color="#E0E0E0", size=11, weight="bold"),
                showgrid=True,
                gridcolor="rgba(255, 255, 255, 0.25)",
                zeroline=True,
                zerolinecolor="rgba(255, 255, 255, 0.3)",
            ),
            yaxis=dict(
                tickfont=dict(color="#FFFFFF", size=12, weight="bold"),
                showgrid=False,
            ),
        )
        st.plotly_chart(fig, use_container_width=True)

        # Pie chart: cost breakdown
        col_pie, col_table = st.columns([1, 1])
        with col_pie:
            st.subheader("💰 Cost Share")
            fig2 = px.pie(
                enriched, names="name", values="monthly_cost",
                color_discrete_sequence=px.colors.qualitative.Set2, hole=0.4
            )
            fig2.update_layout(height=300, margin=dict(l=0, r=0, t=20, b=20))
            fig2.update_traces(textposition="inside", textinfo="percent+label")
            st.plotly_chart(fig2, use_container_width=True)

        with col_table:
            st.subheader("📋 Detail Table")
            display = enriched[["name", "power_watts", "quantity", "hours_per_day",
                                  "monthly_kwh", "monthly_cost"]].copy()
            display.columns = ["Appliance", "Watts", "Qty", "Hrs/Day", "kWh/Month", "₹/Month"]
            st.dataframe(display, use_container_width=True, hide_index=True)

        # Delete appliance
        st.markdown("---")
        st.markdown("#### 🗑️ Delete an Appliance")
        del_options = {f"{row['name']} (ID:{row['id']})": row["id"] for _, row in df.iterrows()}
        to_delete = st.selectbox("Select appliance to delete", options=list(del_options.keys()))
        if st.button("🗑️ Delete Selected", type="secondary"):
            if db.delete_appliance(del_options[to_delete]):
                st.success("✅ Appliance deleted.")
                st.rerun()
            else:
                st.error("❌ Could not delete appliance.")

    # ── Tab 3: Quick Calculator ────────────────────────────────────────────────
    with tab_quick:
        st.markdown("### ⚡ Quick Energy Calculator")
        st.markdown("Calculate energy for a single appliance without saving it.")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            q_watts = st.number_input("Power (W)", min_value=1.0, value=1000.0, step=50.0, key="q_w")
        with col2:
            q_hours = st.number_input("Hours/day", min_value=0.0, max_value=24.0, value=4.0, step=0.5, key="q_h")
        with col3:
            q_qty = st.number_input("Quantity", min_value=1, value=1, key="q_q")
        with col4:
            q_tariff = st.number_input("₹/kWh", min_value=0.01, value=6.50, step=0.25, key="q_t")

        if st.button("⚡ Calculate", use_container_width=True, type="primary", key="q_calc"):
            try:
                result = calculate_appliance_energy(q_watts, q_hours, q_qty, days=30)
                monthly_cost = round(result["monthly_kwh"] * q_tariff, 2)
                annual_cost = round(result["annual_kwh"] * q_tariff, 2)

                c1, c2, c3 = st.columns(3)
                c1.metric("Daily kWh", f"{result['daily_kwh']:.3f}")
                c2.metric("Monthly kWh", f"{result['monthly_kwh']:.2f}")
                c3.metric("Annual kWh", f"{result['annual_kwh']:.1f}")

                c4, c5 = st.columns(2)
                c4.metric("Monthly Cost", f"₹{monthly_cost:,.2f}")
                c5.metric("Annual Cost", f"₹{annual_cost:,.2f}")

                st.markdown(f"""
                **Formula used:**
                `Energy = {q_watts}W × {q_hours}hrs × {q_qty} unit(s) / 1000 = {result['daily_kwh']:.3f} kWh/day`
                `Monthly = {result['daily_kwh']:.3f} × 30 = {result['monthly_kwh']:.2f} kWh`
                """)
            except ValueError as e:
                st.error(f"❌ {e}")
