"""
Reusable Streamlit UI components for WattWise.
"""

from __future__ import annotations

import streamlit as st

from ui.theme import VALID_THEME_PREFS, get_theme_pref, set_theme_pref

THEME_LABELS = ["Light", "Dark", "System"]
THEME_VALUES = ["light", "dark", "system"]


def render_theme_selector() -> None:
    """Horizontal theme control; updates session state and query params."""
    current = get_theme_pref()
    try:
        index = THEME_VALUES.index(current)
    except ValueError:
        index = 2

    choice = st.radio(
        "Theme",
        THEME_LABELS,
        index=index,
        horizontal=True,
        label_visibility="collapsed",
        key="ww_theme_selector",
        help="Light, Dark, or match your system appearance (System).",
    )
    new_pref = THEME_VALUES[THEME_LABELS.index(choice)]
    if new_pref != current and new_pref in VALID_THEME_PREFS:
        set_theme_pref(new_pref)
        st.rerun()


def render_main_topbar(page_title: str) -> None:
    """Application top bar with page context and theme selector."""
    col_brand, col_theme = st.columns([5, 3])
    with col_brand:
        st.markdown(
            f"""
<div class="ww-topbar">
  <div class="ww-topbar-brand">
    <span class="ww-topbar-logo">⚡</span>
    <div>
      <p class="ww-topbar-app">WattWise</p>
      <p class="ww-topbar-page">{page_title}</p>
    </div>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )
    with col_theme:
        render_theme_selector()
    st.markdown("<div class='ww-topbar-divider'></div>", unsafe_allow_html=True)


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
        f"""
<div class="ww-page-header">
  <div class="ww-page-header-main">
    {icon_html}
    <div class="ww-page-header-titles">
      <h1>{title}</h1>
      <p>{subtitle}</p>
    </div>
  </div>
  {badge_html}
</div>
""",
        unsafe_allow_html=True,
    )


def empty_state(message: str, icon: str = "") -> None:
    icon_html = f'<div class="ww-empty-icon">{icon}</div>' if icon else ""
    st.markdown(
        f"""
<div class="ww-empty-state">
  {icon_html}
  <p>{message}</p>
</div>
""",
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
        f"""
<div class="ww-rec-card" style="border-left-color: {priority_color};">
  <div class="ww-rec-card-head">
    <h4>{title}</h4>
    <span class="ww-rec-pill" style="background:{priority_color};">{pill_content}</span>
  </div>
  <p class="ww-rec-desc">{description}</p>
  <p class="ww-rec-saving"><strong>Potential saving:</strong> {saving}</p>
  <p class="ww-rec-basis"><em>Based on: {basis}</em></p>
</div>
""",
        unsafe_allow_html=True,
    )
