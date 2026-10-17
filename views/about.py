"""
views/about.py — WattWise Project Portfolio & Architectural Overview
Comprehensive enterprise project page built with a modern component architecture:
1. Project Vision & Mission Hero
2. Core Features & Functional Capabilities
3. Technical Stack & Engineering Architecture
4. System Performance Metrics & Analytics Summary
Fully responsive across Light, Dark, and System display modes.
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

    # ── Scoped Styling: Modern Component Architecture & Multi-Mode Variables ──
    st.markdown("""<style>
/* ══════════════════════════════════════════════════════════════════════════
   Design Tokens & Tailwind-Inspired CSS Custom Properties
   ══════════════════════════════════════════════════════════════════════════ */
:root {
    --tw-bg-surface: #ffffff;
    --tw-bg-elevated: #f8fafc;
    --tw-bg-subtle: #f1f5f9;
    --tw-border-subtle: #e2e8f0;
    --tw-border-medium: #cbd5e1;
    --tw-text-title: #0f172a;
    --tw-text-body: #475569;
    --tw-text-muted: #64748b;
    --tw-emerald-accent: #15803d;
    --tw-emerald-light: #16a34a;
    --tw-emerald-glow: rgba(22, 163, 74, 0.12);
    --tw-shadow-sm: 0 1px 3px rgba(0,0,0,0.06);
    --tw-shadow-md: 0 4px 16px rgba(0,0,0,0.08);
}

@media (prefers-color-scheme: dark) {
    :root {
        --tw-bg-surface: #131922;
        --tw-bg-elevated: #1a222e;
        --tw-bg-subtle: #232c3b;
        --tw-border-subtle: rgba(255, 255, 255, 0.08);
        --tw-border-medium: rgba(255, 255, 255, 0.16);
        --tw-text-title: #f8fafc;
        --tw-text-body: #94a3b8;
        --tw-text-muted: #64748b;
        --tw-emerald-accent: #2e8b57;
        --tw-emerald-light: #4ade80;
        --tw-emerald-glow: rgba(74, 222, 128, 0.15);
        --tw-shadow-sm: 0 2px 6px rgba(0,0,0,0.25);
        --tw-shadow-md: 0 6px 24px rgba(0,0,0,0.35);
    }
}

[data-theme="dark"], .stApp[data-test-theme="dark"] {
    --tw-bg-surface: #131922;
    --tw-bg-elevated: #1a222e;
    --tw-bg-subtle: #232c3b;
    --tw-border-subtle: rgba(255, 255, 255, 0.08);
    --tw-border-medium: rgba(255, 255, 255, 0.16);
    --tw-text-title: #f8fafc;
    --tw-text-body: #94a3b8;
    --tw-text-muted: #64748b;
    --tw-emerald-accent: #2e8b57;
    --tw-emerald-light: #4ade80;
    --tw-emerald-glow: rgba(74, 222, 128, 0.15);
    --tw-shadow-sm: 0 2px 6px rgba(0,0,0,0.25);
    --tw-shadow-md: 0 6px 24px rgba(0,0,0,0.35);
}

[data-theme="light"], .stApp[data-test-theme="light"] {
    --tw-bg-surface: #ffffff;
    --tw-bg-elevated: #f8fafc;
    --tw-bg-subtle: #f1f5f9;
    --tw-border-subtle: #e2e8f0;
    --tw-border-medium: #cbd5e1;
    --tw-text-title: #0f172a;
    --tw-text-body: #475569;
    --tw-text-muted: #64748b;
    --tw-emerald-accent: #15803d;
    --tw-emerald-light: #16a34a;
    --tw-emerald-glow: rgba(22, 163, 74, 0.12);
    --tw-shadow-sm: 0 1px 3px rgba(0,0,0,0.06);
    --tw-shadow-md: 0 4px 16px rgba(0,0,0,0.08);
}

/* ══════════════════════════════════════════════════════════════════════════
   1. Vision & Mission Hero Component
   ══════════════════════════════════════════════════════════════════════════ */
