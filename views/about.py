"""WattWise product overview."""

import os
import sys

import pandas as pd
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import database as db
from data_processor import compute_kpi
from ui.components import page_header
from ui.icons import lucide_svg


FUTURE_ENHANCEMENTS = [
    (
        "clock",
        "Daily and Hourly Consumption Tracking",
        "Enable users to monitor electricity consumption at daily and hourly intervals, providing more detailed insights into usage patterns.",
    ),
    (
        "gauge",
        "Smart-Meter and Utility API Integration",
        "Integrate with smart meters and utility providers to automatically retrieve electricity consumption data and reduce manual data entry.",
    ),
    (
        "bell",
        "Email/SMS Anomaly and High-Usage Alerts",
        "Notify users through email and SMS when unusual consumption patterns or unusually high electricity usage are detected.",
    ),
    (
        "cloud",
        "Multi-User Authentication and Cloud Persistence",
        "Introduce secure user accounts, personalized dashboards and reliable cloud-based data storage to support multiple users.",
    ),
    (
        "sun",
        "Solar Generation and Grid-Offset Calculations",
        "Track solar energy generation and calculate electricity consumption, solar contribution and energy exchanged with the grid.",
    ),
    (
        "file-text",
        "PDF Report Export",
        "Allow users to generate and download detailed electricity consumption reports, analytics and usage summaries in PDF format.",
    ),
]


def _card(icon: str, title: str, description: str, roadmap: bool = False) -> str:
    """Return a small presentational card for static product information."""
    kind = "ww-roadmap-item" if roadmap else "ww-capability"
    icon_class = "ww-roadmap-icon" if roadmap else "ww-capability-icon"
    return f"""
<article class="{kind}">
  <span class="{icon_class}">{icon}</span>
  <h3>{title}</h3>
  <p>{description}</p>
</article>"""


def render_about() -> None:
    """Render a concise, data-aware product overview."""
    page_header(
        "info",
        "About WattWise",
        "Energy intelligence that turns household usage into clearer decisions.",
        badge="Private by design",
    )

    st.markdown(
        """
<section class="ww-about-hero">
  <div class="ww-eyebrow">Energy intelligence, made approachable</div>
  <h1>See the patterns behind every electricity bill.</h1>
  <p>WattWise helps you track consumption, understand costs, identify unusual changes,
  and make more informed energy decisions — all from your own records.</p>
</section>
""",
        unsafe_allow_html=True,
    )

    consumption_df = db.get_all_consumption()
    appliance_df = db.get_all_appliances()

    if consumption_df.empty:
        st.markdown(
            "<p class='ww-about-note'>Add a consumption record or load the optional sample data to start building a personal energy view.</p>",
            unsafe_allow_html=True,
        )
        total_kwh = total_bill = 0.0
        record_count = 0
    else:
        consumption_df["date"] = pd.to_datetime(consumption_df["date"])
        kpi = compute_kpi(consumption_df)
        total_kwh = kpi["total_kwh"]
        total_bill = kpi["total_bill"]
        record_count = kpi["record_count"]

    metrics = st.columns(4)
    metrics[0].metric("Tracked consumption", f"{total_kwh:,.1f} kWh")
    metrics[1].metric("Estimated energy cost", f"₹{total_bill:,.0f}")
    metrics[2].metric("Consumption records", f"{record_count:,}")
    metrics[3].metric("Appliances profiled", f"{len(appliance_df):,}")

    st.markdown(
        f"""
<div class="ww-section-heading">
  <h2>What WattWise helps you do</h2>
  <span>Practical insight from the data you provide</span>
</div>
<section class="ww-capabilities-grid">
  <article class="ww-capability">
    <span class="ww-capability-icon">{lucide_svg("trending-up", size=18)}</span>
    <h3>Follow consumption over time</h3>
    <p>Record readings or import a CSV to reveal trends, seasonal shifts, and month-to-month changes.</p>
  </article>
  <article class="ww-capability">
    <span class="ww-capability-icon">{lucide_svg("receipt", size=18)}</span>
    <h3>Understand estimated costs</h3>
    <p>Compare simple rates or progressive slabs and see how usage influences an estimated bill.</p>
  </article>
  <article class="ww-capability">
    <span class="ww-capability-icon">{lucide_svg("activity", size=18)}</span>
    <h3>Spot unexpected usage</h3>
    <p>Usage monitoring highlights periods that differ noticeably from recent consumption patterns.</p>
  </article>
  <article class="ww-capability">
    <span class="ww-capability-icon">{lucide_svg("calendar", size=18)}</span>
    <h3>Plan the next billing cycle</h3>
    <p>Forecasting offers a next-period estimate when enough historical information is available.</p>
  </article>
  <article class="ww-capability">
    <span class="ww-capability-icon">{lucide_svg("plug", size=18)}</span>
    <h3>Find appliance loads</h3>
    <p>Model everyday appliances by power and duration to identify the largest likely energy contributors.</p>
  </article>
  <article class="ww-capability">
    <span class="ww-capability-icon">{lucide_svg("sparkles", size=18)}</span>
    <h3>Act on relevant guidance</h3>
    <p>Prioritized recommendations combine your recorded usage and appliance information into next steps.</p>
  </article>
</section>
""",
        unsafe_allow_html=True,
    )

    future_cards_html = "\n".join(
        f"""  <article class="ww-future-card">
    <div class="ww-future-card-top">
      <span class="ww-future-icon">{lucide_svg(icon_name, size=18)}</span>
      <span class="ww-future-badge">Planned</span>
    </div>
    <h3>{title}</h3>
    <p>{description}</p>
  </article>"""
        for icon_name, title, description in FUTURE_ENHANCEMENTS
    )
    st.markdown(
        f"""
<section class="ww-future-section" aria-labelledby="ww-future-heading">
  <div class="ww-future-header">
    <h2 id="ww-future-heading">Future Enhancements</h2>
    <p>What's next for WattWise? Explore the upcoming features planned to make energy monitoring smarter, more accessible and more insightful.</p>
  </div>
  <div class="ww-future-grid">
{future_cards_html}
  </div>
</section>
""",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
<div class="ww-section-heading">
  <h2>Coming soon</h2>
  <span>Planned ways to make energy planning more proactive</span>
</div>
<section class="ww-roadmap-grid">
  <article class="ww-roadmap-item">
    <span class="ww-roadmap-icon">{lucide_svg("sun", size=18)}</span>
    <h3>Solar savings explorer</h3>
    <p>Estimate rooftop solar potential, payback, and the impact of offsetting household consumption.</p>
  </article>
  <article class="ww-roadmap-item">
    <span class="ww-roadmap-icon">{lucide_svg("target", size=18)}</span>
    <h3>Energy goals</h3>
    <p>Set a monthly usage or budget target and follow progress before the billing period closes.</p>
  </article>
  <article class="ww-roadmap-item">
    <span class="ww-roadmap-icon">{lucide_svg("bell", size=18)}</span>
    <h3>Smarter alerts</h3>
    <p>Receive earlier warnings when recorded patterns indicate a potential bill surprise.</p>
  </article>
</section>
<aside class="ww-about-callout">
  <div class="ww-about-callout-icon" aria-hidden="true">
    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
      <rect x="9" y="11" width="6" height="5" rx="1"></rect>
      <path d="M10 11V9a2 2 0 1 1 4 0v2"></path>
    </svg>
  </div>
  <div class="ww-about-callout-content">
    <strong>Your data stays local.</strong>
    <p>WattWise stores the information you enter on this installation and does not require a cloud account to provide its core analysis.</p>
  </div>
</aside>
""",
        unsafe_allow_html=True,
    )
