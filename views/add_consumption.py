"""
pages/add_consumption.py — WattWise Data Entry Page
Allows users to manually enter consumption data or upload a CSV file.
"""

import streamlit as st
import pandas as pd
import sys
import os
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from data_processor import validate_csv, get_sample_csv_template, VALID_CATEGORIES


def render_add_consumption():
    st.markdown("""
    <div style='background: linear-gradient(90deg, #1a6b3c 0%, #2e8b57 100%);
         padding: 1rem 1.5rem; border-radius: 12px; margin-bottom: 1.5rem;'>
        <h2 style='color:white; margin:0;'>➕ Add Consumption Data</h2>
        <p style='color:#c8f0d8; margin:0.2rem 0 0;'>
            Enter your electricity consumption manually or upload a CSV file.
        </p>
    </div>
    """, unsafe_allow_html=True)

    tab_manual, tab_csv = st.tabs(["📝 Manual Entry", "📂 CSV Upload"])

    # ── Tab 1: Manual Entry ────────────────────────────────────────────────────
    with tab_manual:
        st.markdown("### Enter a Consumption Record")
        with st.form("manual_entry_form", clear_on_submit=True):
            col1, col2 = st.columns(2)

            with col1:
                entry_date = st.date_input(
                    "📅 Date",
                    value=date.today(),
                    help="Select the billing date or meter reading date."
                )
                kwh = st.number_input(
                    "⚡ Electricity Consumed (kWh)",
                    min_value=0.0,
                    max_value=100000.0,
                    value=250.0,
                    step=0.5,
                    format="%.1f",
                    help="Enter the consumption in kilowatt-hours from your bill."
                )

            with col2:
                tariff = st.number_input(
                    "💰 Tariff per Unit (₹/kWh)",
                    min_value=0.01,
                    max_value=50.0,
                    value=6.50,
                    step=0.25,
                    format="%.2f",
                    help="Check your electricity bill for the per-unit rate. "
                         "Default is ₹6.50/kWh."
                )
                category = st.selectbox(
                    "🏷️ Category",
                    options=VALID_CATEGORIES,
                    index=0,
                    help="Select the usage category for this record."
                )

            notes = st.text_area(
                "📝 Notes (optional)",
                placeholder="e.g. January billing, new AC installed, etc.",
                max_chars=300,
                help="Optional notes for your reference."
            )

            submitted = st.form_submit_button("💾 Save Record", use_container_width=True)

        if submitted:
            # Validation
            errors = []
            if kwh < 0:
                errors.append("Consumption cannot be negative.")
            if tariff <= 0:
                errors.append("Tariff must be greater than zero.")
            if entry_date > date.today():
                errors.append("Date cannot be in the future.")

            if errors:
                for err in errors:
                    st.error(f"❌ {err}")
            else:
                success = db.insert_consumption(
                    date=str(entry_date),
                    kwh=kwh,
                    tariff=tariff,
                    category=category,
                    notes=notes,
                    is_sample=0,
                )
                if success:
                    estimated_bill = round(kwh * tariff, 2)
                    st.success(
                        f"✅ Record saved! "
                        f"**{kwh:.1f} kWh** on **{entry_date.strftime('%d %b %Y')}** "
                        f"→ Estimated bill: **₹{estimated_bill:,.2f}**"
                    )
                else:
                    st.error("❌ Failed to save record. Check if a record for this date already exists.")

        # Preview existing records
        st.markdown("---")
        st.markdown("### 📋 Recent Records")
        existing = db.get_all_consumption()
        if not existing.empty:
            display = existing.copy()
            display["date"] = pd.to_datetime(display["date"]).dt.strftime("%d %b %Y")
            display["estimated_bill"] = (display["kwh"] * display["tariff"]).round(2)
            display = display.sort_values("date", ascending=False).head(10)
            st.dataframe(
                display[["date", "kwh", "tariff", "estimated_bill", "category", "notes", "is_sample"]].rename(columns={
                    "date": "Date", "kwh": "kWh", "tariff": "₹/kWh",
                    "estimated_bill": "Est. Bill (₹)",
                    "category": "Category", "notes": "Notes",
                    "is_sample": "Sample?"
                }),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No records yet. Add your first record above!")

    # ── Tab 2: CSV Upload ──────────────────────────────────────────────────────
    with tab_csv:
        st.markdown("### Upload a CSV File")

        # Download sample template
        template_csv = get_sample_csv_template()
        st.download_button(
            label="⬇️ Download Sample CSV Template",
            data=template_csv,
            file_name="wattwise_template.csv",
            mime="text/csv",
            help="Download this template, fill it with your data, then upload here."
        )

        st.markdown("""
        **Required columns:** `date`, `kwh`, `tariff`
        **Optional columns:** `category`, `notes`

        **Date format:** YYYY-MM-DD (e.g., `2024-01-15`)
        """)

        uploaded_file = st.file_uploader(
            "Choose a CSV file",
            type=["csv"],
            help="Upload a CSV file with your electricity consumption data."
        )

        if uploaded_file is not None:
            file_content = uploaded_file.read()
            df_valid, errors = validate_csv(file_content)

            if errors:
                st.warning("⚠️ Validation warnings:")
                for err in errors:
                    st.warning(f"• {err}")

            if df_valid is not None and not df_valid.empty:
                st.success(f"✅ **{len(df_valid)} valid row(s)** found in the uploaded file.")
                st.dataframe(df_valid, use_container_width=True, hide_index=True)

                col_btn1, col_btn2 = st.columns(2)
                with col_btn1:
                    if st.button("💾 Import All Valid Rows", use_container_width=True, type="primary"):
                        records = df_valid.to_dict("records")
                        success_count, fail_count = db.bulk_insert_consumption(records, is_sample=0)
                        if success_count > 0:
                            st.success(f"✅ Imported **{success_count}** record(s) successfully.")
                        if fail_count > 0:
                            st.warning(f"⚠️ {fail_count} row(s) failed (possible duplicate dates).")
                with col_btn2:
                    st.info(f"📊 Rows to import: **{len(df_valid)}**")
            elif df_valid is None:
                st.error("❌ Could not parse the CSV file. Please check the format and try again.")
                for err in errors:
                    st.error(f"• {err}")
