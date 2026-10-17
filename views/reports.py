"""
pages/reports.py — WattWise Reports & Data Management Page
View, edit, delete records, export CSV, and manage sample data.
"""

import streamlit as st
import pandas as pd
import sys
import os
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
import sample_data as sd
from data_processor import dataframe_to_csv_bytes, VALID_CATEGORIES


def render_reports():
    st.markdown("""
    <div style='background: linear-gradient(90deg, #1a6b3c 0%, #2e8b57 100%);
         padding: 1rem 1.5rem; border-radius: 12px; margin-bottom: 1.5rem;'>
        <h2 style='color:white; margin:0;'>📁 Reports & Data Management</h2>
        <p style='color:#c8f0d8; margin:0.2rem 0 0;'>
            View records, generate summaries, export data, and manage sample data.
        </p>
    </div>
    """, unsafe_allow_html=True)

    tab_records, tab_summary, tab_sample = st.tabs([
        "📋 Records", "📊 Monthly Summary", "🔬 Sample Data"
    ])

    # ── Tab 1: All Records ─────────────────────────────────────────────────────
    with tab_records:
        st.markdown("### All Consumption Records")

        df = db.get_all_consumption()

        if df.empty:
            st.info("No records yet. Add data using the 'Add Consumption Data' page.")
        else:
            df_display = df.copy()
            df_display["date"] = pd.to_datetime(df_display["date"]).dt.strftime("%Y-%m-%d")
            df_display["estimated_bill"] = (df_display["kwh"] * df_display["tariff"]).round(2)
            df_display["data_type"] = df_display["is_sample"].apply(
                lambda x: "🔬 Sample" if x else "👤 User"
            )

            # Filter options
            col_f1, col_f2 = st.columns(2)
            with col_f1:
                show_sample = st.checkbox("Show sample data", value=True)
            with col_f2:
                cat_filter = st.multiselect(
                    "Filter by category",
                    options=df_display["category"].unique().tolist(),
                    default=df_display["category"].unique().tolist()
                )

            filtered = df_display.copy()
            if not show_sample:
                filtered = filtered[filtered["is_sample"] == 0]
            if cat_filter:
                filtered = filtered[filtered["category"].isin(cat_filter)]

            filtered = filtered.sort_values("date", ascending=False)

            # Display table
            st.dataframe(
                filtered[["id", "date", "kwh", "tariff", "estimated_bill",
                            "category", "notes", "data_type"]].rename(columns={
                    "id": "ID", "date": "Date", "kwh": "kWh",
                    "tariff": "₹/kWh", "estimated_bill": "Est. Bill (₹)",
                    "category": "Category", "notes": "Notes", "data_type": "Type"
                }),
                use_container_width=True,
                hide_index=True,
            )

            # Export button
            csv_bytes = dataframe_to_csv_bytes(
                filtered[["date", "kwh", "tariff", "category", "notes"]]
            )
            st.download_button(
                "⬇️ Export Filtered Records as CSV",
                data=csv_bytes,
                file_name="wattwise_consumption_export.csv",
                mime="text/csv",
            )

        # ── Edit Record ──────────────────────────────────────────────────────
        st.markdown("---")
        st.markdown("### ✏️ Edit a Record")
        df_all = db.get_all_consumption()
        if not df_all.empty:
            id_options = {f"ID {row['id']} | {row['date']} | {row['kwh']} kWh": row["id"]
                          for _, row in df_all.iterrows()}
            selected_label = st.selectbox("Select record to edit:", list(id_options.keys()))
            if selected_label:
                sel_id = id_options[selected_label]
                sel_row = df_all[df_all["id"] == sel_id].iloc[0]

                with st.form("edit_form"):
                    c1, c2 = st.columns(2)
                    with c1:
                        new_date = st.date_input("Date", value=pd.to_datetime(sel_row["date"]).date())
                        new_kwh = st.number_input("kWh", value=float(sel_row["kwh"]),
                                                   min_value=0.0, step=0.5)
                    with c2:
                        new_tariff = st.number_input("₹/kWh", value=float(sel_row["tariff"]),
                                                      min_value=0.01, step=0.25)
                        new_cat = st.selectbox("Category", VALID_CATEGORIES,
                                               index=VALID_CATEGORIES.index(sel_row["category"])
                                               if sel_row["category"] in VALID_CATEGORIES else 0)
                    new_notes = st.text_area("Notes", value=sel_row["notes"] or "")
                    if st.form_submit_button("💾 Save Changes", use_container_width=True):
                        ok = db.update_consumption(sel_id, str(new_date), new_kwh,
                                                    new_tariff, new_cat, new_notes)
                        if ok:
                            st.success("✅ Record updated.")
                            st.rerun()
                        else:
                            st.error("❌ Update failed.")

        # ── Delete Record ────────────────────────────────────────────────────
        st.markdown("---")
        st.markdown("### 🗑️ Delete a Record")
        df_del = db.get_all_consumption()
        if not df_del.empty:
            del_options = {f"ID {row['id']} | {row['date']} | {row['kwh']} kWh": row["id"]
                           for _, row in df_del.iterrows()}
            del_label = st.selectbox("Select record to delete:", list(del_options.keys()),
                                      key="delete_select")
            col_del, col_warn = st.columns(2)
            with col_del:
                if st.button("🗑️ Delete Record", type="secondary"):
                    ok = db.delete_consumption(del_options[del_label])
                    if ok:
                        st.success("✅ Record deleted.")
                        st.rerun()
                    else:
                        st.error("❌ Delete failed.")
            with col_warn:
                st.caption("⚠️ Deletion is permanent.")

    # ── Tab 2: Monthly Summary ─────────────────────────────────────────────────
    with tab_summary:
        st.markdown("### 📊 Monthly Consumption Summary")
        monthly = db.get_monthly_summary()
        if monthly.empty:
            st.info("No data available for summary.")
        else:
            monthly["estimated_bill"] = monthly["estimated_bill"].round(2)
            monthly["total_kwh"] = monthly["total_kwh"].round(2)
            monthly["avg_tariff"] = monthly["avg_tariff"].round(2)

            st.dataframe(
                monthly.rename(columns={
                    "month": "Month", "total_kwh": "Total kWh",
                    "avg_tariff": "Avg ₹/kWh", "records": "Records",
                    "estimated_bill": "Est. Bill (₹)",
                    "max_kwh": "Max kWh", "min_kwh": "Min kWh"
                }),
                use_container_width=True,
                hide_index=True,
            )

            # Export monthly summary
            csv_bytes = dataframe_to_csv_bytes(monthly)
            st.download_button(
                "⬇️ Export Monthly Summary as CSV",
                data=csv_bytes,
                file_name="wattwise_monthly_summary.csv",
                mime="text/csv",
            )

            # Totals
            st.markdown(f"""
            **Summary Totals:**
            - Total kWh: **{monthly['total_kwh'].sum():.1f}**
            - Total Estimated Bill: **₹{monthly['estimated_bill'].sum():,.0f}**
            - Months with data: **{len(monthly)}**
            - Average monthly consumption: **{monthly['total_kwh'].mean():.1f} kWh**
            """)

    # ── Tab 3: Sample Data Management ─────────────────────────────────────────
    with tab_sample:
        st.markdown("### 🔬 Sample / Demo Data Management")

        st.info(
            "Sample data is **synthetic demonstration data** generated for testing and demo purposes. "
            "It is clearly labeled with 🔬 and is **not** real household electricity data.",
            icon="🔬"
        )

        has_sample = db.has_sample_data()

        if has_sample:
            st.success("✅ Sample data is currently loaded in the database.")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔄 Reload Sample Data (Replace)", use_container_width=True):
                    db.delete_all_sample_data()
                    c_ok, a_ok = sd.load_sample_data(db)
                    st.success(f"✅ Reloaded {c_ok} consumption + {a_ok} appliance sample records.")
                    st.rerun()
            with col2:
                if st.button("🗑️ Remove All Sample Data", type="secondary", use_container_width=True):
                    ok = db.delete_all_sample_data()
                    if ok:
                        st.success("✅ All sample data removed.")
                        st.rerun()
                    else:
                        st.error("❌ Could not remove sample data.")
        else:
            st.warning("⚠️ No sample data loaded. Click below to load demo data.")
            if st.button("📥 Load Sample Data", use_container_width=True, type="primary"):
                c_ok, a_ok = sd.load_sample_data(db)
                if c_ok > 0:
                    st.success(
                        f"✅ Loaded **{c_ok}** consumption records and "
                        f"**{a_ok}** appliance records as sample data."
                    )
                    st.rerun()
                else:
                    st.error("❌ Could not load sample data.")

        # Show sample data preview
        st.markdown("#### 🔬 What Sample Data Looks Like")
        preview = sd.generate_sample_consumption(n_months=5)
        import pandas as pd
        preview_df = pd.DataFrame(preview)
        st.dataframe(preview_df, use_container_width=True, hide_index=True)
        st.caption("ℹ️ Above is a preview of the synthetic data (first 5 months shown).")
