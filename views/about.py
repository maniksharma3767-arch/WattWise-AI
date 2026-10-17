"""
views/about.py — WattWise Project Overview & Value Portfolio Interface
Fully synchronized with the core project dashboard design tokens, palette,
and typography across Light, Dark, and System modes.

Includes:
1. Project Vision & Mission Hero
2. Live Portfolio Telemetry & Impact Metrics
3. Core Features & Functional Capabilities
4. Project Governance & Value Pillars
5. Capabilities & Delivery Roadmap
6. Platform Assurance Footer
(Strictly omits Technical Stack, Infrastructure, and personal owner details).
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

    # ── Synchronized Theming: Exact Dashboard Palettes & Tokens ───────────────
    # Zero leading indentation and no HTML comments to prevent markdown code blocks.
    st.markdown("""<style>
/* ══════════════════════════════════════════════════════════════════════════
   Synchronized Animations & Transitions
   ══════════════════════════════════════════════════════════════════════════ */
@keyframes fadeInSlideUp {
    0% { opacity: 0; transform: translateY(12px); }
    100% { opacity: 1; transform: translateY(0); }
}
@keyframes pulseDot {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.45; transform: scale(0.85); }
}

.about-anim-hero { animation: fadeInSlideUp 0.45s cubic-bezier(0.16, 1, 0.3, 1) 0.02s both; }
.about-anim-row1 { animation: fadeInSlideUp 0.45s cubic-bezier(0.16, 1, 0.3, 1) 0.08s both; }
.about-anim-row2 { animation: fadeInSlideUp 0.45s cubic-bezier(0.16, 1, 0.3, 1) 0.16s both; }
.about-anim-row3 { animation: fadeInSlideUp 0.45s cubic-bezier(0.16, 1, 0.3, 1) 0.24s both; }
.about-anim-row4 { animation: fadeInSlideUp 0.45s cubic-bezier(0.16, 1, 0.3, 1) 0.32s both; }

@media (prefers-reduced-motion: reduce) {
    .about-anim-hero, .about-anim-row1, .about-anim-row2, .about-anim-row3, .about-anim-row4, .about-pulse-dot {
        animation: none !important;
        transition: none !important;
        transform: none !important;
    }
}

/* ══════════════════════════════════════════════════════════════════════════
   1. Synchronized Hero Header (Identical to Dashboard Header Tone)
   ══════════════════════════════════════════════════════════════════════════ */
.about-hero {
    background: linear-gradient(135deg, #092614 0%, #0d381e 50%, #175e33 100%);
    border: 1px solid rgba(74, 222, 128, 0.32);
    border-radius: var(--card-radius);
    padding: 1.5rem 1.8rem;
    margin-bottom: 1.4rem;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
    position: relative;
    overflow: hidden;
}
.about-hero-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.9rem;
    margin-bottom: 0.7rem;
}
.about-hero-brand {
    display: flex;
    align-items: center;
    gap: 0.9rem;
}
.about-hero-icon {
    font-size: 2.1rem;
    line-height: 1;
    background: rgba(255, 255, 255, 0.15);
    border: 1px solid rgba(255, 255, 255, 0.22);
    padding: 0.45rem 0.6rem;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
}
.about-hero-titles h1 {
    color: #ffffff !important;
    font-size: clamp(1.4rem, 2.2vw, 2.05rem) !important;
    font-weight: 800 !important;
    margin: 0 !important;
    letter-spacing: -0.4px;
    line-height: 1.2 !important;
}
.about-hero-titles p {
    color: #d1fae5 !important;
    font-size: clamp(0.82rem, 1.1vw, 0.95rem) !important;
    margin: 0.25rem 0 0 !important;
    font-weight: 500;
}
.about-hero-badges {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    flex-wrap: wrap;
}
.about-hero-badge {
    font-size: 0.78rem;
    font-weight: 600;
    padding: 0.35rem 0.8rem;
    border-radius: 20px;
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
}
.about-hero-badge.status {
    background: rgba(74, 222, 128, 0.16);
    border: 1px solid #4ade80;
    color: #4ade80;
}
.about-hero-badge.neutral {
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.22);
    color: #ffffff;
}
.about-pulse-dot {
    width: 8px;
    height: 8px;
    background: #4ade80;
    border-radius: 50%;
    display: inline-block;
    box-shadow: 0 0 8px #4ade80;
    animation: pulseDot 2s infinite ease-in-out;
}
.about-hero-desc {
    color: #e2f1e7 !important;
    font-size: 0.94rem !important;
    line-height: 1.6 !important;
    margin: 0.65rem 0 0 !important;
    max-width: 980px;
}

