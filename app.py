"""
app.py — WattWise Main Application Entry Point
Configures Streamlit page settings, responsive multi-mode theme styles,
streamlined sidebar navigation, and page routing.

Run with:  streamlit run app.py
"""

import streamlit as st
import sys
import os

# Make sure sibling modules (database.py, etc.) are importable
sys.path.insert(0, os.path.dirname(__file__))

# ── Page Config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="WattWise — Electricity Analyzer",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": "**WattWise** — AI-Based Electricity Consumption Analyzer\n\nMDC College Project",
    },
)

# ── Initialize Database ────────────────────────────────────────────────────────
import database as db
db.initialize_database()

# ── Global CSS Styling: Multi-Mode Contrast, Fluid Scaling, & Navigation ───────
st.markdown("""
<style>
    /* ══════════════════════════════════════════════════════════════════════════
       Global Theme Variables (Dark default, System & Explicit Light overrides)
       ══════════════════════════════════════════════════════════════════════════ */
    :root {
        --bg-app: #0b0f14;
        --bg-surface: #141a23;
        --bg-surface-elevated: #1d2533;
        --bg-surface-hover: #252f40;
        --border-subtle: rgba(255, 255, 255, 0.08);
        --border-medium: rgba(255, 255, 255, 0.16);
        --border-strong: rgba(255, 255, 255, 0.28);
        --text-primary: #f8fafc;
        --text-secondary: #94a3b8;
        --text-muted: #64748b;
        --accent-green: #2e8b57;
        --accent-green-light: #4ade80;
        --accent-green-glow: rgba(74, 222, 128, 0.15);
        --grid-line-color: rgba(255, 255, 255, 0.09);
        --card-radius: 12px;
        --card-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
    }

    /* System Light Preference */
    @media (prefers-color-scheme: light) {
        :root {
            --bg-app: #f4f6f9;
            --bg-surface: #ffffff;
            --bg-surface-elevated: #edf2f7;
            --bg-surface-hover: #e2e8f0;
            --border-subtle: rgba(0, 0, 0, 0.08);
            --border-medium: rgba(0, 0, 0, 0.16);
            --border-strong: rgba(0, 0, 0, 0.25);
            --text-primary: #0f172a;
            --text-secondary: #475569;
            --text-muted: #64748b;
            --accent-green: #15803d;
            --accent-green-light: #16a34a;
            --accent-green-glow: rgba(22, 163, 74, 0.12);
            --grid-line-color: rgba(0, 0, 0, 0.08);
            --card-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
        }
    }

    /* Streamlit Explicit Theme overrides */
    [data-theme="light"], .stApp[data-test-theme="light"] {
        --bg-app: #f4f6f9;
        --bg-surface: #ffffff;
        --bg-surface-elevated: #edf2f7;
        --bg-surface-hover: #e2e8f0;
        --border-subtle: rgba(0, 0, 0, 0.08);
        --border-medium: rgba(0, 0, 0, 0.16);
        --border-strong: rgba(0, 0, 0, 0.25);
        --text-primary: #0f172a;
        --text-secondary: #475569;
        --text-muted: #64748b;
        --accent-green: #15803d;
        --accent-green-light: #16a34a;
        --accent-green-glow: rgba(22, 163, 74, 0.12);
        --grid-line-color: rgba(0, 0, 0, 0.08);
        --card-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
    }

    [data-theme="dark"], .stApp[data-test-theme="dark"] {
        --bg-app: #0b0f14;
        --bg-surface: #141a23;
        --bg-surface-elevated: #1d2533;
        --bg-surface-hover: #252f40;
        --border-subtle: rgba(255, 255, 255, 0.08);
        --border-medium: rgba(255, 255, 255, 0.16);
        --border-strong: rgba(255, 255, 255, 0.28);
        --text-primary: #f8fafc;
        --text-secondary: #94a3b8;
        --text-muted: #64748b;
        --accent-green: #2e8b57;
        --accent-green-light: #4ade80;
        --accent-green-glow: rgba(74, 222, 128, 0.15);
        --grid-line-color: rgba(255, 255, 255, 0.09);
        --card-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
    }

    /* Base Body and App Background Application */
    html, body, .stApp, [data-testid="stAppViewContainer"], section[data-testid="stMain"], .main {
        background-color: var(--bg-app) !important;
        color: var(--text-primary) !important;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* ══════════════════════════════════════════════════════════════════════════
       Fluid Layout Scaling: Fill available width cleanly without lopsided margins
       ══════════════════════════════════════════════════════════════════════════ */
    .main .block-container, div[data-testid="stMainBlockContainer"] {
        max-width: 100% !important;
        width: 100% !important;
        margin: 0 !important;
        padding-top: 1.25rem !important;
        padding-bottom: 2.5rem !important;
        padding-left: clamp(1rem, 2.5vw, 2.5rem) !important;
        padding-right: clamp(1rem, 2.5vw, 2.5rem) !important;
    }

    /* ══════════════════════════════════════════════════════════════════════════
       Sidebar UI: Clean, Sleek, Professional Navigation (Strictly Navigation)
       ══════════════════════════════════════════════════════════════════════════ */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #092614 0%, #0d381e 50%, #134e2b 100%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08);
        padding: 0.5rem 0.25rem;
    }

    .sidebar-brand-container {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 0.75rem 0.6rem 1rem;
        margin-bottom: 0.5rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.12);
    }

    .sidebar-brand-icon {
        font-size: 1.8rem;
        line-height: 1;
        background: rgba(255, 255, 255, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 10px;
        padding: 0.35rem 0.45rem;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
    }

    .sidebar-brand-text {
        display: flex;
        flex-direction: column;
    }

    .brand-title {
        font-size: 1.3rem;
        font-weight: 800;
        color: #ffffff !important;
        letter-spacing: 0.5px;
        line-height: 1.1;
    }

    .brand-subtitle {
        font-size: 0.72rem;
        font-weight: 500;
        color: #a8ddb5 !important;
        letter-spacing: 0.3px;
        margin-top: 2px;
    }

    /* Clean Sidebar Radio Navigation */
    [data-testid="stSidebar"] div[role="radiogroup"] {
        gap: 6px;
        display: flex;
        flex-direction: column;
    }

    [data-testid="stSidebar"] div[role="radiogroup"] > label {
        background: rgba(255, 255, 255, 0.04);
        padding: 10px 14px;
        border-radius: 10px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        cursor: pointer;
        transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
        margin-bottom: 2px;
        display: flex;
        align-items: center;
    }

    [data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
        background: rgba(255, 255, 255, 0.14) !important;
        border-color: rgba(74, 222, 128, 0.4);
        transform: translateX(4px);
    }

    [data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
        display: none !important;
    }

    [data-testid="stSidebar"] div[role="radiogroup"] > label div[data-testid="stMarkdownContainer"] p {
        color: #e2f1e7 !important;
        font-weight: 500 !important;
        font-size: 0.92rem !important;
        letter-spacing: 0.2px;
        margin: 0 !important;
    }

    /* Active Selected Item */
    [data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
        background: linear-gradient(90deg, rgba(34, 120, 68, 0.9) 0%, rgba(20, 90, 50, 0.95) 100%) !important;
        border: 1px solid #4ade80 !important;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25), inset 0 0 10px rgba(74, 222, 128, 0.25);
    }

    [data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) div[data-testid="stMarkdownContainer"] p {
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* ══════════════════════════════════════════════════════════════════════════
       Metric Cards: Responsive Grid & High-Contrast Typography
       ══════════════════════════════════════════════════════════════════════════ */
    [data-testid="stMetric"] {
        background: var(--bg-surface) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: var(--card-radius) !important;
        padding: 1.1rem 1.25rem !important;
        box-shadow: var(--card-shadow) !important;
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        border-color: var(--border-medium) !important;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25) !important;
    }
    [data-testid="stMetricLabel"] {
        color: var(--text-secondary) !important;
        font-size: 0.85rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.2px;
    }
    [data-testid="stMetricLabel"] * {
        color: var(--text-secondary) !important;
    }
    [data-testid="stMetricValue"] {
        font-size: clamp(1.4rem, 2vw, 1.85rem) !important;
        font-weight: 700 !important;
        color: var(--accent-green-light) !important;
        margin-top: 0.2rem;
    }
    [data-testid="stMetricValue"] * {
        color: var(--accent-green-light) !important;
    }
    [data-testid="stMetricDelta"] {
        font-weight: 600 !important;
    }

    /* Adaptive Grid wrapping for Metric row on smaller viewports */
    @media (max-width: 900px) {
        [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) {
            display: grid !important;
            grid-template-columns: repeat(2, 1fr) !important;
            gap: 0.85rem !important;
        }
        [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) > [data-testid="column"] {
            width: 100% !important;
        }
    }
    @media (max-width: 520px) {
        [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) {
            display: grid !important;
            grid-template-columns: 1fr !important;
            gap: 0.75rem !important;
        }
    }

    /* ══════════════════════════════════════════════════════════════════════════
       Plotly Chart SVG Elements Contrast & Readability
       ══════════════════════════════════════════════════════════════════════════ */
    .stPlotlyChart {
        background: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: var(--card-radius);
        padding: 0.6rem 0.6rem 0.2rem;
        box-shadow: var(--card-shadow);
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }
    .stPlotlyChart:hover {
        border-color: var(--border-medium);
    }
    .js-plotly-plot .plotly text {
        fill: var(--text-primary) !important;
    }
    .js-plotly-plot .plotly .xtick text,
    .js-plotly-plot .plotly .ytick text {
        fill: var(--text-secondary) !important;
    }
    .js-plotly-plot .plotly .gtitle,
    .js-plotly-plot .plotly .xtitle,
    .js-plotly-plot .plotly .ytitle {
        fill: var(--text-primary) !important;
        font-weight: 600 !important;
    }
    .js-plotly-plot .plotly .legendtext {
        fill: var(--text-primary) !important;
    }
    .js-plotly-plot .plotly .gridlayer path {
        stroke: var(--grid-line-color) !important;
    }
    .js-plotly-plot .plotly .zerolinelayer path {
        stroke: var(--border-medium) !important;
    }

    /* ══════════════════════════════════════════════════════════════════════════
       Tab, Button, & Form Styling
       ══════════════════════════════════════════════════════════════════════════ */
    .stTabs [data-baseweb="tab"] {
        font-weight: 500;
        color: var(--text-secondary);
    }
    .stTabs [aria-selected="true"] {
        color: var(--accent-green-light) !important;
        border-bottom-color: var(--accent-green-light) !important;
    }

    .stButton > button[kind="primary"] {
        background-color: var(--accent-green);
        border-color: var(--accent-green);
        color: white;
        font-weight: 600;
        border-radius: 8px;
        transition: all 0.2s ease;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #1a6b3c;
        border-color: #1a6b3c;
        transform: translateY(-1px);
    }

    .stDataFrame {
        border-radius: 8px;
        overflow: hidden;
        border: 1px solid var(--border-subtle);
    }

    .stSuccess, .stInfo, .stWarning, .stError {
        border-radius: 8px;
    }

    .stForm {
        border-radius: 12px;
        padding: 1rem;
        background: var(--bg-surface);
        border: 1px solid var(--border-subtle);
    }
</style>
""", unsafe_allow_html=True)

