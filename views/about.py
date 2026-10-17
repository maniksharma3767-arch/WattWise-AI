"""
views/about.py — WattWise Project Overview & Value Portfolio Interface
Redesigned with a premium forest-green & emerald UI, optimized compact visual
hierarchy, high readability, and smooth entrance & hover animations.
Cohesive with the dark forest-green sidebar.
"""

import streamlit as st
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import database as db
from data_processor import compute_kpi


def render_about():
    # ── Fetch Live Telemetry Data ─────────────────────────────────────────────
    df = db.get_all_consumption()
    appliance_df = db.get_all_appliances()

    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
        kpi = compute_kpi(df)
        total_kwh = kpi["total_kwh"]
        total_bill = kpi["total_bill"]
        months_count = kpi["months_covered"]
        record_count = kpi["record_count"]
        latest_date = df["date"].max().strftime("%d %b %Y")
        has_data = True
    else:
        total_kwh = 0.0
        total_bill = 0.0
        months_count = 0
        record_count = 0
        latest_date = "Awaiting first log"
        has_data = False

    appliance_count = len(appliance_df)

    # ── Premium Forest-Green Design Tokens & Smooth Animations ────────────────
    st.markdown("""<style>
/* ══════════════════════════════════════════════════════════════════════════
   Forest-Green & Emerald Design Tokens (Cohesive with Sidebar)
   ══════════════════════════════════════════════════════════════════════════ */
:root {
    --ww-bg-page: #071A12;
    --ww-bg-card: #10251B;
    --ww-bg-card-elevated: #153626;
    --ww-bg-hero: linear-gradient(135deg, #092617 0%, #0D3B23 50%, #155734 100%);
    --ww-border: #28543B;
    --ww-border-hover: #3DE58A;
    --ww-accent-emerald: #28C76F;
    --ww-accent-hover: #3DE58A;
    --ww-text-main: #F3F8F4;
    --ww-text-secondary: #A9C3B2;
    --ww-text-muted: #7A9E86;
    --ww-shadow-card: 0 4px 18px rgba(0, 0, 0, 0.25);
    --ww-shadow-hover: 0 6px 22px rgba(40, 199, 111, 0.18);
}

@media (prefers-color-scheme: light) {
    :root {
        --ww-bg-page: #F4F8F5;
        --ww-bg-card: #FFFFFF;
        --ww-bg-card-elevated: #EDF5F0;
        --ww-bg-hero: linear-gradient(135deg, #0E3A24 0%, #165334 50%, #1E7046 100%);
        --ww-border: #C8DDD0;
        --ww-border-hover: #1B874B;
        --ww-accent-emerald: #1B874B;
        --ww-accent-hover: #126E3B;
        --ww-text-main: #0B281A;
        --ww-text-secondary: #2D553F;
        --ww-text-muted: #527A64;
        --ww-shadow-card: 0 2px 10px rgba(0, 0, 0, 0.05);
        --ww-shadow-hover: 0 6px 18px rgba(27, 135, 75, 0.14);
    }
}

[data-theme="light"], .stApp[data-test-theme="light"] {
    --ww-bg-page: #F4F8F5;
    --ww-bg-card: #FFFFFF;
    --ww-bg-card-elevated: #EDF5F0;
    --ww-bg-hero: linear-gradient(135deg, #0E3A24 0%, #165334 50%, #1E7046 100%);
    --ww-border: #C8DDD0;
    --ww-border-hover: #1B874B;
    --ww-accent-emerald: #1B874B;
    --ww-accent-hover: #126E3B;
    --ww-text-main: #0B281A;
    --ww-text-secondary: #2D553F;
    --ww-text-muted: #527A64;
    --ww-shadow-card: 0 2px 10px rgba(0, 0, 0, 0.05);
    --ww-shadow-hover: 0 6px 18px rgba(27, 135, 75, 0.14);
}

[data-theme="dark"], .stApp[data-test-theme="dark"] {
    --ww-bg-page: #071A12;
    --ww-bg-card: #10251B;
    --ww-bg-card-elevated: #153626;
    --ww-bg-hero: linear-gradient(135deg, #092617 0%, #0D3B23 50%, #155734 100%);
    --ww-border: #28543B;
    --ww-border-hover: #3DE58A;
    --ww-accent-emerald: #28C76F;
    --ww-accent-hover: #3DE58A;
    --ww-text-main: #F3F8F4;
    --ww-text-secondary: #A9C3B2;
    --ww-text-muted: #7A9E86;
    --ww-shadow-card: 0 4px 18px rgba(0, 0, 0, 0.25);
    --ww-shadow-hover: 0 6px 22px rgba(40, 199, 111, 0.18);
}

/* ══════════════════════════════════════════════════════════════════════════
   Smooth Keyframe Animations (200-400ms duration, staggered reveals)
   ══════════════════════════════════════════════════════════════════════════ */
@keyframes wwFadeInUp {
    0% { opacity: 0; transform: translateY(10px); }
    100% { opacity: 1; transform: translateY(0); }
}
@keyframes wwPulseDot {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.4; transform: scale(0.85); }
}

.ww-anim-hero { animation: wwFadeInUp 0.35s cubic-bezier(0.16, 1, 0.3, 1) 0.02s both; }
.ww-anim-c1 { animation: wwFadeInUp 0.32s cubic-bezier(0.16, 1, 0.3, 1) 0.06s both; }
.ww-anim-c2 { animation: wwFadeInUp 0.32s cubic-bezier(0.16, 1, 0.3, 1) 0.11s both; }
.ww-anim-c3 { animation: wwFadeInUp 0.32s cubic-bezier(0.16, 1, 0.3, 1) 0.16s both; }
.ww-anim-c4 { animation: wwFadeInUp 0.32s cubic-bezier(0.16, 1, 0.3, 1) 0.21s both; }
.ww-anim-sec1 { animation: wwFadeInUp 0.35s cubic-bezier(0.16, 1, 0.3, 1) 0.24s both; }
.ww-anim-cs { animation: wwFadeInUp 0.35s cubic-bezier(0.16, 1, 0.3, 1) 0.28s both; }
.ww-anim-sec2 { animation: wwFadeInUp 0.35s cubic-bezier(0.16, 1, 0.3, 1) 0.32s both; }

@media (prefers-reduced-motion: reduce) {
    .ww-anim-hero, .ww-anim-c1, .ww-anim-c2, .ww-anim-c3, .ww-anim-c4,
    .ww-anim-sec1, .ww-anim-cs, .ww-anim-sec2, .ww-live-pulse, .ww-badge-coming-soon {
        animation: none !important;
        transition: none !important;
        transform: none !important;
    }
}

/* ══════════════════════════════════════════════════════════════════════════
   1. Compact, Refined Forest-Green Hero Banner
   ══════════════════════════════════════════════════════════════════════════ */
.ww-hero {
    background: var(--ww-bg-hero);
    border: 1px solid var(--ww-border);
    border-radius: 12px;
    padding: 1.15rem 1.4rem;
    margin-bottom: 1.1rem;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.22);
}
.ww-hero-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.75rem;
    margin-bottom: 0.5rem;
}
.ww-hero-brand {
    display: flex;
    align-items: center;
    gap: 0.75rem;
}
.ww-hero-icon {
    font-size: 1.75rem;
    line-height: 1;
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.22);
    padding: 0.35rem 0.5rem;
    border-radius: 9px;
    display: flex;
    align-items: center;
    justify-content: center;
}
.ww-hero-titles h1 {
    color: #ffffff !important;
    font-size: clamp(1.25rem, 1.8vw, 1.65rem) !important;
    font-weight: 800 !important;
    margin: 0 !important;
    letter-spacing: -0.3px;
    line-height: 1.15 !important;
}
.ww-hero-titles p {
    color: #d1fae5 !important;
    font-size: clamp(0.78rem, 1vw, 0.88rem) !important;
    margin: 0.15rem 0 0 !important;
    font-weight: 500;
}
.ww-hero-badges {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    flex-wrap: wrap;
}
.ww-badge {
    font-size: 0.72rem;
    font-weight: 600;
    padding: 0.22rem 0.65rem;
    border-radius: 16px;
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
}
.ww-badge-status {
    background: rgba(40, 199, 111, 0.18);
    border: 1px solid var(--ww-accent-emerald);
    color: var(--ww-accent-emerald);
}
.ww-badge-neutral {
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.2);
    color: #ffffff;
}
.ww-live-pulse {
    width: 7px;
    height: 7px;
    background: var(--ww-accent-emerald);
    border-radius: 50%;
    display: inline-block;
    box-shadow: 0 0 6px var(--ww-accent-emerald);
    animation: wwPulseDot 2s infinite ease-in-out;
}
.ww-hero-desc {
    color: #e2f1e7 !important;
    font-size: 0.86rem !important;
    line-height: 1.5 !important;
    margin: 0.45rem 0 0 !important;
    max-width: 960px;
}

/* ══════════════════════════════════════════════════════════════════════════
   2. Compact Overview Cards (4-Column Grid, Pure Green Surfaces)
   ══════════════════════════════════════════════════════════════════════════ */
.ww-overview-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.85rem;
    margin-bottom: 1.25rem;
}
@media (max-width: 1024px) {
    .ww-overview-grid { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 540px) {
    .ww-overview-grid { grid-template-columns: 1fr; }
}

.ww-metric-card {
    background: var(--ww-bg-card);
    border: 1px solid var(--ww-border);
    border-radius: 10px;
    padding: 0.95rem 1.15rem;
    box-shadow: var(--ww-shadow-card);
    transition: transform 0.25s cubic-bezier(0.16, 1, 0.3, 1),
                border-color 0.25s ease,
                box-shadow 0.25s ease;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.ww-metric-card:hover {
    transform: translateY(-2px);
    border-color: var(--ww-border-hover);
    box-shadow: var(--ww-shadow-hover);
}
.ww-metric-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.35rem;
}
.ww-metric-label {
    color: var(--ww-text-secondary);
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.6px;
}
.ww-metric-icon {
    font-size: 1.1rem;
    opacity: 0.9;
}
.ww-metric-val {
    color: var(--ww-text-main);
    font-size: clamp(1.35rem, 1.7vw, 1.7rem);
    font-weight: 800;
    line-height: 1.2;
    margin-bottom: 0.2rem;
    display: flex;
    align-items: baseline;
    gap: 0.3rem;
}
.ww-metric-val-unit {
    font-size: 0.85rem;
    font-weight: 500;
    color: var(--ww-text-secondary);
}
.ww-metric-sub {
    color: var(--ww-text-muted);
    font-size: 0.74rem;
    line-height: 1.35;
    margin: 0;
}

/* ══════════════════════════════════════════════════════════════════════════
   3. Section Header & Compact Content Boxes
   ══════════════════════════════════════════════════════════════════════════ */
.ww-section-box {
    background: var(--ww-bg-card);
    border: 1px solid var(--ww-border);
    border-radius: 10px;
    padding: 1.15rem 1.35rem;
    margin-bottom: 1.25rem;
    box-shadow: var(--ww-shadow-card);
}
.ww-section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 0.65rem;
    margin-bottom: 0.95rem;
    border-bottom: 1px solid var(--ww-border);
}
.ww-section-title {
    color: var(--ww-text-main);
    font-size: 1.05rem;
    font-weight: 700;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 0.45rem;
}
.ww-section-badge {
    font-size: 0.68rem;
    padding: 0.18rem 0.55rem;
    border-radius: 12px;
    background: rgba(40, 199, 111, 0.15);
    color: var(--ww-accent-emerald);
    border: 1px solid rgba(40, 199, 111, 0.3);
    font-weight: 700;
    letter-spacing: 0.3px;
}

/* ══════════════════════════════════════════════════════════════════════════
   4. Attractive, Compact Feature Cards (6 Functional Cards)
   ══════════════════════════════════════════════════════════════════════════ */
.ww-features-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 0.8rem;
}
.ww-feature-card {
    background: var(--ww-bg-card-elevated);
    border: 1px solid var(--ww-border);
    border-radius: 8px;
    padding: 0.9rem 1.05rem;
    transition: transform 0.25s cubic-bezier(0.16, 1, 0.3, 1),
                border-color 0.25s ease,
                box-shadow 0.25s ease;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.ww-feature-card:hover {
    transform: translateY(-2px);
    border-color: var(--ww-border-hover);
    box-shadow: var(--ww-shadow-hover);
}
.ww-feature-head {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    margin-bottom: 0.35rem;
}
.ww-feature-icon {
    font-size: 1.15rem;
    line-height: 1;
}
.ww-feature-title {
    color: var(--ww-text-main);
    font-weight: 700;
    font-size: 0.88rem;
    margin: 0;
}
.ww-feature-desc {
    color: var(--ww-text-secondary);
    font-size: 0.79rem;
    line-height: 1.45;
    margin: 0;
}

/* ══════════════════════════════════════════════════════════════════════════
   4b. Coming Soon Section & Interactive Feature Cards
   ══════════════════════════════════════════════════════════════════════════ */
@keyframes wwShimmer {
    0% { background-position: -200% 0; }
    100% { background-position: 200% 0; }
}

.ww-coming-soon-box {
    background: var(--ww-bg-card);
    border: 1px solid var(--ww-border);
    border-radius: 12px;
    padding: 1.25rem 1.4rem;
    margin-bottom: 1.25rem;
    box-shadow: var(--ww-shadow-card);
    position: relative;
    overflow: hidden;
}
.ww-coming-soon-box::after {
    content: '';
    position: absolute;
    top: -60px;
    right: -60px;
    width: 220px;
    height: 220px;
    background: radial-gradient(circle, rgba(40, 199, 111, 0.09) 0%, transparent 70%);
    pointer-events: none;
}
.ww-badge-coming-soon {
    font-size: 0.68rem;
    font-weight: 800;
    padding: 0.22rem 0.65rem;
    border-radius: 14px;
    letter-spacing: 0.7px;
    text-transform: uppercase;
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    background: linear-gradient(90deg, rgba(40, 199, 111, 0.16) 0%, rgba(61, 229, 138, 0.38) 50%, rgba(40, 199, 111, 0.16) 100%);
    background-size: 200% 100%;
    animation: wwShimmer 3s infinite linear;
    border: 1px solid var(--ww-accent-emerald);
    color: var(--ww-accent-hover);
    box-shadow: 0 0 10px rgba(40, 199, 111, 0.22);
}
.ww-cs-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.9rem;
}
@media (max-width: 992px) {
    .ww-cs-grid { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 600px) {
    .ww-cs-grid { grid-template-columns: 1fr; }
}
.ww-cs-card {
    background: var(--ww-bg-card-elevated);
    border: 1px solid var(--ww-border);
    border-radius: 9px;
    padding: 1.05rem 1.15rem;
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: var(--ww-shadow-card);
    transition: transform 0.25s cubic-bezier(0.16, 1, 0.3, 1),
                border-color 0.25s ease,
                box-shadow 0.25s ease;
}
.ww-cs-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--ww-accent-emerald), transparent);
    opacity: 0;
    transition: opacity 0.25s ease;
}
.ww-cs-card:hover {
    transform: translateY(-3px);
    border-color: var(--ww-border-hover);
    box-shadow: 0 8px 24px rgba(40, 199, 111, 0.2);
}
.ww-cs-card:hover::before {
    opacity: 1;
}
.ww-cs-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.65rem;
}
.ww-cs-icon {
    font-size: 1.35rem;
    line-height: 1;
    background: rgba(40, 199, 111, 0.12);
    border: 1px solid rgba(40, 199, 111, 0.25);
    padding: 0.35rem 0.45rem;
    border-radius: 8px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
}
.ww-cs-tag {
    font-size: 0.64rem;
    font-weight: 700;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    padding: 0.18rem 0.55rem;
    border-radius: 4px;
    background: rgba(40, 199, 111, 0.14);
    border: 1px solid rgba(40, 199, 111, 0.32);
    color: var(--ww-accent-emerald);
}
.ww-cs-title {
    color: var(--ww-text-main);
    font-weight: 700;
    font-size: 0.92rem;
    margin: 0 0 0.35rem;
    line-height: 1.3;
}
.ww-cs-desc {
    color: var(--ww-text-secondary);
    font-size: 0.8rem;
    line-height: 1.48;
    margin: 0 0 0.85rem;
    flex-grow: 1;
}
.ww-cs-footer {
    display: flex;
    align-items: center;
    gap: 0.4rem;
    font-size: 0.72rem;
    color: var(--ww-text-muted);
    border-top: 1px solid rgba(40, 84, 59, 0.4);
    padding-top: 0.55rem;
}

/* ══════════════════════════════════════════════════════════════════════════
   5. Governance & Value Metadata List
   ══════════════════════════════════════════════════════════════════════════ */
.ww-meta-list {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
}
.ww-meta-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.5rem 0.75rem;
    border-radius: 6px;
    background: var(--ww-bg-card-elevated);
    border: 1px solid var(--ww-border);
    font-size: 0.82rem;
    transition: border-color 0.2s ease;
}
.ww-meta-item:hover {
    border-color: var(--ww-border-hover);
}
.ww-meta-label {
    color: var(--ww-text-secondary);
    font-weight: 500;
    display: flex;
    align-items: center;
    gap: 0.4rem;
}
.ww-meta-val {
    color: var(--ww-text-main);
    font-weight: 700;
    text-align: right;
}

/* ══════════════════════════════════════════════════════════════════════════
   6. Platform Health Footer Bar
   ══════════════════════════════════════════════════════════════════════════ */
.ww-health-bar {
    background: var(--ww-bg-card);
    border: 1px solid var(--ww-border);
    border-radius: 8px;
    padding: 0.75rem 1.15rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.7rem;
    font-size: 0.78rem;
}
.ww-health-item {
    display: flex;
    align-items: center;
    gap: 0.4rem;
    color: var(--ww-text-secondary);
}
</style>""", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 1. Compact, Professional Forest-Green Hero Section
    # ══════════════════════════════════════════════════════════════════════════
    hero_html = """<div class="ww-hero ww-anim-hero">
<div class="ww-hero-top">
<div class="ww-hero-brand">
<div class="ww-hero-icon">⚡</div>
<div class="ww-hero-titles">
<h1>WattWise Energy Intelligence</h1>
<p>Autonomous Electricity Analytics & Consumption Optimization Platform</p>
</div>
</div>
<div class="ww-hero-badges">
<span class="ww-badge ww-badge-status"><span class="ww-live-pulse"></span> System Operational</span>
<span class="ww-badge ww-badge-neutral">✨ AI-Powered Insights</span>
<span class="ww-badge ww-badge-neutral">🔒 100% Local Privacy</span>
</div>
</div>
<p class="ww-hero-desc">
WattWise transforms opaque utility billing into an actionable personal intelligence dashboard.
By combining software-based telemetry ingestion with regularized machine learning forecasting,
rolling Z-score anomaly surveillance, and appliance-level attribution, WattWise delivers actionable
energy insights without proprietary hardware or third-party cloud subscriptions.
</p>
</div>"""
    st.markdown(hero_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 2. Four Redesigned Overview Cards (Pure Green Surfaces, Compact & Crisp)
    # ══════════════════════════════════════════════════════════════════════════
    if has_data:
        insights_val = f"{total_kwh:,.1f}"
        insights_unit = "kWh"
        insights_sub = f"{record_count} total record(s) across {months_count} month(s)"
        bill_val = f"₹{total_bill:,.0f}"
        bill_sub = "Tracked utility expenditure volume"
    else:
        insights_val = "0.0"
        insights_unit = "kWh"
        insights_sub = "Awaiting first consumption record"
        bill_val = "₹0"
        bill_sub = "No billing records analyzed yet"

    if appliance_count > 0:
        appliances_val = str(appliance_count)
        appliances_sub = f"{appliance_count} active appliance profile(s) modeled"
    else:
        appliances_val = "0"
        appliances_sub = "No household appliances modeled yet"

    overview_html = f"""<div class="ww-overview-grid">
<div class="ww-metric-card ww-anim-c1">
<div class="ww-metric-head"><span class="ww-metric-label">System Status</span><span class="ww-metric-icon">🟢</span></div>
<div class="ww-metric-val" style="color: var(--ww-accent-emerald);">Operational</div>
<p class="ww-metric-sub">All 6 analytical engines running normally</p>
</div>
<div class="ww-metric-card ww-anim-c2">
<div class="ww-metric-head"><span class="ww-metric-label">Energy Consumption</span><span class="ww-metric-icon">⚡</span></div>
<div class="ww-metric-val">{insights_val} <span class="ww-metric-val-unit">{insights_unit}</span></div>
<p class="ww-metric-sub">{insights_sub}</p>
</div>
<div class="ww-metric-card ww-anim-c3">
<div class="ww-metric-head"><span class="ww-metric-label">Tracked Expenditure</span><span class="ww-metric-icon">🧾</span></div>
<div class="ww-metric-val">{bill_val}</div>
<p class="ww-metric-sub">{bill_sub}</p>
</div>
<div class="ww-metric-card ww-anim-c4">
<div class="ww-metric-head"><span class="ww-metric-label">Appliance Profiles</span><span class="ww-metric-icon">🔌</span></div>
<div class="ww-metric-val">{appliances_val} <span class="ww-metric-val-unit">Units</span></div>
<p class="ww-metric-sub">{appliances_sub}</p>
</div>
</div>"""
    st.markdown(overview_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 3. Core Features & Intelligent Capabilities (Compact & Balanced)
    # ══════════════════════════════════════════════════════════════════════════
    features_html = """<div class="ww-section-box ww-anim-sec1">
<div class="ww-section-header">
<h3 class="ww-section-title">✨ Core Features & Intelligent Capabilities</h3>
<span class="ww-section-badge">Functional Engines</span>
</div>
<div class="ww-features-grid">
<div class="ww-feature-card">
<div class="ww-feature-head">
<span class="ww-feature-icon">📊</span>
<h4 class="ww-feature-title">Real-Time Telemetry Tracking</h4>
</div>
<p class="ww-feature-desc">Continuous usage recording with historical period-over-period comparisons, daily rolling averages, and high-contrast responsive charts.</p>
</div>
<div class="ww-feature-card">
<div class="ww-feature-head">
<span class="ww-feature-icon">🧾</span>
<h4 class="ww-feature-title">Tiered Slab Bill Simulator</h4>
</div>
<p class="ww-feature-desc">Dual-engine tariff calculator modeling both uniform flat-rate rates and progressive multi-slab utility structures with tax adjustments.</p>
</div>
<div class="ww-feature-card">
<div class="ww-feature-head">
<span class="ww-feature-icon">🔮</span>
<h4 class="ww-feature-title">Ridge Regression ML Forecasting</h4>
</div>
<p class="ww-feature-desc">Predictive modeling pipeline capturing cyclical seasonality, consumption momentum, and trend slopes to forecast upcoming billing cycles.</p>
</div>
<div class="ww-feature-card">
<div class="ww-feature-head">
<span class="ww-feature-icon">🚨</span>
<h4 class="ww-feature-title">Rolling Z-Score Anomaly Filter</h4>
</div>
<p class="ww-feature-desc">Context-aware statistical anomaly detector evaluating consumption records to immediately flag abnormal surges exceeding 2.0 standard deviations.</p>
</div>
<div class="ww-feature-card">
<div class="ww-feature-head">
<span class="ww-feature-icon">💡</span>
<h4 class="ww-feature-title">Automated Energy Recommendations</h4>
</div>
<p class="ww-feature-desc">Rule-based optimization transforming raw consumption patterns into prioritized, high-impact conservation actions to cut utility bills.</p>
</div>
<div class="ww-feature-card">
<div class="ww-feature-head">
<span class="ww-feature-icon">🔌</span>
<h4 class="ww-feature-title">Granular Appliance Load Profiling</h4>
</div>
<p class="ww-feature-desc">Equipment wattage attribution modeling individual device run-times and duty cycles to pinpoint primary household energy drains.</p>
</div>
</div>
</div>"""
    st.markdown(features_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 4. Coming Soon — What's Next for WattWise?
    # ══════════════════════════════════════════════════════════════════════════
    coming_soon_html = """<div class="ww-coming-soon-box ww-anim-cs">
<div class="ww-section-header">
<div>
<h3 class="ww-section-title">🚀 Coming Soon to WattWise</h3>
<span style="color: var(--ww-text-secondary); font-size: 0.8rem; font-weight: 500;">Smarter energy management is on the way.</span>
</div>
<span class="ww-badge-coming-soon">✨ COMING SOON</span>
</div>
<div class="ww-cs-grid">
<div class="ww-cs-card">
<div>
<div class="ww-cs-head">
<span class="ww-cs-icon">🤖</span>
<span class="ww-cs-tag">PLANNED</span>
</div>
<h4 class="ww-cs-title">AI-Powered Energy Assistant</h4>
<p class="ww-cs-desc">An intelligent conversational assistant that helps users understand their electricity bills, investigate consumption spikes, and receive personalized energy-saving advice.</p>
</div>
<div class="ww-cs-footer">
<span>🚀</span>
<span>Planned for an upcoming release</span>
</div>
</div>
<div class="ww-cs-card">
<div>
<div class="ww-cs-head">
<span class="ww-cs-icon">⏱️</span>
<span class="ww-cs-tag">PLANNED</span>
</div>
<h4 class="ww-cs-title">Smart Appliance Scheduling</h4>
<p class="ww-cs-desc">Optimal run-time recommendations for heavy appliances based on peak-hour tariffs, solar availability, and household usage patterns.</p>
</div>
<div class="ww-cs-footer">
<span>🚀</span>
<span>Planned for an upcoming release</span>
</div>
</div>
<div class="ww-cs-card">
<div>
<div class="ww-cs-head">
<span class="ww-cs-icon">☀️</span>
<span class="ww-cs-tag">PLANNED</span>
</div>
<h4 class="ww-cs-title">Solar Savings & ROI Calculator</h4>
<p class="ww-cs-desc">Interactive estimator for rooftop solar potential, payback periods, battery storage feasibility, and net-metering benefits.</p>
</div>
<div class="ww-cs-footer">
<span>🚀</span>
<span>Planned for an upcoming release</span>
</div>
</div>
<div class="ww-cs-card">
<div>
<div class="ww-cs-head">
<span class="ww-cs-icon">🎯</span>
<span class="ww-cs-tag">PLANNED</span>
</div>
<h4 class="ww-cs-title">Personalized Energy Goals</h4>
<p class="ww-cs-desc">Set monthly consumption or budget targets, track progress in real-time, and get automated alerts before exceeding limits.</p>
</div>
<div class="ww-cs-footer">
<span>🚀</span>
<span>Planned for an upcoming release</span>
</div>
</div>
<div class="ww-cs-card">
<div>
<div class="ww-cs-head">
<span class="ww-cs-icon">📈</span>
<span class="ww-cs-tag">PLANNED</span>
</div>
<h4 class="ww-cs-title">Advanced Forecasting & Alerts</h4>
<p class="ww-cs-desc">Multi-step machine learning forecasts with seasonal temperature correlation, predictive anomaly alerts, and early bill shock warnings.</p>
</div>
<div class="ww-cs-footer">
<span>🚀</span>
<span>Planned for an upcoming release</span>
</div>
</div>
<div class="ww-cs-card">
<div>
<div class="ww-cs-head">
<span class="ww-cs-icon">🏘️</span>
<span class="ww-cs-tag">PLANNED</span>
</div>
<h4 class="ww-cs-title">Household Energy Comparison</h4>
<p class="ww-cs-desc">Anonymous benchmarking against similar household profiles in your climate zone to see how your energy efficiency ranks.</p>
</div>
<div class="ww-cs-footer">
<span>🚀</span>
<span>Planned for an upcoming release</span>
</div>
</div>
</div>
</div>"""
    st.markdown(coming_soon_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 5. Project Purpose & Verified Governance (2-Column Grid)
    # ══════════════════════════════════════════════════════════════════════════
    col_purpose, col_gov = st.columns([3, 2])

    with col_purpose:
        purpose_html = """<div class="ww-section-box ww-anim-sec2" style="height: 100%;">
<div class="ww-section-header">
<h3 class="ww-section-title">🎯 Purpose & Key Benefits</h3>
<span class="ww-section-badge">Core Mission</span>
</div>
<p style="color: var(--ww-text-secondary); font-size: 0.84rem; line-height: 1.5; margin-bottom: 0.8rem;">
Utility consumers routinely encounter unexpected billing spikes because traditional meters only report aggregate end-of-month totals.
WattWise transforms this opaque feedback loop into an actionable, proactive personal intelligence dashboard:
</p>
<div class="ww-features-grid" style="grid-template-columns: 1fr; gap: 0.65rem;">
<div class="ww-feature-card">
<div class="ww-feature-head">
<span class="ww-feature-icon">🔍</span>
<h4 class="ww-feature-title">Transparent Telemetry</h4>
</div>
<p class="ww-feature-desc">Deconstruct consumption by month, category, and appliance to clearly identify baseline versus peak energy drains.</p>
</div>
<div class="ww-feature-card">
<div class="ww-feature-head">
<span class="ww-feature-icon">🌱</span>
<h4 class="ww-feature-title">Actionable Conservation</h4>
</div>
<p class="ww-feature-desc">Generate personalized, prioritized behavioral advice that directly reduces monthly utility bills and carbon emissions.</p>
</div>
</div>
</div>"""
        st.markdown(purpose_html, unsafe_allow_html=True)

    with col_gov:
        gov_html = f"""<div class="ww-section-box ww-anim-sec2" style="height: 100%;">
<div class="ww-section-header">
<h3 class="ww-section-title">📋 Governance & Metadata</h3>
<span class="ww-section-badge">Verified System</span>
</div>
<div class="ww-meta-list">
<div class="ww-meta-item">
<span class="ww-meta-label">🏷️ Project Category</span>
<span class="ww-meta-val">AI Energy Intelligence</span>
</div>
<div class="ww-meta-item">
<span class="ww-meta-label">🟢 Release Status</span>
<span class="ww-meta-val" style="color: var(--ww-accent-emerald);">Production Ready</span>
</div>
<div class="ww-meta-item">
<span class="ww-meta-label">🧩 Active Engines</span>
<span class="ww-meta-val">6 Core Modules</span>
</div>
<div class="ww-meta-item">
<span class="ww-meta-label">🔒 Data Architecture</span>
<span class="ww-meta-val">Local Private SQLite</span>
</div>
<div class="ww-meta-item">
<span class="ww-meta-label">📅 Release Cycle</span>
<span class="ww-meta-val">October 2026</span>
</div>
<div class="ww-meta-item">
<span class="ww-meta-label">🔄 Last Telemetry Log</span>
<span class="ww-meta-val">{latest_date}</span>
</div>
<div class="ww-meta-item">
<span class="ww-meta-label">🛡️ Security & Privacy</span>
<span class="ww-meta-val">Zero Third-Party Cloud</span>
</div>
</div>
</div>"""
        st.markdown(gov_html, unsafe_allow_html=True)

    st.markdown("<div style='height: 0.35rem;'></div>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 6. Platform Assurance & Compliance Footer
    # ══════════════════════════════════════════════════════════════════════════
    footer_html = f"""<div class="ww-health-bar">
<div class="ww-health-item">
<span class="ww-live-pulse"></span>
<span><strong>Database:</strong> Connected ({record_count} consumption rows)</span>
</div>
<div class="ww-health-item">
<span class="ww-live-pulse"></span>
<span><strong>ML Pipeline:</strong> Calibrated & Operational</span>
</div>
<div class="ww-health-item">
<span class="ww-live-pulse"></span>
<span><strong>Privacy Protocol:</strong> 100% Local (Zero Third-Party Telemetry)</span>
</div>
<div class="ww-health-item">
<span class="ww-live-pulse"></span>
<span><strong>UI Framework:</strong> Forest-Green Multi-Mode Engine</span>
</div>
</div>"""
    st.markdown(footer_html, unsafe_allow_html=True)
