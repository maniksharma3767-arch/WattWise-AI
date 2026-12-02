"""
views/reports.py — WattWise Reports & Data Management Page
Clean, minimal interface for managing consumption records, monthly reports, CSV exports, and demo data.
"""

from __future__ import annotations

import os
import sys

import pandas as pd
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
import sample_data as sd
from data_processor import VALID_CATEGORIES, dataframe_to_csv_bytes
from ui.components import page_header


def _inject_reports_styles() -> None:
    """Apply clean spacing, readable tabs, and consistent card styling scoped to this page."""
    st.markdown(
        """
        <style>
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
        section[data-testid="stMain"] .stTabs [data-baseweb="tab-list"] {
            display: flex !important;
            flex-wrap: wrap !important;
            gap: 0.45rem 0.9rem !important;
            border-bottom: 2px solid var(--ww-border) !important;
            padding: 0.15rem 0 0.2rem !important;
            margin-bottom: 1rem !important;
            overflow: visible !important;
        }
        section[data-testid="stMain"] .stTabs [data-baseweb="tab"] {
            flex: 0 0 auto !important;
            height: auto !important;
            min-height: 44px !important;
            padding: 0.6rem 1rem !important;
            margin: 0 !important;
            border-radius: 10px 10px 0 0 !important;
            color: var(--ww-text-muted) !important;
            white-space: nowrap !important;
        }
        section[data-testid="stMain"] .stTabs [data-baseweb="tab"] p {
            font-size: 1.02rem !important;
            font-weight: 650 !important;
            margin: 0 !important;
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
        .ww-rep-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.9rem;
            margin: 0.3rem 0 1.15rem;
        }
        .ww-rep-card {
            background: var(--ww-surface);
            border: 1px solid var(--ww-border);
            border-radius: var(--ww-radius-md);
            box-shadow: var(--ww-shadow);
            padding: 1rem 1.15rem;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            min-height: 104px;
            transition: transform .18s var(--ww-ease), box-shadow .18s var(--ww-ease);
        }
        .ww-rep-card:hover {
            box-shadow: var(--ww-shadow-hover);
            transform: translateY(-2px);
        }
        .ww-rep-label {
            color: var(--ww-text-muted);
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            margin: 0;
        }
        .ww-rep-val {
            color: var(--ww-text);
            font-size: clamp(1.35rem, 1.9vw, 1.7rem);
            font-weight: 760;
            letter-spacing: -0.03em;
            line-height: 1.2;
            margin: 0.3rem 0 0;
        }
        .ww-demo-card {
            background: var(--ww-surface);
            border: 1px solid var(--ww-border);
            border-radius: var(--ww-radius-md);
            box-shadow: var(--ww-shadow);
            padding: 1.15rem 1.25rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            margin: 0.3rem 0 1rem;
            flex-wrap: wrap;
        }
        .ww-demo-title {
            color: var(--ww-text);
            font-size: 1.05rem;
            font-weight: 700;
            margin: 0;
        }
        .ww-demo-pill {
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 700;
            padding: 0.28rem 0.75rem;
            white-space: nowrap;
        }
        .ww-demo-pill.loaded {
            background: var(--ww-success-soft);
            color: var(--ww-success);
        }
        .ww-demo-pill.empty {
            background: var(--ww-warning-soft);
            color: var(--ww-warning);
        }
        @media (max-width: 1000px) {
            .ww-rep-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
        }
        @media (max-width: 600px) {
            .ww-rep-grid {
                grid-template-columns: 1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_reports() -> None:
    page_header(
        "📋",
        "Reports & Data Management",
        "View consumption records, monthly reports, and data exports.",
    )
    _inject_reports_styles()

    tab_records, tab_summary, tab_sample = st.tabs([
        "📋 Records",
        "📊 Monthly Summary",
        "🧪 Sample Data",
    ])

    # ── Tab 1: Consumption Records & Record Management ───────────────────────
    with tab_records:
        df = db.get_all_consumption()

        if df.empty:
            st.info("No consumption records available. Add records from **Add Consumption Data** or load sample data.")
        else:
            df_display = df.copy()
            df_display["date_str"] = pd.to_datetime(df_display["date"]).dt.strftime("%Y-%m-%d")
            df_display["estimated_bill"] = (df_display["kwh"] * df_display["tariff"]).round(2)

            has_sample_rows = bool((df_display["is_sample"] == 1).any())
            categories = sorted(df_display["category"].dropna().unique().tolist())

            if has_sample_rows:
                col_f1, col_f2 = st.columns([3, 1])
                with col_f1:
                    cat_filter = st.multiselect(
                        "Category",
                        options=categories,
                        default=categories,
                    )
                with col_f2:
                    st.markdown("<div style='height: 1.75rem;'></div>", unsafe_allow_html=True)
                    show_sample = st.checkbox("Include sample data", value=True)
            else:
                cat_filter = st.multiselect(
                    "Category",
                    options=categories,
                    default=categories,
                )
                show_sample = True

            filtered = df_display.copy()
            if not show_sample:
                filtered = filtered[filtered["is_sample"] == 0]
            if cat_filter:
                filtered = filtered[filtered["category"].isin(cat_filter)]
            else:
                filtered = filtered.iloc[0:0]

            filtered = filtered.sort_values("date_str", ascending=False)

            filtered_kwh = float(filtered["kwh"].sum()) if not filtered.empty else 0.0
            filtered_bill = float(filtered["estimated_bill"].sum()) if not filtered.empty else 0.0

            cards_html = (
                '<div class="ww-rep-grid">'
                '<div class="ww-rep-card">'
                '<p class="ww-rep-label">Total Records</p>'
                f'<div class="ww-rep-val">{len(df_display)}</div>'
                '</div>'
                '<div class="ww-rep-card">'
                '<p class="ww-rep-label">Filtered Records</p>'
                f'<div class="ww-rep-val">{len(filtered)}</div>'
                '</div>'
                '<div class="ww-rep-card">'
                '<p class="ww-rep-label">Total Usage</p>'
                f'<div class="ww-rep-val">{filtered_kwh:,.1f} kWh</div>'
                '</div>'
                '<div class="ww-rep-card">'
                '<p class="ww-rep-label">Estimated Bill</p>'
                f'<div class="ww-rep-val">₹{filtered_bill:,.0f}</div>'
                '</div>'
                '</div>'
            )
            st.markdown(cards_html, unsafe_allow_html=True)

            table_df = filtered[["date_str", "kwh", "tariff", "estimated_bill", "category", "notes"]].copy()
            table_df["kwh"] = table_df["kwh"].round(1)
            table_df["tariff"] = table_df["tariff"].round(2)
            table_df["estimated_bill"] = table_df["estimated_bill"].round(0).astype(int)
            table_df.columns = ["Date", "Usage (kWh)", "Tariff (₹/kWh)", "Est. Bill (₹)", "Category", "Notes"]
            st.dataframe(table_df, width="stretch", hide_index=True)

            csv_bytes = dataframe_to_csv_bytes(
                filtered[["date_str", "kwh", "tariff", "category", "notes"]].rename(columns={"date_str": "date"})
            )
            st.download_button(
                "⬇️ Export Records (CSV)",
                data=csv_bytes,
                file_name="wattwise_consumption_export.csv",
                mime="text/csv",
                disabled=filtered.empty,
            )

            # ── Manage Existing Record (Edit / Delete) ───────────────────────
            st.markdown("---")
            st.subheader("Manage Record")
            df_sorted = df_display.sort_values("date_str", ascending=False)
            record_options = {
                f"#{int(row['id'])} · {row['date_str']} · {row['kwh']:.1f} kWh ({row['category']})": int(row["id"])
                for _, row in df_sorted.iterrows()
            }
            selected_label = st.selectbox("Select Record", list(record_options.keys()), key="reports_manage_select")
            sel_id = record_options[selected_label]
            sel_row = df_sorted[df_sorted["id"] == sel_id].iloc[0]

            with st.form("manage_record_form"):
                c1, c2 = st.columns(2)
                with c1:
                    new_date = st.date_input("Date", value=pd.to_datetime(sel_row["date"]).date())
                    new_kwh = st.number_input("Usage (kWh)", value=float(sel_row["kwh"]), min_value=0.0, step=0.5)
                with c2:
                    new_tariff = st.number_input("Tariff (₹/kWh)", value=float(sel_row["tariff"]), min_value=0.01, step=0.25)
                    new_cat = st.selectbox(
                        "Category",
                        VALID_CATEGORIES,
                        index=VALID_CATEGORIES.index(sel_row["category"]) if sel_row["category"] in VALID_CATEGORIES else 0,
                    )
                new_notes = st.text_input("Notes", value=sel_row["notes"] or "")

                col_save, col_del = st.columns(2)
                with col_save:
                    save_clicked = st.form_submit_button("💾 Save Changes", width="stretch", type="primary")
                with col_del:
                    delete_clicked = st.form_submit_button("🗑️ Delete Record", width="stretch", type="secondary")

            if save_clicked:
                ok = db.update_consumption(sel_id, str(new_date), new_kwh, new_tariff, new_cat, new_notes)
                if ok:
                    st.success("Record updated.")
                    st.rerun()
                else:
                    st.error("Could not update record.")

            if delete_clicked:
                ok = db.delete_consumption(sel_id)
                if ok:
                    st.success("Record deleted.")
                    st.rerun()
                else:
                    st.error("Could not delete record.")

    # ── Tab 2: Monthly Summary Report ────────────────────────────────────────
    with tab_summary:
        monthly = db.get_monthly_summary()
        if monthly.empty:
            st.info("No consumption data available for monthly reports.")
        else:
            monthly = monthly.copy()
            monthly["estimated_bill"] = monthly["estimated_bill"].round(2)
            monthly["total_kwh"] = monthly["total_kwh"].round(1)
            monthly["avg_tariff"] = monthly["avg_tariff"].round(2)
            monthly["max_kwh"] = monthly["max_kwh"].round(1)
            monthly["min_kwh"] = monthly["min_kwh"].round(1)

            total_kwh_sum = float(monthly["total_kwh"].sum())
            total_bill_sum = float(monthly["estimated_bill"].sum())
            avg_monthly = float(monthly["total_kwh"].mean())

            summary_cards_html = (
                '<div class="ww-rep-grid">'
                '<div class="ww-rep-card">'
                '<p class="ww-rep-label">Total Consumption</p>'
                f'<div class="ww-rep-val">{total_kwh_sum:,.1f} kWh</div>'
                '</div>'
                '<div class="ww-rep-card">'
                '<p class="ww-rep-label">Total Est. Bill</p>'
                f'<div class="ww-rep-val">₹{total_bill_sum:,.0f}</div>'
                '</div>'
                '<div class="ww-rep-card">'
                '<p class="ww-rep-label">Months Covered</p>'
                f'<div class="ww-rep-val">{len(monthly)}</div>'
                '</div>'
                '<div class="ww-rep-card">'
                '<p class="ww-rep-label">Avg Monthly Usage</p>'
                f'<div class="ww-rep-val">{avg_monthly:,.1f} kWh</div>'
                '</div>'
                '</div>'
            )
            st.markdown(summary_cards_html, unsafe_allow_html=True)

            monthly_display = monthly[["month", "total_kwh", "avg_tariff", "records", "estimated_bill", "max_kwh", "min_kwh"]].copy()
            monthly_display["estimated_bill"] = monthly_display["estimated_bill"].round(0).astype(int)
            monthly_display.columns = [
                "Month",
                "Total Usage (kWh)",
                "Avg Tariff (₹/kWh)",
                "Records",
                "Est. Bill (₹)",
                "Peak (kWh)",
                "Lowest (kWh)",
            ]
            st.dataframe(monthly_display, width="stretch", hide_index=True)

            csv_bytes = dataframe_to_csv_bytes(monthly)
            st.download_button(
                "📥 Download Monthly Report (CSV)",
                data=csv_bytes,
                file_name="wattwise_monthly_summary.csv",
                mime="text/csv",
            )

    # ── Tab 3: Sample Data Management ────────────────────────────────────────
    with tab_sample:
        has_sample = db.has_sample_data()
        pill_cls = "loaded" if has_sample else "empty"
        pill_text = "Loaded" if has_sample else "Not Loaded"

        st.markdown(
            '<div class="ww-demo-card">'
            '<p class="ww-demo-title">Demonstration Dataset Status</p>'
            f'<span class="ww-demo-pill {pill_cls}">{pill_text}</span>'
            '</div>',
            unsafe_allow_html=True,
        )

        if has_sample:
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔄 Reload Sample Data", width="stretch"):
                    db.delete_all_sample_data()
                    c_ok, a_ok = sd.load_sample_data(db)
                    st.success(f"Reloaded {c_ok} consumption and {a_ok} appliance records.")
                    st.rerun()
            with col2:
                if st.button("🗑️ Remove Sample Data", type="secondary", width="stretch"):
                    ok = db.delete_all_sample_data()
                    if ok:
                        st.success("Sample data removed.")
                        st.rerun()
                    else:
                        st.error("Could not remove sample data.")
        else:
            if st.button("📥 Load Sample Data", width="stretch", type="primary"):
                c_ok, a_ok = sd.load_sample_data(db)
                if c_ok > 0:
                    st.success(f"Loaded {c_ok} consumption and {a_ok} appliance records.")
                    st.rerun()
                else:
                    st.error("Could not load sample data.")
