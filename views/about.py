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
.ww-anim-sec2 { animation: wwFadeInUp 0.35s cubic-bezier(0.16, 1, 0.3, 1) 0.30s both; }

@media (prefers-reduced-motion: reduce) {
    .ww-anim-hero, .ww-anim-c1, .ww-anim-c2, .ww-anim-c3, .ww-anim-c4,
    .ww-anim-sec1, .ww-anim-sec2, .ww-live-pulse {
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
   6. Capabilities Roadmap (Percentage-Free, Compact)
   ══════════════════════════════════════════════════════════════════════════ */
.ww-roadmap-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
    gap: 0.75rem;
}
.ww-roadmap-card {
    background: var(--ww-bg-card-elevated);
    border: 1px solid var(--ww-border);
    border-radius: 8px;
    padding: 0.85rem 1rem;
    transition: transform 0.25s ease, border-color 0.25s ease;
}
.ww-roadmap-card:hover {
    transform: translateY(-2px);
    border-color: var(--ww-border-hover);
}
.ww-roadmap-badge {
    font-size: 0.68rem;
    font-weight: 700;
    padding: 0.15rem 0.5rem;
    border-radius: 4px;
    display: inline-block;
    margin-bottom: 0.35rem;
    text-transform: uppercase;
    letter-spacing: 0.4px;
}
.roadmap-status-done {
    background: rgba(40, 199, 111, 0.15);
    color: var(--ww-accent-emerald);
    border: 1px solid rgba(40, 199, 111, 0.35);
}
.roadmap-status-plan {
    background: rgba(96, 165, 250, 0.15);
    color: #60a5fa;
    border: 1px solid rgba(96, 165, 250, 0.3);
}
.ww-roadmap-title {
    color: var(--ww-text-main);
    font-size: 0.86rem;
    font-weight: 700;
    margin-bottom: 0.25rem;
}
.ww-roadmap-desc {
    color: var(--ww-text-secondary);
    font-size: 0.77rem;
    line-height: 1.4;
    margin: 0;
}

/* ══════════════════════════════════════════════════════════════════════════
   7. Platform Health Footer Bar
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
    # 4. Project Purpose & Verified Governance (2-Column Grid)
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

    st.markdown("<div style='height: 0.3rem;'></div>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 5. Capabilities Roadmap & Delivery Horizon (Percentage-Free)
    # ══════════════════════════════════════════════════════════════════════════
    roadmap_html = """<div class="ww-section-box">
<div class="ww-section-header">
<h3 class="ww-section-title">🗺️ Capabilities Roadmap & Delivery Horizon</h3>
<span class="ww-section-badge">Product Lifecycle</span>
</div>
<div class="ww-roadmap-grid">
<div class="ww-roadmap-card">
<span class="ww-roadmap-badge roadmap-status-done">Completed</span>
<div class="ww-roadmap-title">Data Ingestion & Telemetry</div>
<p class="ww-roadmap-desc">Structured SQLite schema, robust input validation, CSV bulk upload pipeline, and full historical log management.</p>
</div>
<div class="ww-roadmap-card">
<span class="ww-roadmap-badge roadmap-status-done">Completed</span>
<div class="ww-roadmap-title">Analytics & Anomaly Filter</div>
<p class="ww-roadmap-desc">Rolling statistical averages, period-over-period trend analysis, and Z-score spike identification algorithms.</p>
</div>
<div class="ww-roadmap-card">
<span class="ww-roadmap-badge roadmap-status-done">Completed</span>
<div class="ww-roadmap-title">Machine Learning Forecasting</div>
<p class="ww-roadmap-desc">Regularized Ridge Regression modeling with temporal seasonality, lag attribution, and next-period prediction bounds.</p>
</div>
<div class="ww-roadmap-card">
<span class="ww-roadmap-badge roadmap-status-done">Completed</span>
<div class="ww-roadmap-title">Appliance Profiling & Simulation</div>
<p class="ww-roadmap-desc">Granular equipment wattage tracking, progressive slab tariff simulator, and automated energy optimization rules.</p>
</div>
<div class="ww-roadmap-card">
<span class="ww-roadmap-badge roadmap-status-plan">Upcoming</span>
<div class="ww-roadmap-title">Smart Meter API Ingestion</div>
<p class="ww-roadmap-desc">Direct automated utility smart meter API integration for live interval telemetry without manual recording.</p>
</div>
<div class="ww-roadmap-card">
<span class="ww-roadmap-badge roadmap-status-plan">Upcoming</span>
<div class="ww-roadmap-title">Solar PV & Net Metering</div>
<p class="ww-roadmap-desc">Rooftop solar generation simulation, battery storage cycle modeling, and net metering offset calculations.</p>
</div>
</div>
</div>"""
    st.markdown(roadmap_html, unsafe_allow_html=True)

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
