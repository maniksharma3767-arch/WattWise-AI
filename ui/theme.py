"""
Theme preferences, design tokens, Plotly theming, and runtime bridge for WattWise.
"""

from __future__ import annotations

import json
import os
import re
import zlib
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
        "warning": "#D97706",
        "success": "#16816F",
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
        "warning": "#F59E0B",
        "success": "#60D8BD",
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
        "warning": "#E69500",
        "success": "#16816F",
    },
}

APPLIANCE_COLORS: list[str] = [
    "#6366F1",
    "#A855F7",
    "#8B5CF6",
    "#06B6D4",
    "#14B8A6",
    "#F59E0B",
    "#EC4899",
    "#818CF8",
    "#10B981",
    "#D946EF",
]

APPLIANCE_CATEGORY_COLORS: dict[str, str] = {
    "cooling": "#6D28D9",
    "kitchen": "#8B5CF6",
    "laundry": "#06B6D4",
    "lighting": "#F59E0B",
    "entertainment": "#EC4899",
    "electronics": "#14B8A6",
    "water heating": "#D946EF",
    "general": "#818CF8",
}


def get_appliance_color(name: str = "", category: Any = None) -> str:
    """Return a consistent, high-contrast non-white color for an appliance bar or slice."""
    norm_name = str(name or "").strip().lower()
    if "refrigerator" in norm_name or "fridge" in norm_name:
        return "#6366F1"
    if re.search(r"\bfan\b", norm_name):
        return "#A5A0D0"
    if "air conditioner" in norm_name or re.search(r"\bac\b", norm_name):
        return "#6D28D9"

    norm_cat = str(category or "").strip().lower()
    if norm_cat in APPLIANCE_CATEGORY_COLORS:
        return APPLIANCE_CATEGORY_COLORS[norm_cat]

    key = norm_cat or norm_name or "appliance"
    idx = zlib.crc32(key.encode("utf-8")) % len(APPLIANCE_COLORS)
    return APPLIANCE_COLORS[idx]


def get_appliance_colors(df: Any) -> list[str]:
    """Build deterministic bar/slice colors matching each appliance row in a DataFrame."""
    if df is None or getattr(df, "empty", True):
        return []
    return [
        get_appliance_color(str(row.get("name", "")), row.get("category"))
        for _, row in df.iterrows()
    ]


def init_theme() -> None:
    """Load theme preference from query params or session state, defaulting to system."""
    qp = st.query_params.get("theme")
    if qp in VALID_THEME_PREFS:
        st.session_state[THEME_PREF_KEY] = qp
    elif THEME_PREF_KEY not in st.session_state:
        st.session_state[THEME_PREF_KEY] = "system"


def get_theme_pref() -> str:
    init_theme()
    return st.session_state[THEME_PREF_KEY]


def set_theme_pref(pref: str) -> None:
    if pref not in VALID_THEME_PREFS:
        return
    st.session_state[THEME_PREF_KEY] = pref
    st.query_params["theme"] = pref


