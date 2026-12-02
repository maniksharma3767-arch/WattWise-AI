"""
views/anomaly_detection.py — WattWise Unusual Consumption Detection Page
Consumer-friendly consumption monitoring highlighting unusually high spikes and unexpected drops.
"""

from __future__ import annotations

import os
import sys

import pandas as pd
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from anomaly_detector import MIN_RECORDS_FOR_IFOREST, detect_anomalies
from ui.components import page_header


SENSITIVITY_THRESHOLDS = {
    "Low Sensitivity": 2.4,
    "Medium Sensitivity": 1.8,
    "High Sensitivity": 1.3,
}


def _inject_anomaly_styles() -> None:
    """Inject lightweight card grid styles matching WattWise's design tokens."""
    st.markdown(
        """
        <style>
        .ww-anom-grid {
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 0.85rem;
            margin: 0.5rem 0 1.35rem;
        }
        .ww-anom-card {
            background: var(--ww-surface);
            border: 1px solid var(--ww-border);
            border-radius: var(--ww-radius-md);
            box-shadow: var(--ww-shadow);
            padding: 1rem 1.05rem;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            min-height: 118px;
            transition: transform .18s var(--ww-ease), box-shadow .18s var(--ww-ease);
        }
        .ww-anom-card:hover {
            box-shadow: var(--ww-shadow-hover);
            transform: translateY(-2px);
        }
        .ww-anom-label {
            color: var(--ww-text-muted);
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0.03em;
            text-transform: uppercase;
            margin: 0;
        }
        .ww-anom-val {
            color: var(--ww-text);
            font-size: clamp(1.3rem, 1.9vw, 1.65rem);
            font-weight: 760;
            letter-spacing: -0.03em;
            line-height: 1.2;
            margin: 0.35rem 0;
        }
        .ww-anom-sub {
            color: var(--ww-text-muted);
            font-size: 0.78rem;
            margin: 0;
        }
        .ww-anom-status-badge {
            display: inline-block;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
            padding: 0.25rem 0.65rem;
            width: fit-content;
            margin: 0.3rem 0;
        }
        .ww-anom-status-badge.active {
            background: var(--ww-success-soft);
            color: var(--ww-success);
        }
        .ww-anom-status-badge.limited {
            background: var(--ww-warning-soft);
            color: var(--ww-warning);
        }
        .ww-alert-item {
            background: var(--ww-surface);
            border: 1px solid var(--ww-border);
            border-left: 4px solid var(--ww-warning);
            border-radius: var(--ww-radius-md);
            box-shadow: var(--ww-shadow);
            padding: 1rem 1.15rem;
            margin-bottom: 0.75rem;
        }
        .ww-alert-item.high {
            border-left-color: var(--ww-danger);
        }
        .ww-alert-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.6rem;
            flex-wrap: wrap;
        }
        .ww-alert-title {
            color: var(--ww-text);
            font-size: 0.98rem;
            font-weight: 720;
            margin: 0;
        }
        .ww-alert-pill {
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
            padding: 0.24rem 0.65rem;
            white-space: nowrap;
        }
        .ww-alert-pill.high {
            background: var(--ww-danger-soft);
            color: var(--ww-danger);
        }
        .ww-alert-pill.low {
            background: var(--ww-warning-soft);
            color: var(--ww-warning);
        }
        .ww-alert-body {
            color: var(--ww-text);
            font-size: 0.88rem;
            line-height: 1.5;
            margin: 0.45rem 0 0.25rem;
        }
        .ww-alert-tip {
            color: var(--ww-text-muted);
            font-size: 0.83rem;
            line-height: 1.45;
            margin: 0;
        }
        /* Improved Detection Sensitivity typography, spacing, and pill-radio cards */
        section[data-testid="stMain"] [data-testid="stRadio"] [data-testid="stWidgetLabel"] {
            display: flex !important;
            align-items: center !important;
            gap: 0.4rem !important;
            margin-bottom: 0.35rem !important;
        }
        section[data-testid="stMain"] [data-testid="stRadio"] [data-testid="stWidgetLabel"] p {
            font-size: 1.1rem !important;
            font-weight: 700 !important;
            color: var(--ww-text) !important;
            line-height: 1.4 !important;
            margin: 0 !important;
        }
        section[data-testid="stMain"] [data-testid="stRadio"] [data-testid="stTooltipIcon"] {
            width: 1.15rem !important;
            height: 1.15rem !important;
            color: var(--ww-text-muted) !important;
            display: inline-flex !important;
            align-items: center !important;
        }
        section[data-testid="stMain"] [data-testid="stRadio"] [role="radiogroup"] {
            display: flex !important;
            flex-wrap: wrap !important;
            gap: 0.75rem !important;
            margin-top: 0.25rem !important;
            margin-bottom: 0.65rem !important;
        }
        section[data-testid="stMain"] [data-testid="stRadio"] label[data-baseweb="radio"] {
            display: inline-flex !important;
            align-items: center !important;
            gap: 0.5rem !important;
            background: var(--ww-surface) !important;
            border: 1.5px solid var(--ww-border-strong) !important;
            border-radius: 12px !important;
            padding: 0.6rem 1.05rem !important;
            margin: 0 !important;
            min-height: 44px !important;
            cursor: pointer !important;
            box-shadow: 0 1px 2px rgba(20, 27, 53, .04) !important;
            transition: all 0.18s var(--ww-ease) !important;
        }
        section[data-testid="stMain"] [data-testid="stRadio"] label[data-baseweb="radio"]:hover {
            border-color: var(--ww-primary) !important;
            background: var(--ww-surface-hover) !important;
        }
        section[data-testid="stMain"] [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {
            background: var(--ww-primary-soft) !important;
            border-color: var(--ww-primary) !important;
            box-shadow: 0 2px 10px rgba(79, 70, 229, 0.16) !important;
        }
        section[data-testid="stMain"] [data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child {
            display: flex !important;
            align-items: center !important;
            margin: 0 !important;
        }
        section[data-testid="stMain"] [data-testid="stRadio"] label[data-baseweb="radio"] p,
        section[data-testid="stMain"] [data-testid="stRadio"] label[data-baseweb="radio"] span {
            font-size: 1.03rem !important;
            font-weight: 600 !important;
            color: var(--ww-text) !important;
            line-height: 1.35 !important;
            margin: 0 !important;
        }
        section[data-testid="stMain"] [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) p {
            color: var(--ww-primary) !important;
            font-weight: 720 !important;
        }
        .ww-anom-intro {
            color: var(--ww-text);
            font-size: 1rem;
            line-height: 1.58;
            margin: 0.15rem 0 0.75rem;
        }
        @media (max-width: 1050px) {
            .ww-anom-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
        }
        @media (max-width: 600px) {
            .ww-anom-grid {
                grid-template-columns: 1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _highlight_status_row(row: pd.Series) -> list[str]:
    """Apply subtle warning/danger row tinting to unusual consumption rows."""
    status = str(row.get("Status", ""))
    if "High" in status:
        return ["background-color: rgba(239, 68, 68, 0.12); font-weight: 600;"] * len(row)
    if "Low" in status or "Unusual" in status:
        return ["background-color: rgba(245, 158, 11, 0.14); font-weight: 600;"] * len(row)
    return [""] * len(row)


def render_anomaly_detection() -> None:
    page_header(
        "🚨",
        "Unusual Consumption Detection",
        "Monitor your electricity consumption to identify unusual increases or decreases compared with your normal usage patterns.",
        badge="Consumption Monitoring",
    )
    _inject_anomaly_styles()

    st.markdown(
        '<p class="ww-anom-intro">'
        'WattWise compares each reading against your recent usage history to highlight unexpected spikes or drops. '
        'Receive alerts that help you understand changes in your electricity usage.'
        '</p>',
        unsafe_allow_html=True,
    )

    st.info(
        "Unusual consumption alerts identify readings that differ from your normal usage patterns. "
        "These alerts are intended to help you investigate possible changes in electricity consumption "
        "and do not necessarily indicate an electrical fault or electricity theft."
    )

    df = db.get_all_consumption()

    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        st.warning("No consumption data available. Please add records or load sample data from **Reports & Data**.")
        return

    cols_lower = {str(c).lower().strip(): c for c in df.columns}
    if "date" in cols_lower and cols_lower["date"] != "date":
        df = df.rename(columns={cols_lower["date"]: "date"})
    if "kwh" in cols_lower and cols_lower["kwh"] != "kwh":
        df = df.rename(columns={cols_lower["kwh"]: "kwh"})

    if "date" not in df.columns or "kwh" not in df.columns:
        st.warning("Consumption data must include date and usage (kWh) values.")
        return

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["kwh"] = pd.to_numeric(df["kwh"], errors="coerce")
    df = df.dropna(subset=["date", "kwh"])
    df = df[df["kwh"] >= 0].sort_values("date").reset_index(drop=True)
    n = len(df)

    if n < 3:
        st.warning(
            f"At least 3 valid consumption records are needed to monitor unusual usage "
            f"(currently {n} record(s) available). Please add more records from **Add Consumption Data**."
        )
        return

    # ── Simple Detection Sensitivity Control ─────────────────────────────────
    sensitivity = st.radio(
        "Detection Sensitivity",
        options=list(SENSITIVITY_THRESHOLDS.keys()),
        index=1,
        horizontal=True,
        help="Low flags only major changes; High flags smaller shifts from your typical usage.",
        key="anom_sensitivity_level",
    )
    z_thresh = SENSITIVITY_THRESHOLDS[sensitivity]

    result = detect_anomalies(df, method="combined", z_threshold_high=z_thresh, z_threshold_low=-z_thresh)

    if result["status"] == "insufficient_data":
        st.warning(
            f"More consumption records are needed to monitor unusual usage (currently {n} record(s)). "
            "Please add additional readings."
        )
        return
    if result["status"] == "missing_columns":
        st.warning(result["message"])
        return

    counts = result["counts"]
    full_df = result["full_df"]
    flagged_df = full_df[full_df["is_anomaly"]].copy().reset_index(drop=True)

    has_full_history = n >= MIN_RECORDS_FOR_IFOREST
    status_label = "Active" if has_full_history else "Limited History"
    status_cls = "active" if has_full_history else "limited"
    status_note = "Sufficient data available" if has_full_history else f"Add {MIN_RECORDS_FOR_IFOREST - n}+ more for full precision"

    # ── 5 Summary Cards ──────────────────────────────────────────────────────
    cards_html = (
        '<div class="ww-anom-grid">'
        '<div class="ww-anom-card">'
        '<p class="ww-anom-label">Records Analyzed</p>'
        f'<div class="ww-anom-val">{counts["total_records"]}</div>'
        '<p class="ww-anom-sub">Readings checked</p>'
        '</div>'
        '<div class="ww-anom-card">'
        '<p class="ww-anom-label">Unusual Usage Detected</p>'
        f'<div class="ww-anom-val">{counts["total_anomalies"]}</div>'
        '<p class="ww-anom-sub">Total alerts found</p>'
        '</div>'
        '<div class="ww-anom-card">'
        '<p class="ww-anom-label">High Consumption Alerts</p>'
        f'<div class="ww-anom-val">{counts["high_alerts"]}</div>'
        '<p class="ww-anom-sub">Unusually high readings</p>'
        '</div>'
        '<div class="ww-anom-card">'
        '<p class="ww-anom-label">Low Consumption Alerts</p>'
        f'<div class="ww-anom-val">{counts["low_alerts"]}</div>'
        '<p class="ww-anom-sub">Unusually low readings</p>'
        '</div>'
        '<div class="ww-anom-card">'
        '<p class="ww-anom-label">Detection Status</p>'
        f'<span class="ww-anom-status-badge {status_cls}">{status_label}</span>'
        f'<p class="ww-anom-sub">{status_note}</p>'
        '</div>'
        '</div>'
    )
    st.markdown(cards_html, unsafe_allow_html=True)

    # ── Consumption History & Status Table ───────────────────────────────────
    st.subheader("Consumption History & Status")

    def _format_status(alert_type: str) -> str:
        if alert_type == "High Usage":
            return "Unusual (High)"
        if alert_type == "Low Usage":
            return "Unusual (Low)"
        return "Normal"

    overview_df = pd.DataFrame(
        {
            "Date": pd.to_datetime(full_df["date"]).dt.strftime("%d %b %Y"),
            "Actual Consumption": full_df["kwh"].map(lambda v: f"{v:,.1f} kWh"),
            "Status": full_df["alert_type"].map(_format_status),
        }
    )
    styled_overview = overview_df.style.apply(_highlight_status_row, axis=1)
    st.dataframe(styled_overview, width="stretch", hide_index=True)

    st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

    # ── Unusual Usage Alerts Details ─────────────────────────────────────────
    st.subheader(f"Unusual Usage Alerts ({len(flagged_df)})")

    if flagged_df.empty:
        st.success("No unusual consumption detected. All analyzed readings fall within your expected usage patterns.")
    else:
        for _, row in flagged_df.iterrows():
            is_high = row["alert_type"] == "High Usage"
            card_cls = "high" if is_high else ""
            pill_cls = "high" if is_high else "low"
            pill_text = "High Consumption" if is_high else "Low Consumption"
            date_str = pd.to_datetime(row["date"]).strftime("%A, %d %B %Y")
            kwh_val = float(row["kwh"])
            typical_val = float(row.get("roll_mean", kwh_val))
            dev_pct = abs(float(row.get("deviation_pct", 0.0)))
            direction_word = "higher than" if kwh_val >= typical_val else "lower than"
            tip_text = (
                "Suggested check: Review high-power appliances, extended cooling/heating usage, or overlapping billing entries."
                if is_high
                else "Suggested check: Verify whether this reading covers a partial period, reduced occupancy, or turned-off appliances."
            )

            alert_html = (
                f'<div class="ww-alert-item {card_cls}">'
                '<div class="ww-alert-top">'
                f'<p class="ww-alert-title">{kwh_val:,.1f} kWh on {date_str}</p>'
                f'<span class="ww-alert-pill {pill_cls}">{pill_text}</span>'
                '</div>'
                f'<p class="ww-alert-body">This reading is <strong>{dev_pct:.1f}% {direction_word}</strong> your recent typical average of <strong>{typical_val:,.1f} kWh</strong>.</p>'
                f'<p class="ww-alert-tip">{tip_text}</p>'
                '</div>'
            )
            st.markdown(alert_html, unsafe_allow_html=True)
