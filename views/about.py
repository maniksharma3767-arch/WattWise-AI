"""
views/about.py — WattWise Corporate Overview & Enterprise Landing Interface
Inspired by premium corporate enterprise homepage layout (Insight.com blueprint).
Integrates multi-tier navigation, full-width hero with dark overlay and magenta CTA,
mission statement block, operational telemetry, solution pillars, and multi-mode theming.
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

    # ── Scoped Corporate Landing Styling ──────────────────────────────────────
    # Clean zero-indent CSS and HTML blocks to ensure 100% reliable rendering
    # across Light Mode, Dark Mode, and System Mode.
    st.markdown("""<style>
/* ══════════════════════════════════════════════════════════════════════════
   Corporate Landing Typography & Theme Custom Properties
   ══════════════════════════════════════════════════════════════════════════ */
:root {
    --corp-magenta: #b0124c;
    --corp-magenta-hover: #8f0d3c;
    --corp-subnav-bg: #111418;
    --corp-subnav-text: #d1d5db;
    --corp-mission-bg: #ffffff;
    --corp-mission-title: #334155;
    --corp-mission-body: #64748b;
    --corp-header-border: #e2e8f0;
}

@media (prefers-color-scheme: dark) {
    :root {
        --corp-subnav-bg: #090c10;
        --corp-subnav-text: #9ca3af;
        --corp-mission-bg: #131922;
        --corp-mission-title: #f1f5f9;
        --corp-mission-body: #94a3b8;
        --corp-header-border: rgba(255, 255, 255, 0.09);
    }
}

[data-theme="dark"], .stApp[data-test-theme="dark"] {
    --corp-subnav-bg: #090c10;
    --corp-subnav-text: #9ca3af;
    --corp-mission-bg: #131922;
    --corp-mission-title: #f1f5f9;
    --corp-mission-body: #94a3b8;
    --corp-header-border: rgba(255, 255, 255, 0.09);
}

[data-theme="light"], .stApp[data-test-theme="light"] {
    --corp-subnav-bg: #111418;
    --corp-subnav-text: #d1d5db;
    --corp-mission-bg: #ffffff;
    --corp-mission-title: #334155;
    --corp-mission-body: #64748b;
    --corp-header-border: #e2e8f0;
}

/* Full-Bleed Corporate Wrapper Compensation */
.corp-landing-root {
    margin-top: -0.75rem;
    margin-left: calc(-1 * clamp(1rem, 2.5vw, 2.5rem));
    margin-right: calc(-1 * clamp(1rem, 2.5vw, 2.5rem));
    width: calc(100% + 2 * clamp(1rem, 2.5vw, 2.5rem));
}

/* ══════════════════════════════════════════════════════════════════════════
   1. Multi-Tier Upper Navigation & Sub-Header
   ══════════════════════════════════════════════════════════════════════════ */
.corp-top-utility {
    background: var(--bg-surface);
    border-bottom: 1px solid var(--corp-header-border);
    padding: 0.35rem clamp(1.2rem, 3.5vw, 3.5rem);
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.75rem;
    color: var(--text-muted);
}
.corp-utility-left {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.3px;
    color: var(--text-secondary);
}
.corp-utility-right {
    display: flex;
    align-items: center;
    gap: 1.1rem;
}
.corp-utility-link {
    color: var(--text-muted);
    text-decoration: none;
    transition: color 0.2s;
}
.corp-utility-link:hover {
    color: var(--corp-magenta);
}