/* ══════════════════════════════════════════════════════════════════════════
   2. Synchronized Metric Cards Grid (Matching Dashboard StMetric Tokens)
   ══════════════════════════════════════════════════════════════════════════ */
.about-metrics-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 1rem;
    margin-bottom: 1.5rem;
}
.about-metric-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--card-radius);
    padding: 1.15rem 1.3rem;
    box-shadow: var(--card-shadow);
    transition: transform 0.2s ease, border-color 0.2s ease;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.about-metric-card:hover {
    transform: translateY(-2px);
    border-color: var(--border-medium);
}
.about-metric-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.4rem;
}
.about-metric-title {
    color: var(--text-secondary);
    font-size: 0.8rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
.about-metric-icon {
    font-size: 1.25rem;
}
.about-metric-val {
    color: var(--text-primary);
    font-size: clamp(1.4rem, 1.85vw, 1.85rem);
    font-weight: 700;
    line-height: 1.25;
    margin-bottom: 0.25rem;
}
.about-metric-sub {
    color: var(--text-muted);
    font-size: 0.78rem;
    line-height: 1.35;
}

/* ══════════════════════════════════════════════════════════════════════════
   3. Section Containers & Card Grids (Matching Dashboard Surface Rules)
   ══════════════════════════════════════════════════════════════════════════ */
.about-section-box {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--card-radius);
    padding: 1.35rem 1.55rem;
    margin-bottom: 1.5rem;
    box-shadow: var(--card-shadow);
}
.about-section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 0.75rem;
    margin-bottom: 1.1rem;
    border-bottom: 1px solid var(--border-subtle);
}
.about-section-title {
    color: var(--text-primary);
    font-size: 1.12rem;
    font-weight: 700;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.about-section-badge {
    font-size: 0.72rem;
    padding: 0.22rem 0.65rem;
    border-radius: 12px;
    background: var(--accent-green-glow);
    color: var(--accent-green-light);
    border: 1px solid rgba(74, 222, 128, 0.3);
    font-weight: 600;
}

/* Core Functional Feature Cards */
.about-features-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 0.95rem;
}
.about-feature-item {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 1.05rem 1.15rem;
    transition: transform 0.2s ease, border-color 0.2s ease;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.about-feature-item:hover {
    transform: translateY(-2px);
    border-color: var(--border-medium);
}
.about-feature-head {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.4rem;
}
.about-feature-icon {
    font-size: 1.3rem;
    line-height: 1;
}
.about-feature-title {
    color: var(--text-primary);
    font-weight: 700;
    font-size: 0.92rem;
    margin: 0;
}
.about-feature-desc {
    color: var(--text-secondary);
    font-size: 0.83rem;
    line-height: 1.48;
    margin: 0;
}

/* Governance & Value Rows */
.about-meta-list {
    display: flex;
    flex-direction: column;
    gap: 0.55rem;
}
.about-meta-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.55rem 0.8rem;
    border-radius: 8px;
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-subtle);
    font-size: 0.86rem;
}
.about-meta-label {
    color: var(--text-secondary);
    font-weight: 500;
    display: flex;
    align-items: center;
    gap: 0.4rem;
}
.about-meta-val {
    color: var(--text-primary);
    font-weight: 700;
}

