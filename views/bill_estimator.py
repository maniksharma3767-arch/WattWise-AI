"""
pages/bill_estimator.py — WattWise Bill Estimator Page
Calculates estimated electricity bills with flat rate and slab methods.
"""

import streamlit as st
import plotly.graph_objects as go
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from bill_calculator import calculate_simple_bill, calculate_slab_bill, DEFAULT_SLABS


def render_bill_estimator():
    st.markdown("""
    <div style='background: linear-gradient(90deg, #1a6b3c 0%, #2e8b57 100%);
         padding: 1rem 1.5rem; border-radius: 12px; margin-bottom: 1.5rem;'>
        <h2 style='color:white; margin:0;'>🧾 Electricity Bill Estimator</h2>
        <p style='color:#c8f0d8; margin:0.2rem 0 0;'>
            Estimate your electricity bill using flat rate or tiered slab pricing.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.info(
        "💡 **Note:** This estimator provides an approximate bill amount. "
        "Actual bills may include fixed charges, fuel surcharge, taxes, and "
        "subsidies not captured here. Always verify with your official electricity bill.",
        icon="ℹ️"
    )

    tab_simple, tab_slab = st.tabs(["⚡ Simple (Flat Rate)", "📊 Tiered (Slab Rate)"])

    # ── Tab 1: Simple flat-rate ────────────────────────────────────────────────
    with tab_simple:
        st.markdown("### Simple Bill Estimate")
        st.markdown("""
        **Formula:** `Estimated Bill (₹) = Consumption (kWh) × Tariff (₹/kWh)`

        This basic method is suitable when you have a fixed per-unit rate.
        """)

        col1, col2 = st.columns(2)
        with col1:
            kwh_simple = st.number_input(
                "⚡ Consumption (kWh)",
                min_value=0.0, max_value=100000.0,
                value=300.0, step=1.0, format="%.1f",
                key="simple_kwh"
            )
        with col2:
            tariff_simple = st.number_input(
                "💰 Tariff (₹ per kWh)",
                min_value=0.01, max_value=50.0,
                value=6.50, step=0.25, format="%.2f",
                key="simple_tariff"
            )

        if st.button("🧮 Calculate Bill", key="simple_calc", use_container_width=True, type="primary"):
            try:
                result = calculate_simple_bill(kwh_simple, tariff_simple)
                st.markdown("---")

                col_a, col_b, col_c = st.columns(3)
                col_a.metric("⚡ Consumption", f"{result['consumption_kwh']:.1f} kWh")
                col_b.metric("💰 Tariff", f"₹{result['tariff_per_unit']:.2f}/kWh")
                col_c.metric("🧾 Estimated Bill", f"₹{result['total_bill']:,.2f}")

                st.success(
                    f"**Estimated Monthly Bill: ₹{result['total_bill']:,.2f}**\n\n"
                    f"*{result['note']}*"
                )

                # Gauge chart
                fig = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=result["total_bill"],
                    number={"prefix": "₹", "suffix": "", "font": {"size": 36}},
                    title={"text": "Estimated Bill (₹)"},
                    gauge={
                        "axis": {"range": [0, max(result["total_bill"] * 2, 2000)]},
                        "bar": {"color": "#2e8b57"},
                        "steps": [
                            {"range": [0, 500], "color": "#c8f0d8"},
                            {"range": [500, 1500], "color": "#90d4a3"},
                            {"range": [1500, max(result["total_bill"] * 2, 2000)], "color": "#f4a261"},
                        ],
                    }
                ))
                fig.update_layout(height=300, margin=dict(l=20, r=20, t=40, b=20))
                st.plotly_chart(fig, use_container_width=True)

            except ValueError as e:
                st.error(f"❌ {e}")

    # ── Tab 2: Slab-based ─────────────────────────────────────────────────────
    with tab_slab:
        st.markdown("### Tiered Slab-Based Bill Estimate")
        st.markdown("""
        Many electricity boards in India use progressive tariff slabs —
        higher consumption attracts higher rates for the additional units.
        The default slabs shown are approximate examples.
        """)

        col1, col2, col3 = st.columns(3)
        with col1:
            kwh_slab = st.number_input(
                "⚡ Consumption (kWh)",
                min_value=0.0, max_value=100000.0,
                value=350.0, step=1.0, format="%.1f",
                key="slab_kwh"
            )
        with col2:
            fixed_charge = st.number_input(
                "🔧 Fixed Monthly Charge (₹)",
                min_value=0.0, max_value=5000.0,
                value=50.0, step=5.0,
                help="Fixed charge on your bill regardless of consumption."
            )
        with col3:
            tax_pct = st.number_input(
                "🏛️ Tax / Surcharge (%)",
                min_value=0.0, max_value=30.0,
                value=0.0, step=0.5,
                help="Enter the total tax/surcharge percentage if applicable."
            )

        st.markdown("#### ⚙️ Tariff Slabs (Editable)")
        st.caption("These are example slabs. Edit the rates to match your state's tariff schedule.")

        # Show default slabs in a table for reference
        slab_data = []
        for s in DEFAULT_SLABS:
            upper = str(int(s["up_to"])) if s["up_to"] != float("inf") else "∞"
            slab_data.append({"Slab (Units)": f"Up to {upper}", "Rate (₹/kWh)": s["rate"]})

        edited_slabs = st.data_editor(
            slab_data,
            use_container_width=True,
            num_rows="fixed",
            column_config={
                "Slab (Units)": st.column_config.TextColumn(disabled=True),
                "Rate (₹/kWh)": st.column_config.NumberColumn(
                    min_value=0.1, max_value=50.0, format="%.2f"
                )
            }
        )

        # Reconstruct slabs from edited data
        custom_slabs = []
        for i, (orig, edited) in enumerate(zip(DEFAULT_SLABS, edited_slabs)):
            custom_slabs.append({"up_to": orig["up_to"], "rate": edited["Rate (₹/kWh)"]})

        if st.button("🧮 Calculate Slab Bill", key="slab_calc", use_container_width=True, type="primary"):
            try:
                result = calculate_slab_bill(kwh_slab, custom_slabs, fixed_charge, tax_pct)
                st.markdown("---")

                col_a, col_b, col_c = st.columns(3)
                col_a.metric("⚡ Consumption", f"{result['consumption_kwh']:.1f} kWh")
                col_b.metric("🔧 Fixed Charge", f"₹{result['fixed_charge']:.2f}")
                col_c.metric("🧾 Total Bill", f"₹{result['total_bill']:,.2f}")

                # Slab breakdown table
                st.markdown("#### 📊 Slab Breakdown")
                if result["slab_details"]:
                    import pandas as pd
                    slab_df = pd.DataFrame(result["slab_details"])
                    slab_df.columns = ["Slab Range", "Units Used", "Rate (₹/kWh)", "Cost (₹)"]
                    st.dataframe(slab_df, use_container_width=True, hide_index=True)

                # Bill summary
                st.markdown(f"""
                | Component | Amount |
                |-----------|--------|
                | Energy Charge | ₹{result['energy_charge']:.2f} |
                | Fixed Charge | ₹{result['fixed_charge']:.2f} |
                | Subtotal | ₹{result['subtotal']:.2f} |
                | Tax ({result['tax_pct']:.1f}%) | ₹{result['tax_amount']:.2f} |
                | **Total Bill** | **₹{result['total_bill']:,.2f}** |
                """)

                st.caption(f"*{result['note']}*")

            except ValueError as e:
                st.error(f"❌ {e}")

    # ── Historical Bill Comparison ─────────────────────────────────────────────
    st.markdown("---")
    st.subheader("📜 Historical Bill Estimates from Your Data")
    df = db.get_all_consumption()
    if not df.empty:
        import pandas as pd
        df["date"] = pd.to_datetime(df["date"])
        df["estimated_bill"] = (df["kwh"] * df["tariff"]).round(2)
        df = df.sort_values("date", ascending=False)
        display = df[["date", "kwh", "tariff", "estimated_bill", "category"]].copy()
        display["date"] = display["date"].dt.strftime("%d %b %Y")
        display.columns = ["Date", "kWh", "₹/kWh", "Est. Bill (₹)", "Category"]
        st.dataframe(display, use_container_width=True, hide_index=True)
    else:
        st.info("No consumption data yet. Add records to see historical bill estimates.")
