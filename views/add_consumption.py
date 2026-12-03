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
from ui.components import page_header


def render_add_consumption():
    page_header(
        "plus-circle",
        "Add Consumption Data",
        "Log meter readings or import a CSV file.",
    )

    tab_manual, tab_csv = st.tabs(["Manual Entry", "CSV Upload"])

    # ── Tab 1: Manual Entry ────────────────────────────────────────────────────
    with tab_manual:
        with st.form("manual_entry_form", clear_on_submit=True):
            col1, col2 = st.columns(2)

            with col1:
                entry_date = st.date_input(
                    "Date",
                    value=date.today(),
                )
                kwh = st.number_input(
                    "Electricity Consumed (kWh)",
                    min_value=0.0,
                    max_value=100000.0,
                    value=250.0,
                    step=0.5,
                    format="%.1f",
                )

            with col2:
                tariff = st.number_input(
                    "Tariff per Unit (₹/kWh)",
                    min_value=0.01,
                    max_value=50.0,
                    value=6.50,
                    step=0.25,
                    format="%.2f",
                    help="Per-unit rate from your electricity bill (default: ₹6.50/kWh).",
                )
                category = st.selectbox(
                    "Category",
                    options=VALID_CATEGORIES,
                    index=0,
                )

            notes = st.text_area(
                "Notes (optional)",
                placeholder="e.g. January billing",
                max_chars=300,
            )

            submitted = st.form_submit_button("Save Record", width="stretch")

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
                    st.error(err)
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
                        f"Record saved! "
                        f"**{kwh:.1f} kWh** on **{entry_date.strftime('%d %b %Y')}** "
                        f"→ Estimated bill: **₹{estimated_bill:,.2f}**"
                    )
                else:
                    st.error("Failed to save record. Check if a record for this date already exists.")

        # Preview existing records
        st.markdown("---")
        st.markdown("### Recent Records")
        existing = db.get_all_consumption()
        if not existing.empty:
            display = existing.copy()
            display["date"] = pd.to_datetime(display["date"]).dt.strftime("%d %b %Y")
            display["estimated_bill"] = (display["kwh"] * display["tariff"]).round(2)
            display = display.sort_values("date", ascending=False).head(10)
            st.dataframe(
                display[["date", "kwh", "tariff", "estimated_bill", "category", "notes"]].rename(columns={
                    "date": "Date", "kwh": "Usage (kWh)", "tariff": "Tariff (₹/kWh)",
                    "estimated_bill": "Est. Bill (₹)",
                    "category": "Category", "notes": "Notes",
                }),
                width="stretch",
                hide_index=True,
            )
        else:
            st.info("No records yet. Add your first record above!")

    # ── Tab 2: CSV Upload ──────────────────────────────────────────────────────
    with tab_csv:
        # Download sample template
        template_csv = get_sample_csv_template()
        st.download_button(
            label="Download CSV Template",
            data=template_csv,
            file_name="wattwise_template.csv",
            mime="text/csv",
        )

        st.caption("Required columns: `date` (YYYY-MM-DD), `kwh`, `tariff` · Optional: `category`, `notes`")

        uploaded_file = st.file_uploader(
            "Choose a CSV file",
            type=["csv"],
        )

        if uploaded_file is not None:
            file_content = uploaded_file.read()
            df_valid, errors = validate_csv(file_content)

            if errors:
                st.warning("Validation warnings:")
                for err in errors:
                    st.warning(f"• {err}")

            if df_valid is not None and not df_valid.empty:
                st.success(f"**{len(df_valid)} valid row(s)** ready to import.")
                st.dataframe(df_valid, width="stretch", hide_index=True)

                if st.button("Import All Valid Rows", width="stretch", type="primary"):
                    records = df_valid.to_dict("records")
                    success_count, fail_count = db.bulk_insert_consumption(records, is_sample=0)
                    if success_count > 0:
                        st.success(f"Imported **{success_count}** record(s) successfully.")
                    if fail_count > 0:
                        st.warning(f"{fail_count} row(s) failed (possible duplicate dates).")
            elif df_valid is None:
                st.error("Could not parse the CSV file. Please check the format and try again.")
                for err in errors:
                    st.error(f"• {err}")
