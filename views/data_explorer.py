"""Data Explorer page: filterable dataset with quality formatting + Excel export + quality audit."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import streamlit as st

from core.constants import (PESTEL_LABEL_KEYS, PESTEL_PILLAR_ORDER, PESTEL_INDICATORS,
                            INVERSE_INDICATORS)
from core.theme import html_table
from translations import t
from views.common import get_theme_mode, cname, get_globals, ind_label, render_filter_panel, render_page_header, section_head

lang = st.session_state.get("lang", "en").lower()
render_page_header("tab_data", "page_data_desc", lang)
ctx = render_filter_panel(lang)
df = ctx["df"]
sel_years = ctx["sel_years"]
g = get_globals()

section_head("01", "tab_data_explorer_title", lang)
d1, d2, d3, d4 = st.columns(4)
with d1:
    search = st.text_input(t("search_country", lang), "")
with d2:
    filter_reg = st.multiselect(t("filter_region", lang), g["all_regions"], default=[],
                                key=f"dt_reg_{lang}", format_func=lambda x: t(x, lang))
with d3:
    data_year = st.selectbox(t("year_label", lang), sorted(sel_years, reverse=True), index=0, key="dt_yr")
with d4:
    pestel_options = ["all"] + PESTEL_PILLAR_ORDER
    pestel_choice = st.selectbox(t("pestel_pillar_label", lang), pestel_options,
                                 format_func=lambda x: t("pestel_all", lang) if x == "all" else t(PESTEL_LABEL_KEYS[x], lang),
                                 index=0)

df_view = df[df["year"] == data_year].copy()
if search:
    df_view = df_view[df_view["country"].str.contains(search, case=False, na=False)]
if filter_reg:
    df_view = df_view[df_view["region"].isin(filter_reg)]

if pestel_choice == "all":
    selected_keys = [k for k in g["indicator_keys"] if k in df_view.columns]
else:
    selected_keys = [k for k in PESTEL_INDICATORS[pestel_choice] if k in df_view.columns]

display_cols = ["country", "region", "income_group"] + selected_keys
label_mapping = {k: ind_label(k, lang) for k in g["indicator_keys"]}
label_mapping.update({"country": t("col_country", lang), "region": t("col_region", lang),
                      "income_group": t("income_level", lang)})

# --- Sorting (replaces the dataframe widget's click-to-sort, kept in HTML table) ---
sort_keys = [k for k in (["country", "region", "income_group"] + selected_keys) if k in df_view.columns]
sort_default = "gdp_per_capita" if "gdp_per_capita" in sort_keys else sort_keys[0]
s1, s2, s3 = st.columns([1.6, 1, 1.4])
with s1:
    sort_key = st.selectbox(t("sort_by", lang), sort_keys, index=sort_keys.index(sort_default),
                            format_func=lambda k: label_mapping.get(k, k), key="dt_sort_col")
with s2:
    sort_dir = st.radio(t("sort_order", lang), ["desc", "asc"],
                        format_func=lambda x: t(f"sort_{x}", lang), horizontal=True, key="dt_sort_dir")
with s3:
    st.write("")  # keep the row height aligned with the widgets
    st.caption(t("sort_hint", lang))

df_view = df_view.sort_values(sort_key, ascending=(sort_dir == "asc"), na_position="last")
df_display = df_view[display_cols].rename(columns=label_mapping).reset_index(drop=True)
country_col = t("col_country", lang)
if country_col in df_display.columns:
    df_display[country_col] = df_display[country_col].map(lambda n: cname(n, lang))
# Localize the region / income-group labels for the target audience (the raw
# dataset values are English-only).
for _col in (t("col_region", lang), t("income_level", lang)):
    if _col in df_display.columns:
        df_display[_col] = df_display[_col].map(lambda v: t(v, lang))
st.caption(t("showing", lang, n=len(df_display), y=data_year))

all_indicator_keys = [k for k in g["indicator_keys"] if k in df_view.columns]
num_cols = [label_mapping[k] for k in all_indicator_keys if label_mapping[k] in df_display.columns]
inverse_labels = {ind_label(k, lang) for k in INVERSE_INDICATORS if k in g["indicator_keys"]}
pos_cols = [c for c in num_cols if c not in inverse_labels]
neg_cols = [c for c in num_cols if c in inverse_labels]
mode_now = get_theme_mode()
null_bg = "#1e293b" if mode_now == "dark" else "#f1f5f9"
null_fg = "#94a3b8" if mode_now == "dark" else "#64748b"
NULL_STYLE = f"background-color: {null_bg}; color: {null_fg}; font-style: italic;"

def _is_null(val) -> bool:
    if val is None:
        return True
    if isinstance(val, float) and np.isnan(val):
        return True
    try:
        if pd.isna(val):
            return True
    except (TypeError, ValueError):
        pass
    if isinstance(val, str) and val.strip() in ("", "nan", "None", "NA", "N/A"):
        return True
    return False

def gradient_skip_nulls(series: pd.Series, cmap: str = "YlGnBu") -> list:
    numeric = pd.to_numeric(series, errors="coerce")
    valid = numeric.dropna()
    if valid.empty:
        return [NULL_STYLE] * len(series)
    vmin, vmax = valid.min(), valid.max()
    norm = mcolors.Normalize(vmin=vmin, vmax=vmax)
    cmap_fn = plt.get_cmap(cmap)
    result = []
    for val in numeric:
        if pd.isna(val):
            result.append(NULL_STYLE)
        else:
            rgba = cmap_fn(norm(val))
            bg = mcolors.to_hex(rgba)
            lum = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
            fg = "#172033" if lum > 0.45 else "#ffffff"
            result.append(f"background-color: {bg}; color: {fg}; font-weight: 500;")
    return result

def style_income_group(val) -> str:
    if _is_null(val):
        return NULL_STYLE
    s_lower = str(val).lower()
    hi_labels = {t("High income", "en").lower(), t("High income", "fr").lower()}
    um_labels = {t("Upper middle income", "en").lower(), t("Upper middle income", "fr").lower()}
    lm_labels = {t("Lower middle income", "en").lower(), t("Lower middle income", "fr").lower()}
    lo_labels = {t("Low income", "en").lower(), t("Low income", "fr").lower()}
    if mode_now == "dark":
        if any(l in s_lower for l in hi_labels) or "high" in s_lower:
            return "background-color:#064e3b;color:#a7f3d0;font-weight:600;"
        if any(l in s_lower for l in um_labels) or "upper" in s_lower:
            return "background-color:#78350f;color:#fde68a;font-weight:600;"
        if any(l in s_lower for l in lm_labels) or "lower" in s_lower:
            return "background-color:#7c2d12;color:#fed7aa;font-weight:600;"
        if any(l in s_lower for l in lo_labels) or s_lower == "low income":
            return "background-color:#7f1d1d;color:#fecaca;font-weight:600;"
    if any(l in s_lower for l in hi_labels) or "high" in s_lower:
        return "background-color:#d1fae5;color:#065f46;font-weight:600;"
    if any(l in s_lower for l in um_labels) or "upper" in s_lower:
        return "background-color:#fef3c7;color:#92400e;font-weight:600;"
    if any(l in s_lower for l in lm_labels) or "lower" in s_lower:
        return "background-color:#ffedd5;color:#9a3412;font-weight:600;"
    if any(l in s_lower for l in lo_labels) or s_lower == "low income":
        return "background-color:#fee2e2;color:#991b1b;font-weight:600;"
    return ""

def style_text_cells(val) -> str:
    return NULL_STYLE if _is_null(val) else ""

# Build the themed HTML table: per-cell inline styles (gradients, income badges,
# null treatment) + display-ready strings. Rendered inline so it follows BOTH
# themes (st.dataframe iframes stay locked to the dark base theme).
cell_styles = {}
for col in pos_cols:
    cell_styles[col] = gradient_skip_nulls(df_display[col], cmap="YlGnBu")
for col in neg_cols:
    cell_styles[col] = gradient_skip_nulls(df_display[col], cmap="YlOrRd")
income_col = label_mapping.get("income_group", "")
if income_col and income_col in df_display.columns:
    cell_styles[income_col] = style_income_group
for c in [c for c in df_display.columns if c not in num_cols and c != income_col]:
    cell_styles[c] = style_text_cells

df_str = df_display.copy()
for col in num_cols:
    if col in df_str.columns:
        df_str[col] = df_str[col].map(lambda v: "-" if _is_null(v) else f"{v:,.2f}")
html_table(df_str, cell_styles=cell_styles, max_height=560)

st.divider()
section_head("02", "tab_data_quality_title", lang)
from exports import export_excel
xlsx_bytes = export_excel(df_display, data_year, lang)
st.download_button(
    t("export_xlsx", lang, n=len(df_display), y=data_year),
    data=xlsx_bytes,
    file_name=f"world_economic_{data_year}.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

import dataquality
dataquality.render(df, lang, theme_mode=mode_now)