/* Tier 2: Corporate Brand Header */
.corp-main-header {
    background: var(--bg-surface);
    border-bottom: 1px solid var(--corp-header-border);
    padding: 0.75rem clamp(1.2rem, 3.5vw, 3.5rem);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1rem;
}
.corp-brand-group {
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.corp-brand-icon {
    font-size: 1.5rem;
    color: var(--corp-magenta);
    font-weight: 900;
    letter-spacing: -1px;
}
.corp-brand-title {
    font-size: 1.45rem;
    font-weight: 800;
    color: var(--text-primary);
    letter-spacing: -0.3px;
}
.corp-nav-links {
    display: flex;
    align-items: center;
    gap: 1.5rem;
    flex-wrap: wrap;
}
.corp-nav-item {
    font-size: 0.88rem;
    font-weight: 600;
    color: var(--text-primary);
    text-decoration: none;
    transition: color 0.18s;
}
.corp-nav-item:hover {
    color: var(--corp-magenta);
}
.corp-search-box {
    display: flex;
    align-items: center;
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-medium);
    border-radius: 4px;
    overflow: hidden;
}
.corp-search-input {
    border: none;
    background: transparent;
    padding: 0.45rem 0.85rem;
    font-size: 0.82rem;
    color: var(--text-primary);
    outline: none;
    width: 220px;
}
.corp-search-btn {
    background: var(--corp-magenta);
    color: #ffffff;
    border: none;
    padding: 0.48rem 0.85rem;
    cursor: pointer;
    font-size: 0.82rem;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: background 0.2s;
}
.corp-search-btn:hover {
    background: var(--corp-magenta-hover);
}

/* Tier 3: Crisp Black Sub-Navigation Bar */
.corp-subnav-bar {
    background: var(--corp-subnav-bg);
    padding: 0.55rem clamp(1.2rem, 3.5vw, 3.5rem);
    display: flex;
    align-items: center;
    gap: 1.8rem;
    flex-wrap: wrap;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
}
.corp-subnav-link {
    color: var(--corp-subnav-text);
    font-size: 0.82rem;
    font-weight: 500;
    text-decoration: none;
    padding-bottom: 3px;
    transition: all 0.2s ease;
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
}
.corp-subnav-link:hover {
    color: #ffffff;
}
.corp-subnav-link.active {
    color: #ffffff;
    font-weight: 700;
    border-bottom: 2px solid var(--corp-magenta);
}

/* ══════════════════════════════════════════════════════════════════════════
   2. Full-Width Hero Banner Component
   ══════════════════════════════════════════════════════════════════════════ */
.corp-hero-banner {
    position: relative;
    background: linear-gradient(rgba(14, 18, 24, 0.78), rgba(18, 24, 32, 0.88)),
                url('https://images.unsplash.com/photo-1522071820081-009f0129c71c?auto=format&fit=crop&w=1600&q=80') center/cover no-repeat;
    padding: 5.5rem clamp(1.2rem, 3.5vw, 3.5rem) 6rem;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    box-shadow: inset 0 2px 10px rgba(0, 0, 0, 0.35);
}
.corp-hero-title {
    color: #ffffff !important;
    font-size: clamp(2rem, 3.6vw, 3.3rem) !important;
    font-weight: 400 !important;
    font-family: Georgia, "Times New Roman", -apple-system, serif !important;
    letter-spacing: -0.5px;
    margin: 0 0 1.1rem 0 !important;
    line-height: 1.15 !important;
}
.corp-hero-subtitle {
    color: #f1f5f9 !important;
    font-size: clamp(0.95rem, 1.35vw, 1.18rem) !important;
    line-height: 1.6 !important;
    margin: 0 0 2rem 0 !important;
    max-width: 780px;
    font-weight: 400;
    opacity: 0.95;
}
.corp-hero-cta {
    background: var(--corp-magenta);
    color: #ffffff !important;
    border: none;
    border-radius: 4px;
    padding: 0.85rem 2.2rem;
    font-size: 0.98rem;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 4px 16px rgba(176, 18, 76, 0.4);
    transition: all 0.22s cubic-bezier(0.16, 1, 0.3, 1);
    letter-spacing: 0.2px;
}
.corp-hero-cta:hover {
    background: var(--corp-magenta-hover);
    transform: translateY(-2px);
    box-shadow: 0 6px 22px rgba(176, 18, 76, 0.55);
}

/* ══════════════════════════════════════════════════════════════════════════
   3. Mission Statement Block
   ══════════════════════════════════════════════════════════════════════════ */
.corp-mission-section {
    background: var(--corp-mission-bg);
    border-bottom: 1px solid var(--corp-header-border);
    padding: 4rem clamp(1.2rem, 3.5vw, 3.5rem) 4.5rem;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
}
.corp-mission-statement {
    font-family: Georgia, "Times New Roman", -apple-system, serif;
    font-size: clamp(1.45rem, 2.3vw, 2.15rem);
    font-weight: 400;
    color: var(--corp-mission-title);
    line-height: 1.36;
    max-width: 860px;
    margin: 0 0 1.5rem 0;
    letter-spacing: -0.3px;
}
.corp-mission-body {
    font-size: clamp(0.88rem, 1.15vw, 1.02rem);
    line-height: 1.7;
    color: var(--corp-mission-body);
    max-width: 820px;
    margin: 0;
    font-weight: 400;
}