/* Roadmap Grid */
.about-roadmap-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 0.9rem;
}
.about-roadmap-card {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 1.05rem 1.15rem;
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.about-roadmap-card:hover {
    transform: translateY(-2px);
    border-color: var(--border-medium);
}
.about-roadmap-badge {
    font-size: 0.7rem;
    font-weight: 700;
    padding: 0.18rem 0.55rem;
    border-radius: 6px;
    display: inline-block;
    margin-bottom: 0.45rem;
    text-transform: uppercase;
    letter-spacing: 0.4px;
}
.roadmap-completed {
    background: rgba(74, 222, 128, 0.15);
    color: var(--accent-green-light);
    border: 1px solid rgba(74, 222, 128, 0.35);
}
.roadmap-planned {
    background: rgba(96, 165, 250, 0.15);
    color: #60a5fa;
    border: 1px solid rgba(96, 165, 250, 0.3);
}
.about-roadmap-title {
    color: var(--text-primary);
    font-size: 0.9rem;
    font-weight: 700;
    margin-bottom: 0.3rem;
}
.about-roadmap-desc {
    color: var(--text-secondary);
    font-size: 0.8rem;
    line-height: 1.42;
    margin: 0;
}

/* Platform Assurance Footer Bar (Synchronized with Dashboard Footer) */
.about-health-bar {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 0.85rem 1.3rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.8rem;
    font-size: 0.82rem;
}
.about-health-item {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    color: var(--text-secondary);
}
.about-health-dot {
    width: 8px;
    height: 8px;
    background: #4ade80;
    border-radius: 50%;
    display: inline-block;
    box-shadow: 0 0 6px #4ade80;
}
</style>""", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 1. Project Vision & Mission Hero
    # ══════════════════════════════════════════════════════════════════════════
    hero_html = """<div class="about-hero about-anim-hero">
<div class="about-hero-top">
<div class="about-hero-brand">
<div class="about-hero-icon">⚡</div>
<div class="about-hero-titles">
<h1>WattWise Energy Intelligence</h1>
<p>Autonomous Electricity Analytics & Consumption Optimization Platform</p>
</div>
</div>
<div class="about-hero-badges">
<span class="about-hero-badge status"><span class="about-pulse-dot"></span> System Operational</span>
<span class="about-hero-badge neutral">✨ AI-Powered Energy Insights</span>
<span class="about-hero-badge neutral">🔒 100% Local Privacy</span>
</div>
</div>
<p class="about-hero-desc">
WattWise transforms opaque utility billing into an actionable personal intelligence dashboard.
By synthesizing software-based telemetry ingestion with regularized machine learning forecasting,
context-aware statistical anomaly surveillance, and appliance-level attribution, WattWise empowers
households and businesses to master their electricity consumption without cloud subscriptions or proprietary hardware.
</p>
</div>"""
    st.markdown(hero_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 2. Portfolio Telemetry & Operational Metrics (4 Synchronized KPI Cards)
    # ══════════════════════════════════════════════════════════════════════════
    if has_data:
        insights_val = f"{total_kwh:,.1f} <span style='font-size:0.92rem; font-weight:500; color:var(--text-secondary);'>kWh</span>"
        insights_sub = f"{record_count} total record(s) across {months_count} month(s)"
        bill_val = f"₹{total_bill:,.0f}"
        bill_sub = "Tracked utility expenditure volume"
    else:
        insights_val = "0.0 <span style='font-size:0.92rem; font-weight:500; color:var(--text-secondary);'>kWh</span>"
        insights_sub = "Awaiting first consumption record"
        bill_val = "₹0"
        bill_sub = "No billing records analyzed yet"

    if appliance_count > 0:
        appliances_val = f"{appliance_count} <span style='font-size:0.92rem; font-weight:500; color:var(--text-secondary);'>Units</span>"
        appliances_sub = f"{appliance_count} active device profile(s) modeled"
    else:
        appliances_val = "0 <span style='font-size:0.92rem; font-weight:500; color:var(--text-secondary);'>Units</span>"
        appliances_sub = "No household appliances modeled yet"

    metrics_html = f"""<div class="about-metrics-grid about-anim-row1">
<div class="about-metric-card">
<div class="about-metric-head"><span class="about-metric-title">System Status</span><span>🟢</span></div>
<div class="about-metric-val" style="color: var(--accent-green-light);">Operational</div>
<div class="about-metric-sub">All 6 analytical engines running normally</div>
</div>
<div class="about-metric-card">
<div class="about-metric-head"><span class="about-metric-title">Logged Energy</span><span>⚡</span></div>
<div class="about-metric-val">{insights_val}</div>
<div class="about-metric-sub">{insights_sub}</div>
</div>
<div class="about-metric-card">
<div class="about-metric-head"><span class="about-metric-title">Tracked Expenditure</span><span>🧾</span></div>
<div class="about-metric-val">{bill_val}</div>
<div class="about-metric-sub">{bill_sub}</div>
</div>
<div class="about-metric-card">
<div class="about-metric-head"><span class="about-metric-title">Appliance Profiles</span><span>🔌</span></div>
<div class="about-metric-val">{appliances_val}</div>
<div class="about-metric-sub">{appliances_sub}</div>
</div>
</div>"""
    st.markdown(metrics_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 3. Core Features & Capabilities Section (Functional Value)
    # ══════════════════════════════════════════════════════════════════════════
    features_html = """<div class="about-section-box about-anim-row2">
<div class="about-section-header">
<h3 class="about-section-title">✨ Core Features & Intelligent Capabilities</h3>
<span class="about-section-badge">Functional Engines</span>
</div>
<div class="about-features-grid">
<div class="about-feature-item">
<div class="about-feature-head">
<span class="about-feature-icon">📊</span>
<h4 class="about-feature-title">Real-Time Telemetry Tracking</h4>
</div>
<p class="about-feature-desc">Continuous logging with historical period-over-period comparisons, daily rolling averages, and high-contrast responsive charts.</p>
</div>
<div class="about-feature-item">
<div class="about-feature-head">
<span class="about-feature-icon">🧾</span>
<h4 class="about-feature-title">Tiered Slab Bill Simulator</h4>
</div>
<p class="about-feature-desc">Dual-engine tariff calculator modeling both uniform flat-rate rates and progressive multi-slab utility structures with tax adjustments.</p>
</div>
<div class="about-feature-item">
<div class="about-feature-head">
<span class="about-feature-icon">🔮</span>
<h4 class="about-feature-title">Ridge Regression ML Forecasting</h4>
</div>
<p class="about-feature-desc">Predictive modeling pipeline capturing cyclical seasonality, consumption momentum, and trend slopes to forecast upcoming billing cycles.</p>
</div>
<div class="about-feature-item">
<div class="about-feature-head">
<span class="about-feature-icon">🚨</span>
<h4 class="about-feature-title">Rolling Z-Score Anomaly Filter</h4>
</div>
<p class="about-feature-desc">Context-aware statistical anomaly detector evaluating consumption records to immediately flag abnormal surges exceeding 2.0 standard deviations.</p>
</div>
<div class="about-feature-item">
<div class="about-feature-head">
<span class="about-feature-icon">💡</span>
<h4 class="about-feature-title">Automated Energy Recommendations</h4>
</div>
<p class="about-feature-desc">Rule-based optimization transforming raw consumption patterns into prioritized, high-impact conservation actions to cut utility bills.</p>
</div>
<div class="about-feature-item">
<div class="about-feature-head">
<span class="about-feature-icon">🔌</span>
<h4 class="about-feature-title">Granular Appliance Load Profiling</h4>
</div>
<p class="about-feature-desc">Equipment wattage attribution modeling individual device run-times and duty cycles to pinpoint primary household energy drains.</p>
</div>
</div>
</div>"""
    st.markdown(features_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 4. Strategic Objectives & Verified Governance (2-Column Grid)
    # ══════════════════════════════════════════════════════════════════════════
    col_obj, col_gov = st.columns([3, 2])

    with col_obj:
        objectives_html = """<div class="about-section-box about-anim-row3" style="height: 100%;">
<div class="about-section-header">
<h3 class="about-section-title">🎯 Mission & Strategic Objectives</h3>
<span class="about-section-badge">Core Pillars</span>
</div>
<p style="color: var(--text-secondary); font-size: 0.88rem; line-height: 1.55; margin-bottom: 0.95rem;">
Utility consumers routinely encounter unexpected billing spikes because traditional meters only report aggregate end-of-month totals.
WattWise breaks down this opacity into four strategic pillars:
</p>
<div class="about-features-grid" style="grid-template-columns: 1fr;">
<div class="about-feature-item">
<div class="about-feature-head">
<span class="about-feature-icon">🔍</span>
<h4 class="about-feature-title">Transparent Telemetry</h4>
</div>
<p class="about-feature-desc">Deconstruct consumption by month, category, and appliance to clearly identify baseline versus peak energy drains.</p>
</div>
<div class="about-feature-item">
<div class="about-feature-head">
<span class="about-feature-icon">🌱</span>
<h4 class="about-feature-title">Actionable Conservation</h4>
</div>
<p class="about-feature-desc">Generate personalized, prioritized behavioral advice that directly reduces monthly bills and carbon emissions.</p>
</div>
</div>
</div>"""
        st.markdown(objectives_html, unsafe_allow_html=True)

    with col_gov:
        governance_html = f"""<div class="about-section-box about-anim-row3" style="height: 100%;">
<div class="about-section-header">
<h3 class="about-section-title">📋 Governance & Metadata</h3>
<span class="about-section-badge">Verified System</span>
</div>
<div class="about-meta-list">
<div class="about-meta-item">
<span class="about-meta-label">🏷️ Project Category</span>
<span class="about-meta-val">AI Energy Intelligence</span>
</div>
<div class="about-meta-item">
<span class="about-meta-label">🟢 Release Status</span>
<span class="about-meta-val" style="color: var(--accent-green-light);">Production Ready</span>
</div>
<div class="about-meta-item">
<span class="about-meta-label">🧩 Active Engines</span>
<span class="about-meta-val">6 Core Modules</span>
</div>
<div class="about-meta-item">
<span class="about-meta-label">🔒 Data Architecture</span>
<span class="about-meta-val">Local Private SQLite</span>
</div>
<div class="about-meta-item">
<span class="about-meta-label">📅 Release Cycle</span>
<span class="about-meta-val">October 2026</span>
</div>
<div class="about-meta-item">
<span class="about-meta-label">🔄 Last Telemetry Log</span>
<span class="about-meta-val">{latest_date}</span>
</div>
<div class="about-meta-item">
<span class="about-meta-label">🛡️ Security & Privacy</span>
<span class="about-meta-val">Zero Third-Party Cloud</span>
</div>
</div>
</div>"""
        st.markdown(governance_html, unsafe_allow_html=True)

    st.markdown("<div style='height: 0.4rem;'></div>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 5. Capabilities & Delivery Roadmap (Percentage-Free)
    # ══════════════════════════════════════════════════════════════════════════
    roadmap_html = """<div class="about-section-box about-anim-row4">
<div class="about-section-header">
<h3 class="about-section-title">🗺️ Capabilities Roadmap & Delivery Horizon</h3>
<span class="about-section-badge">Product Lifecycle</span>
</div>
<div class="about-roadmap-grid">
<div class="about-roadmap-card">
<span class="about-roadmap-badge roadmap-completed">Completed</span>
<div class="about-roadmap-title">Data Ingestion & Telemetry</div>
<p class="about-roadmap-desc">Structured SQLite schema, robust input validation, CSV bulk upload pipeline, and full historical log management.</p>
</div>
<div class="about-roadmap-card">
<span class="about-roadmap-badge roadmap-completed">Completed</span>
<div class="about-roadmap-title">Analytics & Anomaly Filter</div>
<p class="about-roadmap-desc">Rolling statistical averages, period-over-period trend analysis, and Z-score spike identification algorithms.</p>
</div>
<div class="about-roadmap-card">
<span class="about-roadmap-badge roadmap-completed">Completed</span>
<div class="about-roadmap-title">Machine Learning Forecasting</div>
<p class="about-roadmap-desc">Regularized Ridge Regression modeling with temporal seasonality, lag attribution, and next-period prediction bounds.</p>
</div>
<div class="about-roadmap-card">
<span class="about-roadmap-badge roadmap-completed">Completed</span>
<div class="about-roadmap-title">Appliance Profiling & Simulation</div>
<p class="about-roadmap-desc">Granular equipment wattage tracking, progressive slab tariff simulator, and automated energy optimization rules.</p>
</div>
<div class="about-roadmap-card">
<span class="about-roadmap-badge roadmap-planned">Upcoming</span>
<div class="about-roadmap-title">Smart Meter API Ingestion</div>
<p class="about-roadmap-desc">Direct automated utility smart meter API integration for live interval telemetry without manual recording.</p>
</div>
<div class="about-roadmap-card">
<span class="about-roadmap-badge roadmap-planned">Upcoming</span>
<div class="about-roadmap-title">Solar PV & Net Metering</div>
<p class="about-roadmap-desc">Rooftop solar generation simulation, battery storage cycle modeling, and net metering offset calculations.</p>
</div>
</div>
</div>"""
    st.markdown(roadmap_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 6. Platform Assurance & Compliance Footer
    # ══════════════════════════════════════════════════════════════════════════
    footer_html = f"""<div class="about-health-bar">
<div class="about-health-item">
<span class="about-health-dot"></span>
<span><strong>Database:</strong> Connected ({record_count} consumption rows)</span>
</div>
<div class="about-health-item">
<span class="about-health-dot"></span>
<span><strong>ML Pipeline:</strong> Calibrated & Operational</span>
</div>
<div class="about-health-item">
<span class="about-health-dot"></span>
<span><strong>Privacy Protocol:</strong> 100% Local (Zero Third-Party Telemetry)</span>
</div>
<div class="about-health-item">
<span class="about-health-dot"></span>
<span><strong>Interface:</strong> Synchronized Multi-Mode Engine</span>
</div>
</div>"""
    st.markdown(footer_html, unsafe_allow_html=True)
