"""
app.py — WattWise Main Application Entry Point
Configures Streamlit page settings, sidebar navigation, and routes pages.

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

# ── Global CSS Styling ─────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* ══════════════════════════════════════════════════════════════════════════
       CSS Custom Properties: Light, Dark, and System Mode Support
       ══════════════════════════════════════════════════════════════════════════ */
    :root {
        --bg-app: #0e1117;
        --bg-surface: #151922;
        --bg-surface-elevated: #1e2433;
        --bg-surface-hover: #262e40;
        --border-subtle: rgba(255, 255, 255, 0.08);
        --border-medium: rgba(255, 255, 255, 0.16);
        --border-strong: rgba(255, 255, 255, 0.28);
        --text-primary: #f8fafc;
        --text-secondary: #94a3b8;
        --text-muted: #64748b;
        --accent-green: #2e8b57;
        --accent-green-light: #4ade80;
        --accent-green-glow: rgba(74, 222, 128, 0.15);
        --grid-line-color: rgba(255, 255, 255, 0.12);
        --card-radius: 12px;
        --card-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
    }

    /* System Light Preference */
    @media (prefers-color-scheme: light) {
        :root {
            --bg-app: #f8fafc;
            --bg-surface: #ffffff;
            --bg-surface-elevated: #f1f5f9;
            --bg-surface-hover: #e2e8f0;
            --border-subtle: rgba(0, 0, 0, 0.08);
            --border-medium: rgba(0, 0, 0, 0.16);
            --border-strong: rgba(0, 0, 0, 0.25);
            --text-primary: #0f172a;
            --text-secondary: #475569;
            --text-muted: #64748b;
            --accent-green: #1a6b3c;
            --accent-green-light: #16a34a;
            --accent-green-glow: rgba(22, 163, 74, 0.12);
            --grid-line-color: rgba(0, 0, 0, 0.08);
            --card-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
        }
    }

    /* Streamlit Explicit Theme overrides */
    [data-theme="light"], .stApp[data-test-theme="light"] {
        --bg-app: #f8fafc;
        --bg-surface: #ffffff;
        --bg-surface-elevated: #f1f5f9;
        --bg-surface-hover: #e2e8f0;
        --border-subtle: rgba(0, 0, 0, 0.08);
        --border-medium: rgba(0, 0, 0, 0.16);
        --border-strong: rgba(0, 0, 0, 0.25);
        --text-primary: #0f172a;
        --text-secondary: #475569;
        --text-muted: #64748b;
        --accent-green: #1a6b3c;
        --accent-green-light: #16a34a;
        --accent-green-glow: rgba(22, 163, 74, 0.12);
        --grid-line-color: rgba(0, 0, 0, 0.08);
        --card-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
    }

    [data-theme="dark"], .stApp[data-test-theme="dark"] {
        --bg-app: #0e1117;
        --bg-surface: #151922;
        --bg-surface-elevated: #1e2433;
        --bg-surface-hover: #262e40;
        --border-subtle: rgba(255, 255, 255, 0.08);
        --border-medium: rgba(255, 255, 255, 0.16);
        --border-strong: rgba(255, 255, 255, 0.28);
        --text-primary: #f8fafc;
        --text-secondary: #94a3b8;
        --text-muted: #64748b;
        --accent-green: #2e8b57;
        --accent-green-light: #4ade80;
        --accent-green-glow: rgba(74, 222, 128, 0.15);
        --grid-line-color: rgba(255, 255, 255, 0.12);
        --card-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
    }

    /* ══════════════════════════════════════════════════════════════════════════
       Responsive Fluid Container & Layout Scaling
       ══════════════════════════════════════════════════════════════════════════ */
    .main .block-container, div[data-testid="stMainBlockContainer"] {
        padding-top: 1.5rem !important;
        padding-bottom: 2.5rem !important;
        padding-left: clamp(1rem, 2.5vw, 2.5rem) !important;
        padding-right: clamp(1rem, 2.5vw, 2.5rem) !important;
        max-width: 1440px !important;
        margin: 0 auto !important;
    }

    /* ══════════════════════════════════════════════════════════════════════════
       Sidebar Styling
       ══════════════════════════════════════════════════════════════════════════ */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d381e 0%, #134e2c 40%, #1c6b3d 100%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }
    [data-testid="stSidebar"] * {
        color: #e8f5e9 !important;
    }
    
    [data-testid="stSidebar"] div[role="radiogroup"] {
        gap: 6px;
        display: flex;
        flex-direction: column;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label {
        background: rgba(255, 255, 255, 0.05);
        padding: 10px 14px;
        border-radius: 10px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        cursor: pointer;
        transition: all 0.25s ease-in-out;
        margin-bottom: 2px;
        display: flex;
        align-items: center;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
        background: rgba(255, 255, 255, 0.15) !important;
        border-color: rgba(74, 222, 128, 0.4);
        transform: translateX(4px);
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
        display: none !important;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label div[data-testid="stMarkdownContainer"] p {
        color: #e2f1e7 !important;
        font-weight: 500 !important;
        font-size: 0.93rem !important;
        letter-spacing: 0.2px;
        margin: 0 !important;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
        background: linear-gradient(90deg, rgba(46, 139, 87, 0.85) 0%, rgba(30, 110, 65, 0.95) 100%) !important;
        border: 1px solid #4ade80 !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2), inset 0 0 8px rgba(74, 222, 128, 0.25);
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

    header[data-testid="stHeader"] {
        background: rgba(0,0,0,0);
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

# ── Sidebar Navigation ─────────────────────────────────────────────────────────
with st.sidebar:
    # Brand mark
    st.markdown("""
    <div style='text-align:center; padding:1rem 0 0.5rem;'>
        <div style='font-size:2.5rem;'>⚡</div>
        <div style='font-size:1.4rem; font-weight:700; color:white; letter-spacing:1px;'>
            WattWise
        </div>
        <div style='font-size:0.75rem; color:#a8ddb5; margin-top:0.2rem;'>
            AI Electricity Analyzer
        </div>
    </div>
    <hr style='border-color:#ffffff33; margin:0.8rem 0;'/>
    """, unsafe_allow_html=True)

    # Navigation menu
    PAGES = {
        "🏠 Dashboard": "Dashboard",
        "➕ Add Consumption Data": "Add Consumption Data",
        "🧾 Bill Estimator": "Bill Estimator",
        "🔌 Appliance Analyzer": "Appliance Analyzer",
        "🔮 ML Prediction": "ML Prediction",
        "🚨 Anomaly Detection": "Anomaly Detection",
        "💡 Energy Recommendations": "Energy Recommendations",
        "📁 Reports & Data": "Reports & Data",
        "ℹ️ About the Project": "About",
    }

    selected = st.radio(
        "Navigation",
        list(PAGES.keys()),
        label_visibility="collapsed",
    )

    # ── Sidebar Project Insights Card ──────────────────────────────────────────
    st.markdown("<hr style='border-color: rgba(255, 255, 255, 0.12); margin: 0.8rem 0 0.6rem;'/>", unsafe_allow_html=True)
    df_quick = db.get_all_consumption()
    if not df_quick.empty:
        total_kwh = df_quick["kwh"].sum()
        total_bill = (df_quick["kwh"] * df_quick["tariff"]).sum()
        log_count = len(df_quick)
    else:
        total_kwh = 0.0
        total_bill = 0.0
        log_count = 0

    st.markdown(f"""
    <div style='background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 10px; padding: 0.75rem 0.85rem; margin-top: 0.3rem;'>
        <div style='display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.5rem;'>
            <div style='display: flex; align-items: center; gap: 0.35rem;'>
                <span style='width: 7px; height: 7px; background-color: #4ade80; border-radius: 50%;
                             display: inline-block; box-shadow: 0 0 6px #4ade80;'></span>
                <span style='color: #ffffff; font-weight: 700; font-size: 0.78rem; letter-spacing: 0.2px;'>
                    Project Insights
                </span>
            </div>
            <span style='background: rgba(74, 222, 128, 0.2); color: #4ade80; font-size: 0.68rem;
                         font-weight: 600; padding: 0.12rem 0.45rem; border-radius: 10px;
                         border: 1px solid rgba(74, 222, 128, 0.35);'>
                v1.0 Live
            </span>
        </div>
        <div style='display: flex; justify-content: space-between; font-size: 0.75rem; margin-bottom: 0.25rem;'>
            <span style='color: #a8ddb5;'>Project Owner</span>
            <span style='color: #ffffff; font-weight: 600;'>Manik Sharma</span>
        </div>
        <div style='display: flex; justify-content: space-between; font-size: 0.75rem; margin-bottom: 0.25rem;'>
            <span style='color: #a8ddb5;'>Milestone</span>
            <span style='color: #4ade80; font-weight: 600;'>100% Delivered</span>
        </div>
        <div style='height: 4px; background: rgba(255, 255, 255, 0.12); border-radius: 3px;
                    overflow: hidden; margin: 0.35rem 0 0.45rem;'>
            <div style='height: 100%; width: 100%; background: linear-gradient(90deg, #2e8b57, #4ade80);'></div>
        </div>
        <div style='display: flex; justify-content: space-between; font-size: 0.72rem; color: #d1fae5;
                    border-top: 1px solid rgba(255, 255, 255, 0.08); padding-top: 0.35rem;'>
            <span>📊 {log_count} reading(s)</span>
            <span>⚡ {total_kwh:,.0f} kWh</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style='font-size: 0.7rem; color: #88bb99; text-align: center; padding: 0.5rem 0 0.2rem;'>
        MDC Capstone · Autonomous Energy Intelligence
    </div>
    """, unsafe_allow_html=True)

# ── Page Router ────────────────────────────────────────────────────────────────
page_name = PAGES[selected]

if page_name == "Dashboard":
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
elif page_name == "About":
    render_about()