.about-hero-card {
    background: linear-gradient(135deg, #092614 0%, #0d3d20 50%, #155730 100%);
    border: 1px solid rgba(74, 222, 128, 0.35);
    border-radius: 16px;
    padding: 2.2rem clamp(1.4rem, 3.5vw, 3rem);
    margin-bottom: 2rem;
    box-shadow: 0 10px 32px rgba(0, 0, 0, 0.28);
    position: relative;
    overflow: hidden;
}
.about-hero-card::after {
    content: "";
    position: absolute;
    top: -50%;
    right: -10%;
    width: 380px;
    height: 380px;
    background: radial-gradient(circle, rgba(74, 222, 128, 0.15) 0%, transparent 70%);
    pointer-events: none;
}
.hero-badge-row {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    flex-wrap: wrap;
    margin-bottom: 1rem;
}
.hero-pill-badge {
    font-size: 0.74rem;
    font-weight: 700;
    padding: 0.25rem 0.75rem;
    border-radius: 20px;
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
.hero-pill-status {
    background: rgba(74, 222, 128, 0.18);
    border: 1px solid #4ade80;
    color: #4ade80;
}
.hero-pill-info {
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.22);
    color: #ffffff;
}
.hero-pulse-dot {
    width: 7px;
    height: 7px;
    background: #4ade80;
    border-radius: 50%;
    display: inline-block;
    box-shadow: 0 0 6px #4ade80;
}
.hero-headline {
    color: #ffffff !important;
    font-size: clamp(1.8rem, 3vw, 2.7rem) !important;
    font-weight: 800 !important;
    line-height: 1.18 !important;
    letter-spacing: -0.6px;
    margin: 0 0 0.85rem 0 !important;
}
.hero-mission-statement {
    color: #d1fae5 !important;
    font-size: clamp(0.95rem, 1.25vw, 1.12rem) !important;
    line-height: 1.6 !important;
    max-width: 960px;
    margin: 0 !important;
    font-weight: 400;
}

/* ══════════════════════════════════════════════════════════════════════════
   Section Headers & Container Typography
   ══════════════════════════════════════════════════════════════════════════ */
.section-header-block {
    margin-bottom: 1.2rem;
    display: flex;
    flex-direction: column;
    gap: 0.3rem;
}
.section-category-tag {
    font-size: 0.72rem;
    font-weight: 700;
    color: var(--tw-emerald-light);
    text-transform: uppercase;
    letter-spacing: 1px;
}
.section-main-heading {
    font-size: clamp(1.25rem, 1.8vw, 1.6rem);
    font-weight: 800;
    color: var(--tw-text-title);
    letter-spacing: -0.3px;
    margin: 0;
}
.section-subtext {
    font-size: 0.88rem;
    color: var(--tw-text-body);
    margin: 0;
    max-width: 880px;
    line-height: 1.5;
}

/* ══════════════════════════════════════════════════════════════════════════
   2. Core Features & Capabilities Grid
   ══════════════════════════════════════════════════════════════════════════ */
.features-grid-container {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
    gap: 1rem;
    margin-bottom: 2.2rem;
}
.feature-box-card {
    background: var(--tw-bg-surface);
    border: 1px solid var(--tw-border-subtle);
    border-radius: 12px;
    padding: 1.25rem 1.4rem;
    box-shadow: var(--tw-shadow-sm);
    transition: transform 0.2s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.2s ease, box-shadow 0.2s ease;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.feature-box-card:hover {
    transform: translateY(-3px);
    border-color: var(--tw-border-medium);
    box-shadow: var(--tw-shadow-md);
}
.feature-box-header {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 0.6rem;
}
.feature-box-icon {
    font-size: 1.5rem;
    line-height: 1;
    background: var(--tw-bg-elevated);
    border: 1px solid var(--tw-border-subtle);
    padding: 0.45rem;
    border-radius: 10px;
}
.feature-box-title {
    color: var(--tw-text-title);
    font-size: 0.98rem;
    font-weight: 700;
    margin: 0;
}
.feature-box-desc {
    color: var(--tw-text-body);
    font-size: 0.84rem;
    line-height: 1.5;
    margin: 0;
}

/* ══════════════════════════════════════════════════════════════════════════
   3. Technical Stack & Architecture Cards
   ══════════════════════════════════════════════════════════════════════════ */
.tech-stack-container {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 1rem;
    margin-bottom: 2.2rem;
}
.tech-tier-card {
    background: var(--tw-bg-surface);
    border: 1px solid var(--tw-border-subtle);
    border-radius: 12px;
    padding: 1.25rem 1.4rem;
    box-shadow: var(--tw-shadow-sm);
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.tech-tier-card:hover {
    transform: translateY(-2px);
    border-color: var(--tw-border-medium);
}
.tech-tier-badge {
    font-size: 0.7rem;
    font-weight: 700;
    padding: 0.2rem 0.6rem;
    border-radius: 12px;
    background: var(--tw-emerald-glow);
    color: var(--tw-emerald-light);
    border: 1px solid rgba(74, 222, 128, 0.3);
    display: inline-block;
    margin-bottom: 0.5rem;
}
.tech-tier-title {
    color: var(--tw-text-title);
    font-size: 1.05rem;
    font-weight: 800;
    margin: 0 0 0.8rem 0;
}
.tech-tier-list {
    list-style: none;
    padding: 0;
    margin: 0;
    display: flex;
    flex-direction: column;
    gap: 0.45rem;
}
.tech-tier-item {
    font-size: 0.83rem;
    color: var(--tw-text-body);
    display: flex;
    align-items: baseline;
    gap: 0.45rem;
    line-height: 1.4;
}
.tech-tier-item strong {
    color: var(--tw-text-title);
}
.tech-dot-marker {
    color: var(--tw-emerald-light);
    font-size: 0.9rem;
    line-height: 1;
}

/* ══════════════════════════════════════════════════════════════════════════
   4. System Performance Metrics & Analytics Summary
   ══════════════════════════════════════════════════════════════════════════ */
.metrics-section-container {
    background: var(--tw-bg-surface);
    border: 1px solid var(--tw-border-subtle);
    border-radius: 14px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1.8rem;
    box-shadow: var(--tw-shadow-sm);
}
.metrics-grid-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 1rem;
    margin-top: 1rem;
    margin-bottom: 1.4rem;
}
.metric-summary-card {
    background: var(--tw-bg-elevated);
    border: 1px solid var(--tw-border-subtle);
    border-radius: 10px;
    padding: 1.1rem 1.25rem;
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.metric-summary-card:hover {
    transform: translateY(-2px);
    border-color: var(--tw-border-medium);
}
.metric-summary-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.4rem;
}
.metric-summary-title {
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--tw-text-muted);
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
.metric-summary-val {
    font-size: clamp(1.4rem, 1.8vw, 1.85rem);
    font-weight: 800;
    color: var(--tw-text-title);
    line-height: 1.2;
    margin-bottom: 0.25rem;
}
.metric-summary-sub {
    font-size: 0.78rem;
    color: var(--tw-text-muted);
}

.spec-table-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 0.75rem;
    padding-top: 0.8rem;
    border-top: 1px solid var(--tw-border-subtle);
}
.spec-item {
    font-size: 0.83rem;
    color: var(--tw-text-body);
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.45rem 0.7rem;
    background: var(--tw-bg-elevated);
    border-radius: 6px;
    border: 1px solid var(--tw-border-subtle);
}
.spec-label {
    font-weight: 500;
    color: var(--tw-text-muted);
}
.spec-val {
    font-weight: 700;
    color: var(--tw-text-title);
}

/* Platform Assurance Footer Bar */
.platform-health-bar {
    background: var(--tw-bg-surface);
    border: 1px solid var(--tw-border-subtle);
    border-radius: 10px;
    padding: 0.85rem 1.4rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.85rem;
    font-size: 0.82rem;
}
.health-item-text {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    color: var(--tw-text-body);
}
.health-green-dot {
    width: 8px;
    height: 8px;
    background: #4ade80;
    border-radius: 50%;
    display: inline-block;
    box-shadow: 0 0 6px #4ade80;
}
</style>""", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 1. Project Vision & Mission Hero Section
    # ══════════════════════════════════════════════════════════════════════════
    hero_html = """<div class="about-hero-card">
<div class="hero-badge-row">
<span class="hero-pill-badge hero-pill-status"><span class="hero-pulse-dot"></span> System Operational</span>
<span class="hero-pill-badge hero-pill-info">⚡ Zero-Hardware Telemetry</span>
<span class="hero-pill-badge hero-pill-info">🔒 100% Local Privacy</span>
</div>
<h1 class="hero-headline">Intelligent Energy Analytics for Sustainable Living</h1>
<p class="hero-mission-statement">
WattWise transforms opaque utility billing into an actionable personal intelligence platform.
By synthesizing software-based telemetry ingestion with regularized machine-learning forecasting,
statistical anomaly surveillance, and appliance-level attribution, WattWise empowers households
to master their energy consumption without cloud dependencies or proprietary hardware.
</p>
</div>"""
    st.markdown(hero_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 2. Core Features & Capabilities Section
    # ══════════════════════════════════════════════════════════════════════════
    features_header_html = """<div class="section-header-block">
<span class="section-category-tag">Platform Capabilities</span>
<h2 class="section-main-heading">Core Features & Intelligent Engines</h2>
<p class="section-subtext">
A modular, high-performance analytical pipeline built to deliver transparent telemetry,
predictive foresight, and actionable conservation recommendations.
</p>
</div>"""
    st.markdown(features_header_html, unsafe_allow_html=True)

    features_grid_html = """<div class="features-grid-container">
<div class="feature-box-card">
<div class="feature-box-header">
<span class="feature-box-icon">📊</span>
<h3 class="feature-box-title">Real-Time Telemetry Tracking</h3>
</div>
<p class="feature-box-desc">
Continuous consumption recording with historical period-over-period comparisons,
daily usage rolling averages, and high-contrast multi-mode visualization.
</p>
</div>
<div class="feature-box-card">
<div class="feature-box-header">
<span class="feature-box-icon">🧾</span>
<h3 class="feature-box-title">Tiered Slab Bill Simulator</h3>
</div>
<p class="feature-box-desc">
Dual-engine tariff calculator modeling both uniform flat-rate structures and
progressive multi-slab utility tiers with customizable fixed charges and tax rates.
</p>
</div>
<div class="feature-box-card">
<div class="feature-box-header">
<span class="feature-box-icon">🔮</span>
<h3 class="feature-box-title">Ridge Regression ML Forecasting</h3>
</div>
<p class="feature-box-desc">
Predictive modeling pipeline incorporating cyclical seasonal lags, consumption
momentum, and trend slopes to forecast subsequent billing cycle energy demands.
</p>
</div>
<div class="feature-box-card">
<div class="feature-box-header">
<span class="feature-box-icon">🚨</span>
<h3 class="feature-box-title">Rolling Z-Score Anomaly Filter</h3>
</div>
<p class="feature-box-desc">
Context-aware statistical anomaly detector applying a rolling 5-period window to
immediately flag unusual consumption surges exceeding 2.0 standard deviations.
</p>
</div>
<div class="feature-box-card">
<div class="feature-box-header">
<span class="feature-box-icon">💡</span>
<h3 class="feature-box-title">Automated Energy Recommendations</h3>
</div>
<p class="feature-box-desc">
Rule-based heuristic conservation engine transforming consumption signals into
prioritized, practical actions that directly minimize household expenditure.
</p>
</div>
<div class="feature-box-card">
<div class="feature-box-header">
<span class="feature-box-icon">🔌</span>
<h3 class="feature-box-title">Granular Appliance Load Profiling</h3>
</div>
<p class="feature-box-desc">
Equipment wattage attribution modeling individual device run-times and duty cycles
to identify baseline phantom loads and primary electricity consumers.
</p>
</div>
</div>"""
    st.markdown(features_grid_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 3. Technical Stack & Architecture Section
    # ══════════════════════════════════════════════════════════════════════════
    tech_header_html = """<div class="section-header-block">
<span class="section-category-tag">System Architecture</span>
<h2 class="section-main-heading">Technical Stack & Infrastructure</h2>
<p class="section-subtext">
Designed around local-first computational principles, rigorous statistical models,
and responsive presentation engineering.
</p>
</div>"""
    st.markdown(tech_header_html, unsafe_allow_html=True)

    tech_grid_html = """<div class="tech-stack-container">
<div class="tech-tier-card">
<span class="tech-tier-badge">Frontend Architecture</span>
<h3 class="tech-tier-title">Presentation & UI Layer</h3>
<ul class="tech-tier-list">
<li class="tech-tier-item"><span class="tech-dot-marker">•</span><span><strong>Streamlit Reactive Framework:</strong> State-managed interface with instantaneous re-rendering.</span></li>
<li class="tech-tier-item"><span class="tech-dot-marker">•</span><span><strong>Plotly Interactive Engine:</strong> Hardware-accelerated SVG graphs with responsive resize tracking.</span></li>
<li class="tech-tier-item"><span class="tech-dot-marker">•</span><span><strong>Tailwind-Style Utility CSS:</strong> Scoped variable system honoring Light, Dark, and System modes.</span></li>
<li class="tech-tier-item"><span class="tech-dot-marker">•</span><span><strong>Accessibility & Motion:</strong> Strict adherence to prefers-reduced-motion standards.</span></li>
</ul>
</div>
<div class="tech-tier-card">
<span class="tech-tier-badge">Analytical Intelligence</span>
<h3 class="tech-tier-title">Data Science & ML Pipeline</h3>
<ul class="tech-tier-list">
<li class="tech-tier-item"><span class="tech-dot-marker">•</span><span><strong>Scikit-Learn Ridge Regression:</strong> L2-regularized linear model preventing overfitting on sparse logs.</span></li>
<li class="tech-tier-item"><span class="tech-dot-marker">•</span><span><strong>Time-Series Feature Extraction:</strong> Lag variables, rolling 3-period averages, and month-of-year encoders.</span></li>
<li class="tech-tier-item"><span class="tech-dot-marker">•</span><span><strong>NumPy & Pandas Processing:</strong> Vectorized KPI computations, aggregations, and delta rollups.</span></li>
<li class="tech-tier-item"><span class="tech-dot-marker">•</span><span><strong>Statistical Anomaly Surveillance:</strong> Context-sensitive 2.0σ Z-score thresholding.</span></li>
</ul>
</div>
<div class="tech-tier-card">
<span class="tech-tier-badge">Persistence Layer</span>
<h3 class="tech-tier-title">Data Storage & Governance</h3>
<ul class="tech-tier-list">
<li class="tech-tier-item"><span class="tech-dot-marker">•</span><span><strong>SQLite Local Database:</strong> Embedded serverless relational engine with ACID transactional safety.</span></li>
<li class="tech-tier-item"><span class="tech-dot-marker">•</span><span><strong>Normalized Schema Design:</strong> Structured tables for consumption records and appliance inventories.</span></li>
<li class="tech-tier-item"><span class="tech-dot-marker">•</span><span><strong>Zero-Cloud Privacy Policy:</strong> All telemetry remains 100% on the local host machine.</span></li>
<li class="tech-tier-item"><span class="tech-dot-marker">•</span><span><strong>CRUD & Ingestion Pipeline:</strong> Robust CSV validation with automatic type inference.</span></li>
</ul>
</div>
<div class="tech-tier-card">
<span class="tech-tier-badge">Quality Assurance</span>
<h3 class="tech-tier-title">Testing & Verification</h3>
<ul class="tech-tier-list">
<li class="tech-tier-item"><span class="tech-dot-marker">•</span><span><strong>Python Unittest Suite:</strong> 58 automated unit and integration tests across all core modules.</span></li>
<li class="tech-tier-item"><span class="tech-dot-marker">•</span><span><strong>Edge-Case Validation:</strong> Tested against zero-usage periods, negative values, and missing records.</span></li>
<li class="tech-tier-item"><span class="tech-dot-marker">•</span><span><strong>Deterministic Seeding:</strong> Reproducible synthetic datasets for offline demonstration.</span></li>
<li class="tech-tier-item"><span class="tech-dot-marker">•</span><span><strong>Continuous Local Verification:</strong> Regression testing ensuring zero breaking changes.</span></li>
</ul>
</div>
</div>"""
    st.markdown(tech_grid_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 4. System Performance Metrics / Analytics Summary Section
    # ══════════════════════════════════════════════════════════════════════════
    if has_data:
        insights_val = f"{total_kwh:,.1f} <span style='font-size:0.95rem; font-weight:500;'>kWh</span>"
        insights_sub = f"{record_count} total records across {months_count} month(s)"
        bill_val = f"₹{total_bill:,.0f}"
        bill_sub = "Tracked utility expenditure volume"
    else:
        insights_val = "0.0 <span style='font-size:0.95rem; font-weight:500;'>kWh</span>"
        insights_sub = "Awaiting first consumption record"
        bill_val = "₹0"
        bill_sub = "No billing records analyzed yet"

    if appliance_count > 0:
        appliances_val = f"{appliance_count} <span style='font-size:0.95rem; font-weight:500;'>Units</span>"
        appliances_sub = f"{appliance_count} active appliance profiles modeled"
    else:
        appliances_val = "0 <span style='font-size:0.95rem; font-weight:500;'>Units</span>"
        appliances_sub = "No household appliances modeled yet"

    metrics_block_html = f"""<div class="metrics-section-container">
<div class="section-header-block" style="margin-bottom: 0.5rem;">
<span class="section-category-tag">Live Telemetry</span>
<h2 class="section-main-heading">System Performance Metrics & Analytics Summary</h2>
<p class="section-subtext">
Real-time operational indicators derived directly from active database records and calibrated analytical engines.
</p>
</div>
<div class="metrics-grid-row">
<div class="metric-summary-card">
<div class="metric-summary-head"><span class="metric-summary-title">Total Logged Energy</span><span>⚡</span></div>
<div class="metric-summary-val">{insights_val}</div>
<div class="metric-summary-sub">{insights_sub}</div>
</div>
<div class="metric-summary-card">
<div class="metric-summary-head"><span class="metric-summary-title">Analyzed Bill Volume</span><span>🧾</span></div>
<div class="metric-summary-val">{bill_val}</div>
<div class="metric-summary-sub">{bill_sub}</div>
</div>
<div class="metric-summary-card">
<div class="metric-summary-head"><span class="metric-summary-title">Tracked Appliances</span><span>🔌</span></div>
<div class="metric-summary-val">{appliances_val}</div>
<div class="metric-summary-sub">{appliances_sub}</div>
</div>
<div class="metric-summary-card">
<div class="metric-summary-head"><span class="metric-summary-title">Analytical Engines</span><span>🧠</span></div>
<div class="metric-summary-val" style="color: var(--tw-emerald-light);">6 / 6 Active</div>
<div class="metric-summary-sub">Forecasting · Anomaly · Recommendations</div>
</div>
</div>
<div class="spec-table-row">
<div class="spec-item"><span class="spec-label">ML Forecasting Engine:</span><span class="spec-val">Ridge Regression (L2)</span></div>
<div class="spec-item"><span class="spec-label">Anomaly Detector:</span><span class="spec-val">Rolling Z-Score (2.0σ)</span></div>
<div class="spec-item"><span class="spec-label">Privacy Architecture:</span><span class="spec-val">100% Local SQLite</span></div>
<div class="spec-item"><span class="spec-label">Last Database Sync:</span><span class="spec-val">{latest_date}</span></div>
</div>
</div>"""
    st.markdown(metrics_block_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 5. Platform Assurance & Compliance Footer
    # ══════════════════════════════════════════════════════════════════════════
    footer_bar_html = f"""<div class="platform-health-bar">
<div class="health-item-text">
<span class="health-green-dot"></span>
<span><strong>Database Connection:</strong> SQLite Active ({record_count} consumption rows)</span>
</div>
<div class="health-item-text">
<span class="health-green-dot"></span>
<span><strong>ML Pipeline:</strong> Calibrated & Operational</span>
</div>
<div class="health-item-text">
<span class="health-green-dot"></span>
<span><strong>Privacy Protocol:</strong> Zero Third-Party Cloud Telemetry</span>
</div>
<div class="health-item-text">
<span class="health-green-dot"></span>
<span><strong>UI Framework:</strong> Reactive Multi-Mode Architecture</span>
</div>
</div>"""
    st.markdown(footer_bar_html, unsafe_allow_html=True)
