"""
Global Economic Intelligence Dashboard
Real World Bank + Our World in Data · 217 countries · 2000-2024
Code is 100% in English. All user-facing text is bilingual (EN/FR).

Entry point: sidebar navigation (st.navigation), language + theme toggles,
country favorites menu and credits.
Each analytical view lives in views/*.py and shares context via views.common.
"""
import base64
import pathlib

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Global Economic Intelligence Dashboard",
    page_icon=":material/public:",
    layout="wide",
    # "auto": sidebar expanded on desktop, collapsed by default on mobile
    # (the toggle button stays available - never hidden again).
    initial_sidebar_state="auto",
)

# ----------------------------- Theme bootstrap -----------------------------
# Dark is the default; a ?theme=light query param (set by the toggle, survives
# reloads and shareable links) or a previous in-session choice wins.
_qp_theme = None
try:
    _qp_theme = st.query_params.get("theme")
except Exception:
    _qp_theme = None
if _qp_theme in ("dark", "light") and "theme_mode" not in st.session_state:
    st.session_state["theme_mode"] = _qp_theme
st.session_state.setdefault("theme_mode", "dark")
THEME_MODE_ACTIVE = st.session_state["theme_mode"]

# Language choice can also ride in the URL (?lang=FR) so links keep it.
try:
    _qp_lang = st.query_params.get("lang")
except Exception:
    _qp_lang = None
if _qp_lang in ("EN", "FR") and "lang_choice" not in st.session_state:
    st.session_state["lang_choice"] = _qp_lang

ASSETS = pathlib.Path(__file__).parent / "assets"
CSS_PATH = ASSETS / "style.css"
if CSS_PATH.exists():
    try:
        css_content = CSS_PATH.read_text(encoding="utf-8")
        st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)
    except Exception as e:
        st.error(f"Error loading CSS: {e}")
else:
    st.error(f"CSS file not found at: {CSS_PATH}")
    st.info("Expected location: assets/style.css")

if THEME_MODE_ACTIVE == "light":
    LIGHT_CSS_PATH = ASSETS / "style-light.css"
    if LIGHT_CSS_PATH.exists():
        try:
            st.markdown(f"<style>{LIGHT_CSS_PATH.read_text(encoding='utf-8')}</style>",
                        unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Error loading light CSS: {e}")

GLOBE_PATH = ASSETS / "globe.png"
# Watermark globe on BOTH themes: the source PNG is a bright image, so it
# shows as-is on the dark canvas, and gets CSS-inverted on the light one.
if GLOBE_PATH.exists():
    globe_data = base64.b64encode(GLOBE_PATH.read_bytes()).decode("ascii")
    if THEME_MODE_ACTIVE == "light":
        globe_extra = "filter: invert(1); opacity: 0.045;"
    else:
        globe_extra = "opacity: 0.03;"
    st.markdown(
        f"""<style>
        .stApp::after {{
            content: "";
            position: fixed;
            inset: 0;
            background-image: url("data:image/png;base64,{globe_data}");
            background-position: center;
            background-repeat: no-repeat;
            background-size: 130vw auto;
            {globe_extra}
            pointer-events: none;
            z-index: 0;
        }}
        .stApp section.main {{ position: relative; z-index: 1; }}
        @media (max-width: 768px) {{
            .stApp::after {{ display: none; }}
        }}
        </style>""",
        unsafe_allow_html=True,
    )

from core.data import load_data
from translations import t
from views.common import svg_icon
from views.favorites import render_favorites_menu


# ----------------------------- Sidebar -----------------------------
with st.sidebar:
    lang = st.radio("Language / Langue", ["EN", "FR"], horizontal=True,
                    index=0, key="lang_choice").lower()
    # Expose for the view modules (they read st.session_state["lang"]).
    st.session_state["lang"] = lang

    # Light / dark mode toggle (persisted to the URL as ?theme=...)
    if "theme_toggle" not in st.session_state:
        st.session_state["theme_toggle"] = st.session_state["theme_mode"]
    selected_mode = st.segmented_control(
        t("theme_label", lang), ["dark", "light"],
        format_func=lambda m: t(f"theme_{m}", lang),
        key="theme_toggle")
    if selected_mode and selected_mode != st.session_state["theme_mode"]:
        st.session_state["theme_mode"] = selected_mode
        try:
            if selected_mode == "light":
                st.query_params["theme"] = "light"
            else:
                st.query_params.pop("theme", None)
        except Exception:
            pass
        st.rerun()

    # Dataset line under the brand (public info only: coverage & sources,
    # no technical pipeline details).
    _df_meta = load_data()
    brand_sub = t("app_subtitle", lang,
                  n=_df_meta["country"].nunique(),
                  ymin=int(_df_meta["year"].min()), ymax=int(_df_meta["year"].max()))
    st.markdown(
        f'''<div class="brand-card">
        <div class="brand-mark">{svg_icon("globe", 26)}</div>
        <div class="brand-text">
        <div class="brand-name">{t("app_title", lang)}</div>
        <div class="brand-sub">{brand_sub}</div>
        </div>
        </div>''',
        unsafe_allow_html=True,
    )

    # Country favorites menu (starred on the Country Profile page)
    render_favorites_menu(lang)

    st.markdown(
        f'''<div class="side-card side-card-credits">
        <div class="sidebar-credit">
        © {pd.Timestamp.now().year} <b>Maxime NDACLEU</b>
        </div>
        <div style="margin-top:10px;">
        <a class="social-btn" href="https://github.com/maxin-dac" target="_blank">{svg_icon("github")}GitHub</a>
        <a class="social-btn" href="https://www.linkedin.com/in/maximendacleu" target="_blank">{svg_icon("linkedin")}LinkedIn</a>
        </div>
        </div>
        <div class="sidebar-source">{t("source", lang)}</div>''',
        unsafe_allow_html=True,
    )

# ----------------------------- Navigation -----------------------------
def _persist_url_state():
    """st.navigation link clicks rewrite the URL and drop query params;
    re-seed theme / language / favorites so reloads and shared links keep them."""
    try:
        qp = st.query_params
        if st.session_state.get("theme_mode") == "light" and qp.get("theme") != "light":
            qp["theme"] = "light"
        cur_lang = st.session_state.get("lang_choice", "EN")
        if qp.get("lang") != cur_lang:
            qp["lang"] = cur_lang
        favs = st.session_state.get("fav_iso3") or []
        if favs and qp.get_all("fav") != favs:
            qp["fav"] = favs
    except Exception:
        pass


_persist_url_state()

page_defs = [
    ("views/world_map.py", "tab_map", ":material/public:", True),
    ("views/trends.py", "tab_trend", ":material/trending_up:", False),
    ("views/country_profile.py", "tab_country", ":material/flag:", False),
    ("views/compare.py", "tab_compare", ":material/compare_arrows:", False),
    ("views/structure.py", "tab_struct", ":material/donut_small:", False),
    ("views/data_explorer.py", "tab_data", ":material/table_chart:", False),
]
pages = [st.Page(path, title=t(key, lang), icon=icon, default=default)
         for path, key, icon, default in page_defs]
nav = st.navigation(pages)
nav.run()

st.divider()
st.markdown(f'<div class="app-footer">{svg_icon("globe", 13)}<span>{t("footer", lang)}</span></div>',
            unsafe_allow_html=True)
