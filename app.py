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
    /* General page background */
    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d381e 0%, #134e2c 40%, #1c6b3d 100%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }
    [data-testid="stSidebar"] * {
        color: #e8f5e9 !important;
    }
    
    /* Modern Navigation Radio Buttons */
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
    /* Hide the radio circle icon for clean tab/button look */
    [data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
        display: none !important;
    }
    /* Label text styling */
    [data-testid="stSidebar"] div[role="radiogroup"] > label div[data-testid="stMarkdownContainer"] p {
        color: #e2f1e7 !important;
        font-weight: 500 !important;
        font-size: 0.93rem !important;
        letter-spacing: 0.2px;
        margin: 0 !important;
    }
    /* Selected navigation item active state */
    [data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
        background: linear-gradient(90deg, rgba(46, 139, 87, 0.85) 0%, rgba(30, 110, 65, 0.95) 100%) !important;
        border: 1px solid #4ade80 !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2), inset 0 0 8px rgba(74, 222, 128, 0.25);
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) div[data-testid="stMarkdownContainer"] p {
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* Metric cards */
    [data-testid="stMetricValue"] {
        font-size: 1.6rem !important;
        font-weight: 700 !important;
        color: #1a6b3c !important;
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.85rem !important;
        color: #555 !important;
    }

    /* Tab styling */
    .stTabs [data-baseweb="tab"] {
        font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        color: #2e8b57 !important;
        border-bottom-color: #2e8b57 !important;
    }

    /* Button styling */
    .stButton > button[kind="primary"] {
        background-color: #2e8b57;
        border-color: #2e8b57;
        color: white;
        font-weight: 600;
        border-radius: 8px;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #1a6b3c;
        border-color: #1a6b3c;
    }

    /* DataFrame styling */
    .stDataFrame {
        border-radius: 8px;
        overflow: hidden;
    }

    /* Alert/success box borders */
    .stSuccess, .stInfo, .stWarning, .stError {
        border-radius: 8px;
    }

    /* Form container */
    .stForm {
        border-radius: 12px;
        padding: 1rem;
    }

    /* Hide Streamlit default header */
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

    # Quick stats in sidebar
    st.markdown("<hr style='border-color:#ffffff33; margin:0.8rem 0;'/>", unsafe_allow_html=True)
    df_quick = db.get_all_consumption()
    if not df_quick.empty:
        import pandas as pd
        df_quick["date"] = pd.to_datetime(df_quick["date"])
        total_kwh = df_quick["kwh"].sum()
        total_bill = (df_quick["kwh"] * df_quick["tariff"]).sum()
        st.markdown(f"""
        <div style='font-size:0.8rem; color:#c8f0d8; padding:0.5rem;'>
            <div>📊 <b>{len(df_quick)}</b> records</div>
            <div>⚡ <b>{total_kwh:.0f}</b> kWh total</div>
            <div>💰 <b>₹{total_bill:,.0f}</b> est. total</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style='font-size:0.8rem; color:#a8ddb5; padding:0.5rem;'>
            📭 No data yet.<br/>
            Load sample data to explore!
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr style='border-color:#ffffff33; margin:0.8rem 0;'/>", unsafe_allow_html=True)
    st.markdown("""
    <div style='font-size:0.7rem; color:#88bb99; text-align:center; padding-bottom:0.5rem;'>
        MDC Project · Python + Streamlit<br/>
        Data stored locally in SQLite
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
