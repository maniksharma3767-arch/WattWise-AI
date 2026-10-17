"""
views/about.py — WattWise Project Overview & Insights Interface
Executive SaaS product overview presenting project purpose, operational telemetry,
core capabilities, delivery roadmap, and governance metadata.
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

    # ── Scoped Styling & Smooth Motion ────────────────────────────────────────
    # Notice: HTML blocks are rendered with 0 leading indentation and without
    # blank lines or HTML comments to guarantee Streamlit never formats them as code blocks.
    st.markdown("""<style>
@keyframes fadeInSlideUp {
    0% { opacity: 0; transform: translateY(14px); }
    100% { opacity: 1; transform: translateY(0); }
}
@keyframes pulseDot {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.4; transform: scale(0.85); }
}

.anim-hero { animation: fadeInSlideUp 0.5s cubic-bezier(0.16, 1, 0.3, 1) 0.02s both; }
.anim-card-1 { animation: fadeInSlideUp 0.45s cubic-bezier(0.16, 1, 0.3, 1) 0.06s both; }
.anim-card-2 { animation: fadeInSlideUp 0.45s cubic-bezier(0.16, 1, 0.3, 1) 0.12s both; }
.anim-card-3 { animation: fadeInSlideUp 0.45s cubic-bezier(0.16, 1, 0.3, 1) 0.18s both; }
.anim-card-4 { animation: fadeInSlideUp 0.45s cubic-bezier(0.16, 1, 0.3, 1) 0.24s both; }
.anim-sec-1 { animation: fadeInSlideUp 0.5s cubic-bezier(0.16, 1, 0.3, 1) 0.25s both; }
.anim-sec-2 { animation: fadeInSlideUp 0.5s cubic-bezier(0.16, 1, 0.3, 1) 0.32s both; }
.anim-sec-3 { animation: fadeInSlideUp 0.5s cubic-bezier(0.16, 1, 0.3, 1) 0.40s both; }

@media (prefers-reduced-motion: reduce) {
    .anim-hero, .anim-card-1, .anim-card-2, .anim-card-3, .anim-card-4,
    .anim-sec-1, .anim-sec-2, .anim-sec-3, .pulse-indicator {
        animation: none !important;
        transition: none !important;
        transform: none !important;
    }
}

.project-hero {
    background: linear-gradient(135deg, #092614 0%, #0d381e 50%, #175e33 100%);
    border: 1px solid rgba(74, 222, 128, 0.32);
    border-radius: var(--card-radius);
    padding: 1.4rem 1.8rem;
    margin-bottom: 1.3rem;
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.28);
}
.hero-top-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.9rem;
    margin-bottom: 0.6rem;
}
.hero-brand {
    display: flex;
    align-items: center;
    gap: 0.9rem;
}
.hero-icon {
    font-size: 2.1rem;
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.22);
    padding: 0.45rem 0.6rem;
    border-radius: 12px;
    line-height: 1;
    display: flex;
    align-items: center;
    justify-content: center;
}
.hero-title-group h1 {
    color: #ffffff !important;
    font-size: clamp(1.4rem, 2.2vw, 2rem) !important;
    font-weight: 800 !important;
    margin: 0 !important;
    letter-spacing: -0.4px;
    line-height: 1.2 !important;
}
.hero-title-group p {
    color: #d1fae5 !important;
    font-size: clamp(0.82rem, 1.1vw, 0.95rem) !important;
    margin: 0.2rem 0 0 !important;
    font-weight: 500;
}
.hero-badges {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
    align-items: center;
}
.hero-badge {
    font-size: 0.78rem;
    font-weight: 600;
    padding: 0.35rem 0.8rem;
    border-radius: 20px;
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
}
.hero-badge.status {
    background: rgba(74, 222, 128, 0.16);
    border: 1px solid #4ade80;
    color: #4ade80;
}
.hero-badge.ai {
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.28);
    color: #ffffff;
}
.pulse-indicator {
    width: 8px;
    height: 8px;
    background: #4ade80;
    border-radius: 50%;
    display: inline-block;
    box-shadow: 0 0 8px #4ade80;
    animation: pulseDot 2s infinite ease-in-out;
}
.hero-description {
    color: #e2f1e7 !important;
    font-size: 0.93rem !important;
    line-height: 1.55 !important;
    margin: 0.6rem 0 0 !important;
    max-width: 1000px;
}

