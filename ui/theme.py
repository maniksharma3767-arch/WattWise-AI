"""
Theme preferences, design tokens, Plotly theming, and runtime bridge for WattWise.
"""

from __future__ import annotations

import json
import os
from typing import Any

import streamlit as st
import streamlit.components.v1 as components

THEME_PREF_KEY = "ww_theme_pref"
VALID_THEME_PREFS = ("light", "dark", "system")
LOCAL_STORAGE_KEY = "wattwise-theme-pref"

PLOTLY_PALETTE = {
    "light": {
        "text": "#17203A",
        "text_secondary": "#64708B",
        "grid": "rgba(100, 112, 139, 0.18)",
        "primary": "#4F46E5",
        "secondary": "#0F9E9A",
        "accent": "#B66A0A",
        "danger": "#C53955",
        "info": "#3B82F6",
    },
    "dark": {
        "text": "#F3F5FF",
        "text_secondary": "#AEB8D2",
        "grid": "rgba(174, 184, 210, 0.14)",
        "primary": "#918CFF",
        "secondary": "#48D6CF",
        "accent": "#F7B955",
        "danger": "#FB8DA0",
        "info": "#74B5FF",
    },
    "neutral": {
        "text": "#28314A",
        "text_secondary": "#71809B",
        "grid": "rgba(113, 128, 155, 0.2)",
        "primary": "#635BFF",
        "secondary": "#159F9B",
        "accent": "#C47810",
        "danger": "#D0526C",
        "info": "#4A90E2",
    },
}


def init_theme() -> None:
    """Load theme preference from query params or default to system."""
    if THEME_PREF_KEY in st.session_state:
        return
    qp = st.query_params.get("theme")
    if qp in VALID_THEME_PREFS:
        st.session_state[THEME_PREF_KEY] = qp
    else:
        st.session_state[THEME_PREF_KEY] = "system"


def get_theme_pref() -> str:
    init_theme()
    return st.session_state[THEME_PREF_KEY]


def set_theme_pref(pref: str) -> None:
    if pref not in VALID_THEME_PREFS:
        return
    st.session_state[THEME_PREF_KEY] = pref
    st.query_params["theme"] = pref


def chart_palette() -> dict[str, str]:
    pref = get_theme_pref()
    if pref == "light":
        return PLOTLY_PALETTE["light"]
    if pref == "dark":
        return PLOTLY_PALETTE["dark"]
    return PLOTLY_PALETTE["neutral"]


def apply_plotly_layout(fig, height: int = 360, **extra: Any):
    """Apply theme-aware transparent layout; CSS handles SVG text in system mode."""
    colors = chart_palette()
    base = dict(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=12, r=16, t=28, b=44),
        font=dict(family="Inter, sans-serif", color=colors["text"], size=12),
        legend=dict(
            font=dict(color=colors["text"], size=11),
            bgcolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor=colors["text"],
            font_color="#FFFFFF" if get_theme_pref() != "light" else "#F8FAFC",
            font_size=12,
            font_family="Inter, sans-serif",
        ),
    )
    base.update(extra)
    fig.update_layout(**base)   

    
    fig.update_xaxes(
        gridcolor=colors["grid"],
        linecolor=colors["grid"],
        tickfont=dict(color=colors["text_secondary"]),
        title_font=dict(color=colors["text"]),
    )
    fig.update_yaxes(
        gridcolor=colors["grid"],
        linecolor=colors["grid"],
        tickfont=dict(color=colors["text_secondary"]),
        title_font=dict(color=colors["text"]),
    )
    return fig


def inject_global_styles() -> None:
    css_path = os.path.join(os.path.dirname(__file__), "styles.css")
    with open(css_path, encoding="utf-8") as fh:
        css = fh.read()
    st.markdown(
        """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
"""
        + css
        + """
</style>
""",
        unsafe_allow_html=True,
    )


def inject_theme_bridge() -> None:
    """Apply data-theme attributes, persist preference, sync localStorage, listen for OS changes."""
    pref = get_theme_pref()
    pref_json = json.dumps(pref)
    components.html(
        f"""
<script>
(function () {{
  const pref = {pref_json};
  const root = window.parent.document.documentElement;
  const app = window.parent.document.querySelector(".stApp");

  function resolved() {{
    if (pref === "system") {{
      return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
    }}
    return pref;
  }}

  function validPref(v) {{
    return v === "light" || v === "dark" || v === "system";
  }}

  function applyTheme() {{
    const r = resolved();
    root.setAttribute("data-theme-pref", pref);
    root.setAttribute("data-theme", r);
    if (app) {{
      app.setAttribute("data-theme-pref", pref);
      app.setAttribute("data-theme", r);
    }}
    try {{
      window.parent.localStorage.setItem("{LOCAL_STORAGE_KEY}", pref);
    }} catch (e) {{}}
  }}

  try {{
    const stored = window.parent.localStorage.getItem("{LOCAL_STORAGE_KEY}");
    const hasQuery = window.parent.location.search.indexOf("theme=") >= 0;
    if (stored && validPref(stored) && !hasQuery && stored !== pref) {{
      const url = new URL(window.parent.location.href);
      url.searchParams.set("theme", stored);
      window.parent.location.replace(url.toString());
      return;
    }}
  }} catch (e) {{}}

  applyTheme();

  if (pref === "system") {{
    window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", applyTheme);
  }}
}})();
</script>
""",
        height=0,
        width=0,
    )