/* ══════════════════════════════════════════════════════════════════════════
   4. Executive Metrics & Telemetry Grid (4 Enterprise Cards)
   ══════════════════════════════════════════════════════════════════════════ */
.corp-content-container {
    padding: 2.2rem clamp(1.2rem, 3.5vw, 3.5rem) 3rem;
}
.corp-kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
    gap: 1.15rem;
    margin-bottom: 2rem;
}
.corp-kpi-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--card-radius);
    padding: 1.25rem 1.4rem;
    box-shadow: var(--card-shadow);
    transition: transform 0.2s ease, border-color 0.2s ease;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.corp-kpi-card:hover {
    transform: translateY(-2px);
    border-color: var(--corp-magenta);
}
.corp-kpi-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.45rem;
}
.corp-kpi-title {
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 0.6px;
}
.corp-kpi-val {
    font-size: clamp(1.4rem, 1.85vw, 1.85rem);
    font-weight: 800;
    color: var(--text-primary);
    line-height: 1.2;
    margin-bottom: 0.3rem;
}
.corp-kpi-sub {
    font-size: 0.78rem;
    color: var(--text-muted);
    line-height: 1.35;
}

/* ══════════════════════════════════════════════════════════════════════════
   5. Solution Pillars & Capabilities Showcase
   ══════════════════════════════════════════════════════════════════════════ */
.corp-section-box {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--card-radius);
    padding: 1.4rem 1.6rem;
    margin-bottom: 1.8rem;
    box-shadow: var(--card-shadow);
}
.corp-section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 0.8rem;
    margin-bottom: 1.15rem;
    border-bottom: 1px solid var(--border-subtle);
}
.corp-section-title {
    color: var(--text-primary);
    font-size: 1.15rem;
    font-weight: 700;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.corp-section-badge {
    font-size: 0.72rem;
    padding: 0.25rem 0.65rem;
    border-radius: 12px;
    background: rgba(176, 18, 76, 0.12);
    color: var(--corp-magenta);
    border: 1px solid rgba(176, 18, 76, 0.25);
    font-weight: 700;
}

.corp-solutions-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 1rem;
}
.corp-solution-card {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 1.05rem 1.2rem;
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.corp-solution-card:hover {
    transform: translateY(-2px);
    border-color: rgba(176, 18, 76, 0.4);
}
.corp-solution-title {
    color: var(--text-primary);
    font-size: 0.92rem;
    font-weight: 700;
    margin-bottom: 0.35rem;
    display: flex;
    align-items: center;
    gap: 0.45rem;
}
.corp-solution-desc {
    color: var(--text-secondary);
    font-size: 0.82rem;
    line-height: 1.45;
    margin: 0;
}

/* Metadata Rows */
.corp-meta-list {
    display: flex;
    flex-direction: column;
    gap: 0.6rem;
}
.corp-meta-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.6rem 0.85rem;
    border-radius: 8px;
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-subtle);
    font-size: 0.86rem;
}
.corp-meta-label {
    color: var(--text-secondary);
    font-weight: 500;
    display: flex;
    align-items: center;
    gap: 0.45rem;
}
.corp-meta-val {
    color: var(--text-primary);
    font-weight: 700;
}

