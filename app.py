"""
app.py — WattWise Main Application Entry Point
Configures Streamlit, themes (Light / Dark / System), navigation, and page routing.

Run with:  streamlit run app.py
"""

import os
import sys

import streamlit as st

sys.path.insert(0, os.path.dirname(__file__))

st.set_page_config(
    page_title="WattWise — Electricity Analyzer",
    page_icon=":material/bolt:",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": "**WattWise** — AI-Based Electricity Consumption Analyzer\n\nMDC College Project",
    },
)

import database as db
from ui.components import render_main_topbar, render_theme_selector
from ui.icons import lucide_svg
from ui.theme import init_theme, inject_global_styles, inject_theme_bridge

db.initialize_database()

from views.about import render_about
from views.add_consumption import render_add_consumption
from views.analytics_page import render_analytics
from views.anomaly_detection import render_anomaly_detection
from views.appliance_analyzer import render_appliance_analyzer
from views.bill_estimator import render_bill_estimator
from views.dashboard import render_dashboard
from views.landing_page import render_landing_page
from views.prediction import render_prediction
from views.recommendations_page import render_recommendations
from views.reports import render_reports

if "active_view" not in st.session_state:
    view_param = str(st.query_params.get("view", "")).strip().lower()
    if view_param == "dashboard":
        st.session_state["active_view"] = "app"
        st.session_state["nav_selection"] = "Dashboard"
    else:
        st.session_state["active_view"] = "landing"

if st.session_state["active_view"] == "landing":
    render_landing_page()
else:
    init_theme()
    inject_theme_bridge()
    inject_global_styles()

    PAGES = {
        "About": "About",
        "Dashboard": "Dashboard",
        "Consumption Analytics": "Consumption Analytics",
        "ML Forecasting": "ML Forecasting",
        "Anomaly Detection": "Anomaly Detection",
        "Appliance Intelligence": "Appliance Intelligence",
        "Energy Optimization": "Energy Optimization",
        "Bill Estimator": "Bill Estimator",
        "Add Consumption Data": "Add Consumption Data",
        "Reports & Data": "Reports & Data",
    }
    NAV_BUTTON_SLUGS = {
        "About": "about",
        "Dashboard": "dashboard",
        "Consumption Analytics": "analytics",
        "ML Forecasting": "forecasting",
        "Anomaly Detection": "anomaly",
        "Appliance Intelligence": "appliance",
        "Energy Optimization": "optimization",
        "Bill Estimator": "bill",
        "Add Consumption Data": "add",
        "Reports & Data": "reports",
    }

    if "nav_selection" not in st.session_state or st.session_state["nav_selection"] not in PAGES:
        st.session_state["nav_selection"] = "About"

    def _select_nav(target_page: str) -> None:
        st.session_state["nav_selection"] = target_page

    with st.sidebar:
        st.markdown(
            '<div class="sidebar-brand-container">'
            f'<div class="sidebar-brand-icon">{lucide_svg("zap", size=19, stroke_width=2.1)}</div>'
            '<div class="sidebar-brand-text">'
            '<span class="brand-title">WattWise</span>'
            '<span class="brand-subtitle">Energy Intelligence</span>'
            '</div>'
            '</div>'
            '<div class="sidebar-nav-heading">Navigation</div>',
            unsafe_allow_html=True,
        )

        with st.container(key="ww_sidebar_nav"):
            for label in PAGES:
                is_active = st.session_state["nav_selection"] == label
                st.button(
                    label,
                    key=f"nav_btn_{NAV_BUTTON_SLUGS[label]}",
                    width="stretch",
                    type="primary" if is_active else "secondary",
                    on_click=_select_nav,
                    args=(label,),
                )

        st.markdown(
            '<div class="sidebar-theme-wrapper">'
            '<div class="sidebar-theme-label">Theme</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        render_theme_selector()

    page_name = PAGES[st.session_state["nav_selection"]]

    render_main_topbar(page_name)

    if page_name == "About":
        render_about()
    elif page_name == "Dashboard":
        render_dashboard()
    elif page_name == "Consumption Analytics":
        render_analytics()
    elif page_name == "ML Forecasting":
        render_prediction()
    elif page_name == "Anomaly Detection":
        render_anomaly_detection()
    elif page_name == "Appliance Intelligence":
        render_appliance_analyzer()
    elif page_name == "Energy Optimization":
        render_recommendations()
    elif page_name == "Bill Estimator":
        render_bill_estimator()
    elif page_name == "Add Consumption Data":
        render_add_consumption()
    elif page_name == "Reports & Data":
        render_reports()