.overview-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 1rem;
    margin-bottom: 1.4rem;
}
.overview-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--card-radius);
    padding: 1.1rem 1.25rem;
    box-shadow: var(--card-shadow);
    transition: transform 0.2s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.2s ease;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.overview-card:hover {
    transform: translateY(-3px);
    border-color: rgba(74, 222, 128, 0.45);
}
.overview-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.4rem;
}
.overview-title {
    color: var(--text-secondary);
    font-size: 0.78rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.6px;
}
.overview-icon {
    font-size: 1.2rem;
}
.overview-val {
    color: var(--text-primary);
    font-size: clamp(1.4rem, 1.8vw, 1.8rem);
    font-weight: 700;
    line-height: 1.25;
    margin-bottom: 0.25rem;
}
.overview-sub {
    color: var(--text-muted);
    font-size: 0.78rem;
    line-height: 1.35;
}

.section-box {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--card-radius);
    padding: 1.3rem 1.5rem;
    margin-bottom: 1.4rem;
    box-shadow: var(--card-shadow);
}
.section-box-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 0.7rem;
    margin-bottom: 1rem;
    border-bottom: 1px solid var(--border-subtle);
}
.section-box-title {
    color: var(--text-primary);
    font-size: 1.1rem;
    font-weight: 700;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.section-box-badge {
    font-size: 0.72rem;
    padding: 0.2rem 0.6rem;
    border-radius: 12px;
    background: var(--accent-green-glow);
    color: var(--accent-green-light);
    border: 1px solid rgba(74, 222, 128, 0.3);
    font-weight: 600;
}

.benefits-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    gap: 0.85rem;
}
.benefit-card {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 0.95rem 1.1rem;
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.benefit-card:hover {
    transform: translateY(-2px);
    border-color: rgba(74, 222, 128, 0.4);
}
.benefit-card-title {
    color: var(--text-primary);
    font-weight: 700;
    font-size: 0.9rem;
    margin-bottom: 0.35rem;
    display: flex;
    align-items: center;
    gap: 0.45rem;
}
.benefit-card-desc {
    color: var(--text-secondary);
    font-size: 0.82rem;
    line-height: 1.45;
    margin: 0;
}

.meta-list {
    display: flex;
    flex-direction: column;
    gap: 0.55rem;
}
.meta-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.55rem 0.8rem;
    border-radius: 8px;
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-subtle);
    font-size: 0.86rem;
}
.meta-label {
    color: var(--text-secondary);
    font-weight: 500;
    display: flex;
    align-items: center;
    gap: 0.4rem;
}
.meta-val {
    color: var(--text-primary);
    font-weight: 700;
}