THEME_CSS_VARS = {
    "light": """
:root, html, body, .stApp {
    --ww-page: #f7f8fc !important;
    --ww-surface: #ffffff !important;
    --ww-surface-muted: #f1f3f9 !important;
    --ww-surface-hover: #f7f6ff !important;
    --ww-text: #17203a !important;
    --ww-text-muted: #64708b !important;
    --ww-border: #e3e7f0 !important;
    --ww-border-strong: #cbd2e1 !important;
    --ww-primary: #4f46e5 !important;
    --ww-primary-strong: #4338ca !important;
    --ww-primary-soft: #eeedff !important;
    --ww-accent: #0f9e9a !important;
    --ww-accent-soft: #e3f8f6 !important;
    --ww-warning: #b66a0a !important;
    --ww-warning-soft: #fff4e5 !important;
    --ww-danger: #c53955 !important;
    --ww-danger-soft: #fff0f3 !important;
    --ww-success: #16816f !important;
    --ww-success-soft: #e7f7f3 !important;
    --ww-shadow: 0 1px 2px rgba(20, 27, 53, .03), 0 10px 28px rgba(20, 27, 53, .06) !important;
    --ww-shadow-hover: 0 14px 34px rgba(48, 42, 120, .12) !important;
    --ww-hero: linear-gradient(118deg, #171d42 0%, #30307a 58%, #5750c8 100%) !important;
}
""",
    "dark": """
:root, html, body, .stApp {
    --ww-page: #0d1124 !important;
    --ww-surface: #171d35 !important;
    --ww-surface-muted: #202842 !important;
    --ww-surface-hover: #20284c !important;
    --ww-text: #f3f5ff !important;
    --ww-text-muted: #aeb8d2 !important;
    --ww-border: #2b3454 !important;
    --ww-border-strong: #43507a !important;
    --ww-primary: #918cff !important;
    --ww-primary-strong: #aaa5ff !important;
    --ww-primary-soft: #29265d !important;
    --ww-accent: #48d6cf !important;
    --ww-accent-soft: #123d44 !important;
    --ww-warning: #f7b955 !important;
    --ww-warning-soft: #3c2d15 !important;
    --ww-danger: #fb8da0 !important;
    --ww-danger-soft: #442132 !important;
    --ww-success: #60d8bd !important;
    --ww-success-soft: #123c39 !important;
    --ww-shadow: 0 4px 20px rgba(0, 0, 0, .22) !important;
    --ww-shadow-hover: 0 16px 36px rgba(0, 0, 0, .32) !important;
    --ww-hero: linear-gradient(118deg, #171b3a 0%, #2c276a 58%, #5149c1 100%) !important;
}
""",
    "system": """
@media (prefers-color-scheme: dark) {
    :root, html, body, .stApp {
        --ww-page: #0d1124 !important;
        --ww-surface: #171d35 !important;
        --ww-surface-muted: #202842 !important;
        --ww-surface-hover: #20284c !important;
        --ww-text: #f3f5ff !important;
        --ww-text-muted: #aeb8d2 !important;
        --ww-border: #2b3454 !important;
        --ww-border-strong: #43507a !important;
        --ww-primary: #918cff !important;
        --ww-primary-strong: #aaa5ff !important;
        --ww-primary-soft: #29265d !important;
        --ww-accent: #48d6cf !important;
        --ww-accent-soft: #123d44 !important;
        --ww-warning: #f7b955 !important;
        --ww-warning-soft: #3c2d15 !important;
        --ww-danger: #fb8da0 !important;
        --ww-danger-soft: #442132 !important;
        --ww-success: #60d8bd !important;
        --ww-success-soft: #123c39 !important;
        --ww-shadow: 0 4px 20px rgba(0, 0, 0, .22) !important;
        --ww-shadow-hover: 0 16px 36px rgba(0, 0, 0, .32) !important;
        --ww-hero: linear-gradient(118deg, #171b3a 0%, #2c276a 58%, #5149c1 100%) !important;
    }
}
@media (prefers-color-scheme: light) {
    :root, html, body, .stApp {
        --ww-page: #f7f8fc !important;
        --ww-surface: #ffffff !important;
        --ww-surface-muted: #f1f3f9 !important;
        --ww-surface-hover: #f7f6ff !important;
        --ww-text: #17203a !important;
        --ww-text-muted: #64708b !important;
        --ww-border: #e3e7f0 !important;
        --ww-border-strong: #cbd2e1 !important;
        --ww-primary: #4f46e5 !important;
        --ww-primary-strong: #4338ca !important;
        --ww-primary-soft: #eeedff !important;
        --ww-accent: #0f9e9a !important;
        --ww-accent-soft: #e3f8f6 !important;
        --ww-warning: #b66a0a !important;
        --ww-warning-soft: #fff4e5 !important;
        --ww-danger: #c53955 !important;
        --ww-danger-soft: #fff0f3 !important;
        --ww-success: #16816f !important;
        --ww-success-soft: #e7f7f3 !important;
        --ww-shadow: 0 1px 2px rgba(20, 27, 53, .03), 0 10px 28px rgba(20, 27, 53, .06) !important;
        --ww-shadow-hover: 0 14px 34px rgba(48, 42, 120, .12) !important;
        --ww-hero: linear-gradient(118deg, #171d42 0%, #30307a 58%, #5750c8 100%) !important;
    }
}
"""
}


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
    pref = get_theme_pref()
    theme_css = THEME_CSS_VARS.get(pref, THEME_CSS_VARS["system"])
    full_css = css + "\n" + theme_css
    clean_css = " ".join(line.strip() for line in full_css.splitlines() if line.strip())
    st.markdown(
        f'<link rel="preconnect" href="https://fonts.googleapis.com">'
        f'<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        f'<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">'
        f"<style>{clean_css}</style>",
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
  try {{
    const pref = {pref_json};
    const parentWin = window.parent;
    if (!parentWin || !parentWin.document) return;
    const root = parentWin.document.documentElement;
    const app = parentWin.document.querySelector(".stApp");

    function resolved() {{
      if (pref === "system") {{
        return parentWin.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
      }}
      return pref;
    }}

    function applyTheme() {{
      const r = resolved();
      if (root) {{
        root.setAttribute("data-theme-pref", pref);
        root.setAttribute("data-theme", r);
      }}
      if (app) {{
        app.setAttribute("data-theme-pref", pref);
        app.setAttribute("data-theme", r);
      }}
      try {{
        parentWin.localStorage.setItem("{LOCAL_STORAGE_KEY}", pref);
      }} catch (e) {{}}
    }}

    applyTheme();

    if (pref === "system") {{
      parentWin.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", applyTheme);
    }}
  }} catch (e) {{}}
}})();
</script>
""",
        height=0,
        width=0,
    )
