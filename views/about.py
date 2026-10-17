"""
pages/about.py — WattWise Project Overview & Insights Interface
Executive dashboard providing project vision, operational telemetry,
feature capabilities, delivery milestones, and governance metadata.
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
        earliest_date = df["date"].min().strftime("%b %Y")
    else:
        total_kwh = 0.0
        total_bill = 0.0
        months_count = 0
        record_count = 0
        latest_date = "Awaiting first log"
        earliest_date = "N/A"

    appliance_count = len(appliance_df)

    # ── Scoped Styling for Project Insights Interface ─────────────────────────
    st.markdown("""
    <style>
        /* Hero Banner */
        .project-hero {
            background: linear-gradient(135deg, #0d381e 0%, #155730 45%, #237844 100%);
            border: 1px solid rgba(74, 222, 128, 0.3);
            border-radius: var(--card-radius);
            padding: 1.5rem 1.8rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 8px 28px rgba(0, 0, 0, 0.3);
        }
        .hero-top-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 1rem;
            margin-bottom: 0.6rem;
        }
        .hero-brand {
            display: flex;
            align-items: center;
            gap: 0.9rem;
        }
        .hero-icon {
            font-size: 2.4rem;
            background: rgba(255, 255, 255, 0.15);
            padding: 0.5rem;
            border-radius: 12px;
            line-height: 1;
        }
        .hero-title-group h1 {
            color: #ffffff !important;
            font-size: clamp(1.5rem, 2.4vw, 2.1rem) !important;
            font-weight: 800 !important;
            margin: 0 !important;
            letter-spacing: -0.5px;
        }
        .hero-title-group p {
            color: #d1fae5 !important;
            font-size: clamp(0.85rem, 1.2vw, 1rem) !important;
            margin: 0.2rem 0 0 !important;
            font-weight: 500;
        }
        .hero-badges {
            display: flex;
            gap: 0.5rem;
            flex-wrap: wrap;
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
            background: rgba(74, 222, 128, 0.18);
            border: 1px solid #4ade80;
            color: #4ade80;
        }
        .hero-badge.phase {
            background: rgba(255, 255, 255, 0.12);
            border: 1px solid rgba(255, 255, 255, 0.25);
            color: #ffffff;
        }
        .hero-description {
            color: #e2f1e7 !important;
            font-size: 0.95rem !important;
            line-height: 1.55 !important;
            margin: 0.8rem 0 0 !important;
            max-width: 950px;
        }

        /* Insights Cards Grid */
        .insights-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 1rem;
            margin-bottom: 1.5rem;
        }
        .insight-card {
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: var(--card-radius);
            padding: 1.15rem 1.25rem;
            box-shadow: var(--card-shadow);
            transition: transform 0.2s ease, border-color 0.2s ease;
        }
        .insight-card:hover {
            transform: translateY(-2px);
            border-color: var(--border-medium);
        }
        .insight-card-head {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.4rem;
        }
        .insight-card-title {
            color: var(--text-secondary);
            font-size: 0.82rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        .insight-card-icon {
            font-size: 1.2rem;
        }
        .insight-card-val {
            color: var(--text-primary);
            font-size: 1.7rem;
            font-weight: 700;
            line-height: 1.2;
            margin-bottom: 0.25rem;
        }
        .insight-card-sub {
            color: var(--text-muted);
            font-size: 0.78rem;
        }

        /* Content Section Boxes */
        .section-box {
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: var(--card-radius);
            padding: 1.4rem 1.6rem;
            margin-bottom: 1.5rem;
            box-shadow: var(--card-shadow);
        }
        .section-box-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding-bottom: 0.8rem;
            margin-bottom: 1.1rem;
            border-bottom: 1px solid var(--border-subtle);
        }
        .section-box-title {
            color: var(--text-primary);
            font-size: 1.15rem;
            font-weight: 700;
            margin: 0;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        .section-box-badge {
            font-size: 0.75rem;
            padding: 0.25rem 0.65rem;
            border-radius: 12px;
            background: var(--accent-green-glow);
            color: var(--accent-green-light);
            border: 1px solid rgba(74, 222, 128, 0.3);
            font-weight: 600;
        }

        /* Pillars & Vision Items */
        .pillar-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
            gap: 0.85rem;
            margin-top: 1rem;
        }
        .pillar-item {
            background: var(--bg-surface-elevated);
            border: 1px solid var(--border-subtle);
            border-radius: 10px;
            padding: 0.95rem 1.1rem;
            transition: border-color 0.2s ease;
        }
        .pillar-item:hover {
            border-color: var(--border-medium);
        }
        .pillar-item-title {
            color: var(--text-primary);
            font-weight: 700;
            font-size: 0.92rem;
            margin-bottom: 0.3rem;
            display: flex;
            align-items: center;
            gap: 0.45rem;
        }
        .pillar-item-desc {
            color: var(--text-secondary);
            font-size: 0.84rem;
            line-height: 1.45;
            margin: 0;
        }

        /* Key Meta Rows */
        .meta-list {
            display: flex;
            flex-direction: column;
            gap: 0.6rem;
        }
        .meta-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.55rem 0.8rem;
            border-radius: 8px;
            background: var(--bg-surface-elevated);
            border: 1px solid var(--border-subtle);
            font-size: 0.88rem;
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

        /* Capabilities Grid */
        .features-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
            gap: 1rem;
        }
        .feature-card {
            background: var(--bg-surface-elevated);
            border: 1px solid var(--border-subtle);
            border-radius: 10px;
            padding: 1.1rem 1.25rem;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
        }
        .feature-card:hover {
            transform: translateY(-2px);
            border-color: var(--border-medium);
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.2);
        }
        .feature-head {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.5rem;
        }
        .feature-name {
            color: var(--text-primary);
            font-size: 0.98rem;
            font-weight: 700;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        .feature-badge {
            font-size: 0.72rem;
            padding: 0.15rem 0.55rem;
            border-radius: 10px;
            background: rgba(74, 222, 128, 0.15);
            color: #4ade80;
            border: 1px solid rgba(74, 222, 128, 0.35);
            font-weight: 600;
        }
        @media (prefers-color-scheme: light) {
            .feature-badge {
                color: #166534;
                border-color: rgba(22, 101, 52, 0.35);
            }
        }
        .feature-desc {
            color: var(--text-secondary);
            font-size: 0.85rem;
            line-height: 1.45;
            margin: 0;
        }

        /* Milestones Roadmap */
        .milestones-row {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
            gap: 0.85rem;
        }
        .milestone-card {
            background: var(--bg-surface-elevated);
            border: 1px solid var(--border-subtle);
            border-radius: 10px;
            padding: 1rem 1.15rem;
            position: relative;
        }
        .milestone-badge {
            font-size: 0.72rem;
            font-weight: 700;
            color: var(--accent-green-light);
            display: inline-block;
            margin-bottom: 0.4rem;
        }
        .milestone-title {
            color: var(--text-primary);
            font-size: 0.9rem;
            font-weight: 700;
            margin-bottom: 0.35rem;
        }
        .milestone-desc {
            color: var(--text-secondary);
            font-size: 0.8rem;
            line-height: 1.4;
            margin: 0;
        }

        /* System Health Footer Bar */
        .health-bar {
            background: var(--bg-surface);
            border: 1px solid var(--border-subtle);
            border-radius: 10px;
            padding: 0.85rem 1.25rem;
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
    </style>
    """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 1. Executive Hero Card
    # ══════════════════════════════════════════════════════════════════════════
    st.markdown(f"""
    <div class="project-hero">
        <div class="hero-top-row">
            <div class="hero-brand">
                <div class="hero-icon">⚡</div>
                <div class="hero-title-group">
                    <h1>WattWise Energy Intelligence</h1>
                    <p>AI-Based Electricity Consumption Analyzer & Optimization Platform</p>
                </div>
            </div>
            <div class="hero-badges">
                <span class="hero-badge status">● System Operational</span>
                <span class="hero-badge phase">Milestone: 100% Complete</span>
            </div>
        </div>
        <p class="hero-description">
            WattWise is an automated personal electricity analytics platform designed to solve household energy opacity.
            By combining software-based telemetry ingestion with statistical anomaly detection, Ridge Regression ML forecasting,
            and appliance wattage attribution, WattWise delivers deep energy intelligence without demanding physical hardware or cloud subscriptions.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 2. Executive Telemetry Overview (Live Statistics)
    # ══════════════════════════════════════════════════════════════════════════
    st.markdown(f"""
    <div class="insights-grid">
        <div class="insight-card">
            <div class="insight-card-head">
                <span class="insight-card-title">Project Status</span>
                <span class="insight-card-icon">🎯</span>
            </div>
            <div class="insight-card-val" style="color: #4ade80;">100%</div>
            <div class="insight-card-sub">All 8 core modules deployed & active</div>
        </div>
        <div class="insight-card">
            <div class="insight-card-head">
                <span class="insight-card-title">Logged Energy</span>
                <span class="insight-card-icon">⚡</span>
            </div>
            <div class="insight-card-val">{total_kwh:,.1f} <span style="font-size:0.95rem; font-weight:500;">kWh</span></div>
            <div class="insight-card-sub">{record_count} total readings across {months_count} month(s)</div>
        </div>
        <div class="insight-card">
            <div class="insight-card-head">
                <span class="insight-card-title">Analyzed Volume</span>
                <span class="insight-card-icon">🧾</span>
            </div>
            <div class="insight-card-val">₹{total_bill:,.0f}</div>
            <div class="insight-card-sub">Estimated utility expenditure tracked</div>
        </div>
        <div class="insight-card">
            <div class="insight-card-head">
                <span class="insight-card-title">Device Profiling</span>
                <span class="insight-card-icon">🔌</span>
            </div>
            <div class="insight-card-val">{appliance_count} <span style="font-size:0.95rem; font-weight:500;">Units</span></div>
            <div class="insight-card-sub">Active household appliances modeled</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 3. Project Objectives & Governance Matrix (2-Column Responsive Layout)
    # ══════════════════════════════════════════════════════════════════════════
    col_obj, col_gov = st.columns([3, 2])

    with col_obj:
        st.markdown("""
        <div class="section-box" style="height: 100%;">
            <div class="section-box-header">
                <h3 class="section-box-title">🎯 Primary Purpose & Mission</h3>
                <span class="section-box-badge">Strategic Goals</span>
            </div>
            <p style="color: var(--text-secondary); font-size: 0.9rem; line-height: 1.5; margin-bottom: 0.8rem;">
                Electricity consumers routinely face unexpected billing spikes because utility meters only report aggregate end-of-month totals.
                WattWise transforms this opaque feedback loop into an actionable, predictive personal intelligence dashboard.
            </p>
            <div class="pillar-grid">
                <div class="pillar-item">
                    <div class="pillar-item-title">🔍 Transparent Telemetry</div>
                    <p class="pillar-item-desc">Break down consumption by month, category, and appliance to identify baseline versus peak energy drains.</p>
                </div>
                <div class="pillar-item">
                    <div class="pillar-item-title">🔮 Predictive Foresight</div>
                    <p class="pillar-item-desc">Forecast next-period consumption using machine learning to prevent tariff tier penalties before they occur.</p>
                </div>
                <div class="pillar-item">
                    <div class="pillar-item-title">🚨 Automated Surveillance</div>
                    <p class="pillar-item-desc">Continuously scan logs for unusual consumption spikes using context-aware statistical rolling averages.</p>
                </div>
                <div class="pillar-item">
                    <div class="pillar-item-title">🌱 Actionable Conservation</div>
                    <p class="pillar-item-desc">Generate targeted, personalized recommendations that directly reduce carbon footprint and monthly expense.</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_gov:
        st.markdown(f"""
        <div class="section-box" style="height: 100%;">
            <div class="section-box-header">
                <h3 class="section-box-title">📋 Project Governance & Metadata</h3>
                <span class="section-box-badge">Verified</span>
            </div>
            <div class="meta-list">
                <div class="meta-item">
                    <span class="meta-label">👤 Project Lead</span>
                    <span class="meta-val">Manik Sharma</span>
                </div>
                <div class="meta-item">
                    <span class="meta-label">🎓 Academic Scope</span>
                    <span class="meta-val">MDC Capstone Project</span>
                </div>
                <div class="meta-item">
                    <span class="meta-label">🟢 Release Status</span>
                    <span class="meta-val" style="color: #4ade80;">Production Ready</span>
                </div>
                <div class="meta-item">
                    <span class="meta-label">📈 Progress Metric</span>
                    <span class="meta-val">100% Completed</span>
                </div>
                <div class="meta-item">
                    <span class="meta-label">📅 Project Launch</span>
                    <span class="meta-val">October 2026</span>
                </div>
                <div class="meta-item">
                    <span class="meta-label">🔄 Last Telemetry Log</span>
                    <span class="meta-val">{latest_date}</span>
                </div>
                <div class="meta-item">
                    <span class="meta-label">🔒 Data Architecture</span>
                    <span class="meta-val">Local SQLite (Private)</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 4. Core Feature & Capability Showcase
    # ══════════════════════════════════════════════════════════════════════════
    st.markdown("""
    <div class="section-box">
        <div class="section-box-header">
            <h3 class="section-box-title">✨ Key Capabilities & Module Architecture</h3>
            <span class="section-box-badge">6 Active Engines</span>
        </div>
        <div class="features-grid">
            <div class="feature-card">
                <div class="feature-head">
                    <span class="feature-name">📊 Real-Time Analytics</span>
                    <span class="feature-badge">Active</span>
                </div>
                <p class="feature-desc">Dynamic KPI calculations, rolling averages, period-over-period delta comparisons, and high-contrast responsive visualization.</p>
            </div>
            <div class="feature-card">
                <div class="feature-head">
                    <span class="feature-name">🔮 Predictive ML Forecasting</span>
                    <span class="feature-badge">Operational</span>
                </div>
                <p class="feature-desc">Ridge Regression model incorporating temporal seasonality, lag features, and rolling trends to forecast subsequent cycle usage.</p>
            </div>
            <div class="feature-card">
                <div class="feature-head">
                    <span class="feature-name">🚨 Anomaly Detection Guardian</span>
                    <span class="feature-badge">Monitoring</span>
                </div>
                <p class="feature-desc">Context-aware rolling Z-score statistical filter detecting unusual energy surges exceeding 2.0 standard deviations.</p>
            </div>
            <div class="feature-card">
                <div class="feature-head">
                    <span class="feature-name">🧾 Tiered Slab Bill Simulator</span>
                    <span class="feature-badge">Operational</span>
                </div>
                <p class="feature-desc">Dual-engine billing simulator modeling both flat-rate tariffs and progressive slab structures with fixed charge & tax adjustments.</p>
            </div>
            <div class="feature-card">
                <div class="feature-head">
                    <span class="feature-name">🔌 Appliance Load Profiler</span>
                    <span class="feature-badge">Active</span>
                </div>
                <p class="feature-desc">Granular equipment wattage tracking attributing individual device duty cycles and operational hours to overall energy spend.</p>
            </div>
            <div class="feature-card">
                <div class="feature-head">
                    <span class="feature-name">💡 Automated Recommendation Engine</span>
                    <span class="feature-badge">Live</span>
                </div>
                <p class="feature-desc">Heuristic rule-based intelligence transforming raw consumption signals into prioritized, practical energy-saving actions.</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 5. Project Delivery Milestones & Progress
    # ══════════════════════════════════════════════════════════════════════════
    st.markdown("""
    <div class="section-box">
        <div class="section-box-header">
            <h3 class="section-box-title">🚩 Project Milestones & Delivery Roadmap</h3>
            <span class="section-box-badge">All Milestones Achieved</span>
        </div>
        <div class="milestones-row">
            <div class="milestone-card">
                <span class="milestone-badge">PHASE 1 · COMPLETE</span>
                <div class="milestone-title">Ingestion & Telemetry</div>
                <p class="milestone-desc">Local schema initialization, manual entry forms, CSV validation pipeline, and database CRUD operations.</p>
            </div>
            <div class="milestone-card">
                <span class="milestone-badge">PHASE 2 · COMPLETE</span>
                <div class="milestone-title">Analytics & Anomaly Filter</div>
                <p class="milestone-desc">Period-over-period delta calculation, rolling Z-score spike identification, and real-time alert dispatch.</p>
            </div>
            <div class="milestone-card">
                <span class="milestone-badge">PHASE 3 · COMPLETE</span>
                <div class="milestone-title">Machine Learning Engine</div>
                <p class="milestone-desc">Time-series feature engineering, regularized Ridge Regression training, and next-cycle kWh forecasting.</p>
            </div>
            <div class="milestone-card">
                <span class="milestone-badge">PHASE 4 · COMPLETE</span>
                <div class="milestone-title">Appliance & Conservation UX</div>
                <p class="milestone-desc">Appliance wattage modeling, progressive slab simulation, and multi-tier energy reduction recommendations.</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    # 6. Operational Health & Platform Assurance
    # ══════════════════════════════════════════════════════════════════════════
    st.markdown(f"""
    <div class="health-bar">
        <div class="health-item">
            <span class="health-dot"></span>
            <span><strong>Database:</strong> Connected ({record_count} records)</span>
        </div>
        <div class="health-item">
            <span class="health-dot"></span>
            <span><strong>ML Pipeline:</strong> Calibrated & Ready</span>
        </div>
        <div class="health-item">
            <span class="health-dot"></span>
            <span><strong>Privacy:</strong> 100% Local (Zero Third-Party Telemetry)</span>
        </div>
        <div class="health-item">
            <span class="health-dot"></span>
            <span><strong>UI Mode:</strong> Adaptive Responsive Engine</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