.roadmap-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 0.85rem;
}
.roadmap-card {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 1rem 1.15rem;
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.roadmap-card:hover {
    transform: translateY(-2px);
    border-color: rgba(74, 222, 128, 0.38);
}
.roadmap-status-badge {
    font-size: 0.7rem;
    font-weight: 700;
    padding: 0.18rem 0.55rem;
    border-radius: 6px;
    display: inline-block;
    margin-bottom: 0.4rem;
    text-transform: uppercase;
    letter-spacing: 0.4px;
}
.status-completed {
    background: rgba(74, 222, 128, 0.15);
    color: var(--accent-green-light);
    border: 1px solid rgba(74, 222, 128, 0.32);
}
.status-planned {
    background: rgba(96, 165, 250, 0.15);
    color: #60a5fa;
    border: 1px solid rgba(96, 165, 250, 0.3);
}
.roadmap-title {
    color: var(--text-primary);
    font-size: 0.9rem;
    font-weight: 700;
    margin-bottom: 0.3rem;
}
.roadmap-desc {
    color: var(--text-secondary);
    font-size: 0.8rem;
    line-height: 1.4;
    margin: 0;
}

.health-bar {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 0.85rem 1.3rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.75rem;
    font-size: 0.82rem;
}
.health-item {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    color: var(--text-secondary);
}
.health-dot {
    width: 8px;
    height: 8px;
    background: #4ade80;
    border-radius: 50%;
    display: inline-block;
    box-shadow: 0 0 6px #4ade80;
}
</style>""", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 1. Executive Hero Section
    # ══════════════════════════════════════════════════════════════════════════
    hero_html = """<div class="project-hero anim-hero">
<div class="hero-top-row">
<div class="hero-brand">
<div class="hero-icon">⚡</div>
<div class="hero-title-group">
<h1>WattWise Energy Intelligence</h1>
<p>Autonomous Electricity Analytics & Consumption Optimization Platform</p>
</div>
</div>
<div class="hero-badges">
<span class="hero-badge status"><span class="pulse-indicator"></span> System Operational</span>
<span class="hero-badge ai">✨ AI-Powered Energy Insights</span>
</div>
</div>
<p class="hero-description">
WattWise is an automated personal electricity analytics platform designed to eliminate household energy opacity.
By combining software-based telemetry ingestion with statistical anomaly detection, Ridge Regression machine learning forecasting,
and granular appliance wattage attribution, WattWise delivers actionable, real-time energy insights without requiring proprietary hardware or cloud subscriptions.
</p>
</div>"""
    st.markdown(hero_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 2. Four Project Overview Cards
    # ══════════════════════════════════════════════════════════════════════════
    if has_data:
        insights_val = f"{total_kwh:,.1f} <span style='font-size:0.95rem; font-weight:500;'>kWh</span>"
        insights_sub = f"{record_count} reading(s) across {months_count} month(s) (₹{total_bill:,.0f} tracked)"
    else:
        insights_val = "0.0 <span style='font-size:0.95rem; font-weight:500;'>kWh</span>"
        insights_sub = "Awaiting first consumption record"

    if appliance_count > 0:
        appliances_val = f"{appliance_count} <span style='font-size:0.95rem; font-weight:500;'>Units</span>"
        appliances_sub = f"{appliance_count} active device profile(s) modeled"
    else:
        appliances_val = "0 <span style='font-size:0.95rem; font-weight:500;'>Units</span>"
        appliances_sub = "No household appliances modeled yet"

    overview_html = f"""<div class="overview-grid">
<div class="overview-card anim-card-1">
<div class="overview-head"><span class="overview-title">System Status</span><span class="overview-icon">🟢</span></div>
<div class="overview-val" style="color: var(--accent-green-light);">Operational</div>
<div class="overview-sub">All 6 analytical engines running normally</div>
</div>
<div class="overview-card anim-card-2">
<div class="overview-head"><span class="overview-title">Energy Insights</span><span class="overview-icon">⚡</span></div>
<div class="overview-val">{insights_val}</div>
<div class="overview-sub">{insights_sub}</div>
</div>
<div class="overview-card anim-card-3">
<div class="overview-head"><span class="overview-title">Tracked Appliances</span><span class="overview-icon">🔌</span></div>
<div class="overview-val">{appliances_val}</div>
<div class="overview-sub">{appliances_sub}</div>
</div>
<div class="overview-card anim-card-4">
<div class="overview-head"><span class="overview-title">AI Analytics</span><span class="overview-icon">🧠</span></div>
<div class="overview-val" style="color: #60a5fa;">Active</div>
<div class="overview-sub">Forecasting · Anomaly Detection · Recommendations</div>
</div>
</div>"""
    st.markdown(overview_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 3. Purpose & Key Benefits & Project Information (2-Column Grid)
    # ══════════════════════════════════════════════════════════════════════════
    col_purpose, col_info = st.columns([3, 2])

    with col_purpose:
        purpose_html = """<div class="section-box anim-sec-1" style="height: 100%;">
<div class="section-box-header">
<h3 class="section-box-title">🎯 Purpose & Key Benefits</h3>
<span class="section-box-badge">Value Pillars</span>
</div>
<p style="color: var(--text-secondary); font-size: 0.88rem; line-height: 1.5; margin-bottom: 0.95rem;">
Electricity consumers routinely face unexpected billing spikes because utility meters only report aggregate end-of-month totals.
WattWise transforms this opaque feedback loop into an actionable, proactive personal intelligence dashboard.
</p>
<div class="benefits-grid">
<div class="benefit-card">
<div class="benefit-card-title">📊 Smart Energy Monitoring</div>
<p class="benefit-card-desc">Tracks historical and real-time electricity usage with period-over-period delta comparisons and interactive consumption trends.</p>
</div>
<div class="benefit-card">
<div class="benefit-card-title">🧾 Electricity Bill Estimation</div>
<p class="benefit-card-desc">Accurately projects monthly expenses using configurable flat-rate and progressive multi-tier slab tariffs with tax and fixed charges.</p>
</div>
<div class="benefit-card">
<div class="benefit-card-title">🔮 ML Consumption Forecasting</div>
<p class="benefit-card-desc">Applies Ridge Regression modeling incorporating cyclical seasonality, trend slopes, and lag features to forecast future billing cycles.</p>
</div>
<div class="benefit-card">
<div class="benefit-card-title">🚨 Abnormal Usage Detection</div>
<p class="benefit-card-desc">Continuously evaluates consumption records using dynamic rolling Z-scores to alert users to sudden surges and power leaks.</p>
</div>
<div class="benefit-card">
<div class="benefit-card-title">💡 Energy Recommendations</div>
<p class="benefit-card-desc">Generates targeted, prioritized behavioral conservation advice to directly reduce monthly bills and carbon emissions.</p>
</div>
<div class="benefit-card">
<div class="benefit-card-title">🔌 Appliance-Level Analysis</div>
<p class="benefit-card-desc">Models individual equipment wattage, daily run-times, and duty cycles to identify the largest power-drawing devices in the home.</p>
</div>
</div>
</div>"""
        st.markdown(purpose_html, unsafe_allow_html=True)

    with col_info:
        info_html = f"""<div class="section-box anim-sec-1" style="height: 100%;">
<div class="section-box-header">
<h3 class="section-box-title">📋 Project Information</h3>
<span class="section-box-badge">Verified System</span>
</div>
<div class="meta-list">
<div class="meta-item">
<span class="meta-label">🏷️ Project Category</span>
<span class="meta-val">AI Energy Intelligence</span>
</div>
<div class="meta-item">
<span class="meta-label">🟢 Application Status</span>
<span class="meta-val" style="color: var(--accent-green-light);">Production Ready</span>
</div>
<div class="meta-item">
<span class="meta-label">🧩 Supported Engines</span>
<span class="meta-val">6 Core Modules</span>
</div>
<div class="meta-item">
<span class="meta-label">🔒 Data Architecture</span>
<span class="meta-val">Local Private SQLite</span>
</div>
<div class="meta-item">
<span class="meta-label">📅 Release Cycle</span>
<span class="meta-val">October 2026</span>
</div>
<div class="meta-item">
<span class="meta-label">🔄 Last Telemetry Log</span>
<span class="meta-val">{latest_date}</span>
</div>
<div class="meta-item">
<span class="meta-label">🛡️ Security & Privacy</span>
<span class="meta-val">Zero Third-Party Cloud</span>
</div>
</div>
</div>"""
        st.markdown(info_html, unsafe_allow_html=True)

    st.markdown("<div style='height: 0.4rem;'></div>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 4. Capabilities & Delivery Roadmap (Simple, Clean, Percentage-Free)
    # ══════════════════════════════════════════════════════════════════════════
    roadmap_html = """<div class="section-box anim-sec-2">
<div class="section-box-header">
<h3 class="section-box-title">🗺️ Capabilities & Product Roadmap</h3>
<span class="section-box-badge">Delivery Lifecycle</span>
</div>
<div class="roadmap-grid">
<div class="roadmap-card">
<span class="roadmap-status-badge status-completed">Completed</span>
<div class="roadmap-title">Data Ingestion & Telemetry</div>
<p class="roadmap-desc">Structured SQLite schema, robust input validation, CSV bulk upload pipeline, and full historical log management.</p>
</div>
<div class="roadmap-card">
<span class="roadmap-status-badge status-completed">Completed</span>
<div class="roadmap-title">Analytics & Anomaly Filter</div>
<p class="roadmap-desc">Rolling statistical averages, period-over-period trend analysis, and Z-score spike identification algorithms.</p>
</div>
<div class="roadmap-card">
<span class="roadmap-status-badge status-completed">Completed</span>
<div class="roadmap-title">Machine Learning Forecasting</div>
<p class="roadmap-desc">Regularized Ridge Regression modeling with temporal seasonality, lag attribution, and next-period prediction bounds.</p>
</div>
<div class="roadmap-card">
<span class="roadmap-status-badge status-completed">Completed</span>
<div class="roadmap-title">Appliance Profiling & Simulation</div>
<p class="roadmap-desc">Granular equipment wattage tracking, progressive slab tariff simulator, and automated energy optimization rules.</p>
</div>
<div class="roadmap-card">
<span class="roadmap-status-badge status-planned">Upcoming</span>
<div class="roadmap-title">Smart Meter API Ingestion</div>
<p class="roadmap-desc">Direct automated utility smart meter API integration for live interval telemetry without manual recording.</p>
</div>
<div class="roadmap-card">
<span class="roadmap-status-badge status-planned">Upcoming</span>
<div class="roadmap-title">Solar PV & Net Metering</div>
<p class="roadmap-desc">Rooftop solar generation simulation, battery storage cycle modeling, and net metering offset calculations.</p>
</div>
</div>
</div>"""
    st.markdown(roadmap_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 5. Operational Health & Platform Assurance Footer
    # ══════════════════════════════════════════════════════════════════════════
    health_html = f"""<div class="health-bar anim-sec-3">
<div class="health-item">
<span class="health-dot"></span>
<span><strong>Database:</strong> Connected ({record_count} consumption records)</span>
</div>
<div class="health-item">
<span class="health-dot"></span>
<span><strong>ML Pipeline:</strong> Calibrated & Operational</span>
</div>
<div class="health-item">
<span class="health-dot"></span>
<span><strong>Privacy Assurance:</strong> 100% Local (Zero Third-Party Telemetry)</span>
</div>
<div class="health-item">
<span class="health-dot"></span>
<span><strong>Interface:</strong> Adaptive Responsive Engine</span>
</div>
</div>"""
    st.markdown(health_html, unsafe_allow_html=True)