# ── Import Page Render Functions ───────────────────────────────────────────────
from views.dashboard import render_dashboard
from views.add_consumption import render_add_consumption
from views.bill_estimator import render_bill_estimator
from views.appliance_analyzer import render_appliance_analyzer
from views.prediction import render_prediction
from views.anomaly_detection import render_anomaly_detection
from views.recommendations_page import render_recommendations
from views.reports import render_reports
from views.about import render_about

# ── Sidebar Navigation (Strictly Navigation, Crisp & Minimal) ──────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand-container">
        <div class="sidebar-brand-icon">⚡</div>
        <div class="sidebar-brand-text">
            <span class="brand-title">WattWise</span>
            <span class="brand-subtitle">Energy Intelligence</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    PAGES = {
        "ℹ️ About the Project": "About",
        "🏠 Dashboard": "Dashboard",
        "➕ Add Consumption Data": "Add Consumption Data",
        "🧾 Bill Estimator": "Bill Estimator",
        "🔌 Appliance Analyzer": "Appliance Analyzer",
        "🔮 ML Prediction": "ML Prediction",
        "🚨 Anomaly Detection": "Anomaly Detection",
        "💡 Energy Recommendations": "Energy Recommendations",
        "📁 Reports & Data": "Reports & Data",
    }

    selected = st.radio(
        "Navigation",
        list(PAGES.keys()),
        label_visibility="collapsed",
    )

# ── Page Router ────────────────────────────────────────────────────────────────
page_name = PAGES[selected]

if page_name == "About":
    render_about()
elif page_name == "Dashboard":
    render_dashboard()
elif page_name == "Add Consumption Data":
    render_add_consumption()
elif page_name == "Bill Estimator":
    render_bill_estimator()
elif page_name == "Appliance Analyzer":
    render_appliance_analyzer()
elif page_name == "ML Prediction":
    render_prediction()
elif page_name == "Anomaly Detection":
    render_anomaly_detection()
elif page_name == "Energy Recommendations":
    render_recommendations()
elif page_name == "Reports & Data":
    render_reports()
