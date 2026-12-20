"""Global Economic Intelligence Dashboard."""

import pathlib

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Global Economic Intelligence Dashboard",
    page_icon=":material/public:",
    layout="wide",
    initial_sidebar_state="auto",
)

_qp = st.query_params
if "theme_mode" not in st.session_state:
    st.session_state["theme_mode"] = "dark" if _qp.get("theme") == "dark" else "light"
if "lang_choice" not in st.session_state:
    _qp_lang = _qp.get("lang")
    st.session_state["lang_choice"] = _qp_lang if _qp_lang in ("EN", "FR") else "EN"
THEME_MODE_ACTIVE = st.session_state["theme_mode"]

ASSETS = pathlib.Path(__file__).parent / "assets"
STYLESHEETS = ("style.css", "style-dark.css") if THEME_MODE_ACTIVE == "dark" else ("style.css",)
for _css_name in STYLESHEETS:
    _css_path = ASSETS / _css_name
    if _css_path.exists():
        st.markdown(
            f"<style>{_css_path.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True,
        )
    else:
        st.error(f"Missing stylesheet: {_css_path.name}")

from core.data import load_data
from core.icons import svg
from translations import t
from views.favorites import render_favorites_menu


def _persist_url_state() -> None:
    try:
        qp = st.query_params
        if st.session_state.get("theme_mode") == "dark":
            if qp.get("theme") != "dark":
                qp["theme"] = "dark"
        elif "theme" in qp:
            qp.pop("theme", None)
        cur_lang = st.session_state.get("lang_choice", "EN")
        if qp.get("lang") != cur_lang:
            qp["lang"] = cur_lang
        favs = st.session_state.get("fav_iso3") or []
        if favs and qp.get_all("fav") != favs:
            qp["fav"] = favs
    except Exception:
        pass


with st.sidebar:
    lang = st.session_state.get("lang_choice", "EN").lower()
    st.session_state["lang"] = lang
    _df_meta = load_data()
    brand_sub = t(
        "app_subtitle",
        lang,
        n=_df_meta["country"].nunique(),
        ymin=int(_df_meta["year"].min()),
        ymax=int(_df_meta["year"].max()),
    )
    st.markdown(
        f'''<div class="brand-card">
        <div class="brand-mark">{svg("globe", 19)}</div>
        <div class="brand-text">
        <div class="brand-name">{t("app_title", lang)}</div>
        <div class="brand-sub">{brand_sub}</div>
        </div>
        </div>''',
        unsafe_allow_html=True,
    )

    lang = st.radio(
        "Language / Langue",
        ["EN", "FR"],
        horizontal=True,
        index=0,
        key="lang_choice",
    ).lower()
    st.session_state["lang"] = lang

    if "theme_toggle" not in st.session_state:
        st.session_state["theme_toggle"] = st.session_state["theme_mode"]
    selected_mode = st.segmented_control(
        t("theme_label", lang),
        ["light", "dark"],
        format_func=lambda m: t(f"theme_{m}", lang),
        key="theme_toggle",
        width="stretch",
    )
    if selected_mode and selected_mode != st.session_state["theme_mode"]:
        st.session_state["theme_mode"] = selected_mode
        if selected_mode == "dark":
            st.query_params["theme"] = "dark"
        else:
            st.query_params.pop("theme", None)
        st.rerun()

    render_favorites_menu(lang)

    st.markdown(
        f'''<div class="side-card side-card-credits">
        <div class="sidebar-credit">© {pd.Timestamp.now().year} <b>Maxime NDACLEU</b></div>
        <div class="social-row">
        <a class="social-btn" href="https://github.com/maxin-dac" target="_blank" rel="noopener">{svg("github", 13)}<span>GitHub</span></a>
        <a class="social-btn" href="https://www.linkedin.com/in/maximendacleu" target="_blank" rel="noopener">{svg("linkedin", 13)}<span>LinkedIn</span></a>
        </div>
        </div>
        <div class="sidebar-source">{t("source", lang)}</div>''',
        unsafe_allow_html=True,
    )

_persist_url_state()

page_defs = [
    ("views/world_map.py", "tab_map", ":material/public:", True),
    ("views/trends.py", "tab_trend", ":material/trending_up:", False),
    ("views/country_profile.py", "tab_country", ":material/flag:", False),
    ("views/compare.py", "tab_compare", ":material/compare_arrows:", False),
    ("views/structure.py", "tab_struct", ":material/donut_small:", False),
    ("views/data_explorer.py", "tab_data", ":material/table_chart:", False),
]
pages = [
    st.Page(path, title=t(key, lang), icon=icon, default=default)
    for path, key, icon, default in page_defs
]
nav = st.navigation(pages)
nav.run()

st.markdown(
    f'<div class="app-footer">{svg("globe", 13)}<span>{t("footer", lang)}</span></div>',
    unsafe_allow_html=True,
)