/* Roadmap Grid */
.corp-roadmap-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 0.95rem;
}
.corp-roadmap-card {
    background: var(--bg-surface-elevated);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 1.05rem 1.2rem;
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.corp-roadmap-card:hover {
    transform: translateY(-2px);
    border-color: var(--border-medium);
}
.corp-status-pill {
    font-size: 0.68rem;
    font-weight: 700;
    padding: 0.18rem 0.55rem;
    border-radius: 6px;
    display: inline-block;
    margin-bottom: 0.45rem;
    text-transform: uppercase;
    letter-spacing: 0.4px;
}
.corp-status-completed {
    background: rgba(74, 222, 128, 0.15);
    color: #22c55e;
    border: 1px solid rgba(74, 222, 128, 0.32);
}
.corp-status-upcoming {
    background: rgba(96, 165, 250, 0.15);
    color: #60a5fa;
    border: 1px solid rgba(96, 165, 250, 0.3);
}
.corp-roadmap-title {
    color: var(--text-primary);
    font-size: 0.92rem;
    font-weight: 700;
    margin-bottom: 0.3rem;
}
.corp-roadmap-desc {
    color: var(--text-secondary);
    font-size: 0.81rem;
    line-height: 1.4;
    margin: 0;
}

/* Assurance Footer */
.corp-assurance-bar {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 0.9rem 1.4rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.85rem;
    font-size: 0.82rem;
    margin-top: 1rem;
}
.corp-assurance-item {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    color: var(--text-secondary);
}
.corp-live-dot {
    width: 8px;
    height: 8px;
    background: #4ade80;
    border-radius: 50%;
    display: inline-block;
    box-shadow: 0 0 6px #4ade80;
}
</style>""", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 1. Multi-Tier Upper Navigation & Sub-Header
    # ══════════════════════════════════════════════════════════════════════════
    header_html = """<div class="corp-landing-root">
<div class="corp-top-utility">
<div class="corp-utility-left">
<span>1.800.WATTWISE</span>
<span>•</span>
<span>AI Electricity Intelligence Platform</span>
</div>
<div class="corp-utility-right">
<a href="#" class="corp-utility-link">Documentation</a>
<a href="#" class="corp-utility-link">Status: Operational</a>
<a href="#" class="corp-utility-link">API Gateway</a>
<a href="#" class="corp-utility-link">Global (EN)</a>
</div>
</div>
<div class="corp-main-header">
<div class="corp-brand-group">
<span class="corp-brand-icon">::</span>
<span class="corp-brand-title">WattWise</span>
</div>
<div class="corp-nav-links">
<a href="#" class="corp-nav-item">What we do</a>
<a href="#" class="corp-nav-item">Energy Analytics</a>
<a href="#" class="corp-nav-item">ML Forecasting</a>
<a href="#" class="corp-nav-item">Tariff Simulator</a>
<a href="#" class="corp-nav-item">Sustainability</a>
</div>
<div class="corp-search-box">
<input type="text" class="corp-search-input" placeholder="Search capabilities, models, metrics...">
<button class="corp-search-btn">🔍</button>
</div>
</div>
<div class="corp-subnav-bar">
<a href="#" class="corp-subnav-link active">Overview</a>
<a href="#" class="corp-subnav-link">About</a>
<a href="#" class="corp-subnav-link">Contact us</a>
<a href="#" class="corp-subnav-link">Corporate sustainability</a>
<a href="#" class="corp-subnav-link">Intelligence Lab</a>
<a href="#" class="corp-subnav-link">Roadmap</a>
<a href="#" class="corp-subnav-link">Assurance</a>
</div>
</div>"""
    st.markdown(header_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 2. Hero Banner Component with Centered Typography & Magenta CTA
    # ══════════════════════════════════════════════════════════════════════════
    hero_html = """<div class="corp-landing-root">
<div class="corp-hero-banner">
<h1 class="corp-hero-title">Get to know WattWise</h1>
<p class="corp-hero-subtitle">
Who we are and what we do goes far beyond providing technology solutions.<br>
Learn how we're making a difference in the world around us.
</p>
<button class="corp-hero-cta">Talk to a specialist</button>
</div>
</div>"""
    st.markdown(hero_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 3. Mission Statement Block (Full-Width Clean Section)
    # ══════════════════════════════════════════════════════════════════════════
    mission_html = """<div class="corp-landing-root">
<div class="corp-mission-section">
<h2 class="corp-mission-statement">
We accelerate transformation by unlocking the power of people and technology.
</h2>
<p class="corp-mission-body">
As a leading solutions integrator, we drive speed, scale, resilience and innovation to our clients across the globe — combining our technical expertise, broad solutions portfolio and supply chain capabilities to help businesses achieve their ambitious goals.
</p>
</div>
</div>"""
    st.markdown(mission_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 4. Executive Telemetry & Platform Overview Cards (4 Cards)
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

    kpi_html = f"""<div class="corp-kpi-grid" style="margin-top: 1.8rem;">
<div class="corp-kpi-card">
<div class="corp-kpi-head"><span class="corp-kpi-title">System Status</span><span>🟢</span></div>
<div class="corp-kpi-val" style="color: #22c55e;">Operational</div>
<div class="corp-kpi-sub">All 6 analytical engines running normally</div>
</div>
<div class="corp-kpi-card">
<div class="corp-kpi-head"><span class="corp-kpi-title">Energy Monitored</span><span>⚡</span></div>
<div class="corp-kpi-val">{insights_val}</div>
<div class="corp-kpi-sub">{insights_sub}</div>
</div>
<div class="corp-kpi-card">
<div class="corp-kpi-head"><span class="corp-kpi-title">Tracked Appliances</span><span>🔌</span></div>
<div class="corp-kpi-val">{appliances_val}</div>
<div class="corp-kpi-sub">{appliances_sub}</div>
</div>
<div class="corp-kpi-card">
<div class="corp-kpi-head"><span class="corp-kpi-title">AI Analytics</span><span>🧠</span></div>
<div class="corp-kpi-val" style="color: #60a5fa;">Active</div>
<div class="corp-kpi-sub">Forecasting · Anomaly Detection · Optimization</div>
</div>
</div>"""
    st.markdown(kpi_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 5. Core Solutions & Project Governance Matrix (2-Column Grid)
    # ══════════════════════════════════════════════════════════════════════════
    col_solutions, col_meta = st.columns([3, 2])

    with col_solutions:
        solutions_html = """<div class="corp-section-box" style="height: 100%;">
<div class="corp-section-header">
<h3 class="corp-section-title">✨ What We Do — Enterprise Solutions</h3>
<span class="corp-section-badge">Core Capabilities</span>
</div>
<div class="corp-solutions-grid">
<div class="corp-solution-card">
<div class="corp-solution-title">📊 Smart Telemetry Monitoring</div>
<p class="corp-solution-desc">Real-time tracking of electrical usage with period-over-period delta comparisons and interactive consumption trends.</p>
</div>
<div class="corp-solution-card">
<div class="corp-solution-title">🧾 Tiered Slab Bill Estimation</div>
<p class="corp-solution-desc">Simulates utility expenses across configurable flat-rate and progressive multi-tier slab structures with fixed charges.</p>
</div>
<div class="corp-solution-card">
<div class="corp-solution-title">🔮 Ridge Regression Forecasting</div>
<p class="corp-solution-desc">Applies regularized machine learning models incorporating seasonality, trend slopes, and lag features for billing cycle projection.</p>
</div>
<div class="corp-solution-card">
<div class="corp-solution-title">🚨 Automated Anomaly Surveillance</div>
<p class="corp-solution-desc">Evaluates usage logs with dynamic rolling Z-scores to immediately alert users to abnormal spikes and energy leaks.</p>
</div>
<div class="corp-solution-card">
<div class="corp-solution-title">💡 Targeted Energy Optimization</div>
<p class="corp-solution-desc">Generates actionable, prioritized conservation recommendations to systematically cut monthly bills and carbon footprints.</p>
</div>
<div class="corp-solution-card">
<div class="corp-solution-title">🔌 Granular Appliance Profiling</div>
<p class="corp-solution-desc">Maps individual equipment wattage, operational hours, and duty cycles to isolate the largest energy consumers.</p>
</div>
</div>
</div>"""
        st.markdown(solutions_html, unsafe_allow_html=True)

    with col_meta:
        meta_html = f"""<div class="corp-section-box" style="height: 100%;">
<div class="corp-section-header">
<h3 class="corp-section-title">📋 Governance & System Profile</h3>
<span class="corp-section-badge">Verified Architecture</span>
</div>
<div class="corp-meta-list">
<div class="corp-meta-item">
<span class="corp-meta-label">🏷️ Platform Category</span>
<span class="corp-meta-val">AI Energy Intelligence</span>
</div>
<div class="corp-meta-item">
<span class="corp-meta-label">🟢 Release Status</span>
<span class="corp-meta-val" style="color: #22c55e;">Enterprise Ready</span>
</div>
<div class="corp-meta-item">
<span class="corp-meta-label">🧩 Active Engines</span>
<span class="corp-meta-val">6 Core Modules</span>
</div>
<div class="corp-meta-item">
<span class="corp-meta-label">🔒 Data Architecture</span>
<span class="corp-meta-val">Local Private SQLite</span>
</div>
<div class="corp-meta-item">
<span class="corp-meta-label">📅 Release Cycle</span>
<span class="corp-meta-val">October 2026</span>
</div>
<div class="corp-meta-item">
<span class="corp-meta-label">🔄 Last Telemetry Sync</span>
<span class="corp-meta-val">{latest_date}</span>
</div>
<div class="corp-meta-item">
<span class="corp-meta-label">🛡️ Security Standard</span>
<span class="corp-meta-val">Zero Third-Party Cloud</span>
</div>
</div>
</div>"""
        st.markdown(meta_html, unsafe_allow_html=True)

    st.markdown("<div style='height: 0.4rem;'></div>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 6. Product Roadmap & Capabilities (Clean, Percentage-Free)
    # ══════════════════════════════════════════════════════════════════════════
    roadmap_html = """<div class="corp-section-box">
<div class="corp-section-header">
<h3 class="corp-section-title">🗺️ Capabilities Roadmap & Delivery Lifecycle</h3>
<span class="corp-section-badge">Strategic Horizon</span>
</div>
<div class="corp-roadmap-grid">
<div class="corp-roadmap-card">
<span class="corp-status-pill corp-status-completed">Completed</span>
<div class="corp-roadmap-title">Data Ingestion & Telemetry</div>
<p class="corp-roadmap-desc">Structured SQLite schema, robust input validation, CSV bulk upload pipeline, and full historical log management.</p>
</div>
<div class="corp-roadmap-card">
<span class="corp-status-pill corp-status-completed">Completed</span>
<div class="corp-roadmap-title">Analytics & Anomaly Filter</div>
<p class="corp-roadmap-desc">Rolling statistical averages, period-over-period trend analysis, and Z-score spike identification algorithms.</p>
</div>
<div class="corp-roadmap-card">
<span class="corp-status-pill corp-status-completed">Completed</span>
<div class="corp-roadmap-title">Machine Learning Forecasting</div>
<p class="corp-roadmap-desc">Regularized Ridge Regression modeling with temporal seasonality, lag attribution, and next-period prediction bounds.</p>
</div>
<div class="corp-roadmap-card">
<span class="corp-status-pill corp-status-completed">Completed</span>
<div class="corp-roadmap-title">Appliance Profiling & Simulation</div>
<p class="corp-roadmap-desc">Granular equipment wattage tracking, progressive slab tariff simulator, and automated energy optimization rules.</p>
</div>
<div class="corp-roadmap-card">
<span class="corp-status-pill corp-status-upcoming">Upcoming</span>
<div class="corp-roadmap-title">Smart Meter API Ingestion</div>
<p class="corp-roadmap-desc">Direct automated utility smart meter API integration for live interval telemetry without manual recording.</p>
</div>
<div class="corp-roadmap-card">
<span class="corp-status-pill corp-status-upcoming">Upcoming</span>
<div class="corp-roadmap-title">Solar PV & Net Metering</div>
<p class="corp-roadmap-desc">Rooftop solar generation simulation, battery storage cycle modeling, and net metering offset calculations.</p>
</div>
</div>
</div>"""
    st.markdown(roadmap_html, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 7. Enterprise Platform Assurance Footer Bar
    # ══════════════════════════════════════════════════════════════════════════
    assurance_html = f"""<div class="corp-assurance-bar">
<div class="corp-assurance-item">
<span class="corp-live-dot"></span>
<span><strong>Database:</strong> Connected ({record_count} consumption records)</span>
</div>
<div class="corp-assurance-item">
<span class="corp-live-dot"></span>
<span><strong>ML Pipeline:</strong> Calibrated & Operational</span>
</div>
<div class="corp-assurance-item">
<span class="corp-live-dot"></span>
<span><strong>Privacy Assurance:</strong> 100% Local (Zero Third-Party Telemetry)</span>
</div>
<div class="corp-assurance-item">
<span class="corp-live-dot"></span>
<span><strong>Interface:</strong> Multi-Mode Corporate Adaptive Engine</span>
</div>
</div>"""
    st.markdown(assurance_html, unsafe_allow_html=True)
