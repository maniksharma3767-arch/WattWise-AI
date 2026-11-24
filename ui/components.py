"""
Reusable Streamlit UI components for WattWise.
"""

from __future__ import annotations

import streamlit as st

from ui.theme import VALID_THEME_PREFS, get_theme_pref, set_theme_pref

THEME_OPTIONS = ["system", "light", "dark"]
THEME_LABELS = {
    "system": "💻 System",
    "light": "☀️ Light",
    "dark": "🌙 Dark",
}


def on_theme_change() -> None:
    """Callback when theme selectbox changes."""
    selected_val = st.session_state.get("ww_theme_selector")
    if selected_val in VALID_THEME_PREFS:
        set_theme_pref(selected_val)


def render_theme_selector() -> None:
    """Selection form for theme control; updates session state and query params."""
    current = get_theme_pref()
    if current not in THEME_OPTIONS:
        current = "system"

    if "ww_theme_selector" not in st.session_state or st.session_state["ww_theme_selector"] != current:
        st.session_state["ww_theme_selector"] = current

    st.selectbox(
        "Theme",
        options=THEME_OPTIONS,
        format_func=lambda x: THEME_LABELS.get(x, x.title()),
        key="ww_theme_selector",
        on_change=on_theme_change,
        label_visibility="collapsed",
        help="Select Light, Dark, or System mode",
    )


def render_main_topbar(page_title: str) -> None:
    """Application top bar with page context."""
    st.markdown(
        f'<div class="ww-topbar">'
        f'<div class="ww-topbar-brand">'
        f'<span class="ww-topbar-logo">⚡</span>'
        f'<div>'
        f'<p class="ww-topbar-app">WattWise</p>'
        f'<p class="ww-topbar-page">{page_title}</p>'
        f'</div>'
        f'</div>'
        f'</div>'
        f'<div class="ww-topbar-divider"></div>',
        unsafe_allow_html=True,
    )


def page_header(
    icon: str = "",
    title: str = "",
    subtitle: str = "",
    badge: str | None = None,
    badge_live: bool = False,
) -> None:
    """Consistent page hero banner."""
    badge_html = ""
    if badge:
        live = '<span class="ww-live-dot"></span>' if badge_live else ""
        badge_html = f'<div class="ww-page-header-badge">{live}{badge}</div>'
    icon_html = f'<div class="ww-page-header-icon">{icon}</div>' if icon else ""
    st.markdown(
        f'<div class="ww-page-header">'
        f'<div class="ww-page-header-main">'
        f'{icon_html}'
        f'<div class="ww-page-header-titles">'
        f'<h1>{title}</h1>'
        f'<p>{subtitle}</p>'
        f'</div>'
        f'</div>'
        f'{badge_html}'
        f'</div>',
        unsafe_allow_html=True,
    )


def empty_state(message: str, icon: str = "") -> None:
    icon_html = f'<div class="ww-empty-icon">{icon}</div>' if icon else ""
    st.markdown(
        f'<div class="ww-empty-state">{icon_html}<p>{message}</p></div>',
        unsafe_allow_html=True,
    )


def recommendation_card(
    title: str,
    description: str,
    saving: str,
    basis: str,
    priority: str,
    priority_color: str,
    priority_icon: str = "",
) -> None:
    pill_content = f"{priority_icon} {priority}".strip() if priority_icon else priority
    st.markdown(
        f'<div class="ww-rec-card" style="border-left-color: {priority_color};">'
        f'<div class="ww-rec-card-head">'
        f'<h4>{title}</h4>'
        f'<span class="ww-rec-pill" style="background:{priority_color};">{pill_content}</span>'
        f'</div>'
        f'<p class="ww-rec-desc">{description}</p>'
        f'<p class="ww-rec-saving"><strong>Potential saving:</strong> {saving}</p>'
        f'<p class="ww-rec-basis"><em>Based on: {basis}</em></p>'
        f'</div>',
        unsafe_allow_html=True,
    )
