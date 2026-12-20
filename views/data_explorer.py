"""Data explorer page: searchable indicator table, exports and data quality."""

import numpy as np
import pandas as pd
import streamlit as st

from core.constants import (
    INCOME_COLORS,
    INVERSE_INDICATORS,
    PESTEL_INDICATORS,
    PESTEL_LABEL_KEYS,
    PESTEL_PILLAR_ORDER,
    SEQUENTIAL_BLUE,
    SEQUENTIAL_WARM,
)
from core.theme import html_table, mix_hex, palette
from translations import t
from views.common import (
    cname,
    get_globals,
    get_theme_mode,
    ind_label,
    render_filter_panel,
    render_page_header,
    section_head,
)

lang = st.session_state.get("lang", "en").lower()
mode_now = get_theme_mode()
pal = palette(mode_now)

render_page_header("tab_data", "page_data_desc", lang)
ctx = render_filter_panel(lang)
df = ctx["df"]
sel_years = ctx["sel_years"]
g = get_globals()

section_head("01", "tab_data_explorer_title", lang)
d1, d2, d3, d4 = st.columns([1.15, 1.25, 0.75, 0.95], vertical_alignment="bottom")
with d1:
    search = st.text_input(t("search_country", lang), "", key=f"dt_search_{lang}")
with d2:
    filter_reg = st.multiselect(
        t("filter_region", lang),
        g["all_regions"],
        default=[],
        key=f"dt_reg_{lang}",
        format_func=lambda x: t(x, lang),
    )
with d3:
    data_year = st.selectbox(
        t("year_label", lang), sorted(sel_years, reverse=True), index=0, key="dt_yr"
    )
with d4:
    pestel_options = ["all"] + PESTEL_PILLAR_ORDER
    pestel_choice = st.selectbox(
        t("pestel_pillar_label", lang),
        pestel_options,
        format_func=lambda x: t("pestel_all", lang)
        if x == "all"
        else t(PESTEL_LABEL_KEYS[x], lang),
        index=0,
        key=f"dt_pestel_{lang}",
    )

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
label_mapping.update(
    {
        "country": t("col_country", lang),
        "region": t("col_region", lang),
        "income_group": t("income_level", lang),
    }
)

sort_keys = [k for k in (["country", "region", "income_group"] + selected_keys) if k in df_view.columns]
sort_default = "gdp_per_capita" if "gdp_per_capita" in sort_keys else sort_keys[0]
s1, s2, s3 = st.columns([1.6, 1, 1.4], vertical_alignment="bottom")
with s1:
    sort_key = st.selectbox(
        t("sort_by", lang),
        sort_keys,
        index=sort_keys.index(sort_default),
        format_func=lambda k: label_mapping.get(k, k),
        key="dt_sort_col",
    )
with s2:
    sort_dir = st.radio(
        t("sort_order", lang),
        ["desc", "asc"],
        format_func=lambda x: t(f"sort_{x}", lang),
        horizontal=True,
        key="dt_sort_dir",
    )
with s3:
    st.caption(t("sort_hint", lang))

df_view = df_view.sort_values(sort_key, ascending=(sort_dir == "asc"), na_position="last")
df_display = df_view[display_cols].rename(columns=label_mapping).reset_index(drop=True)
country_col = t("col_country", lang)
if country_col in df_display.columns:
    df_display[country_col] = df_display[country_col].map(lambda n: cname(n, lang))
for _col in (t("col_region", lang), t("income_level", lang)):
    if _col in df_display.columns:
        df_display[_col] = df_display[_col].map(lambda v: t(v, lang))
st.caption(t("showing", lang, n=len(df_display), y=data_year))

all_indicator_keys = [k for k in g["indicator_keys"] if k in df_view.columns]
num_cols = [
    label_mapping[k] for k in all_indicator_keys if label_mapping[k] in df_display.columns
]
inverse_labels = {
    ind_label(k, lang) for k in INVERSE_INDICATORS if k in g["indicator_keys"]
}
pos_cols = [c for c in num_cols if c not in inverse_labels]
neg_cols = [c for c in num_cols if c in inverse_labels]
NULL_STYLE = f"background-color: {pal['null_bg']}; color: {pal['muted']}; font-style: italic;"
TINT_WEIGHT = 0.30 if mode_now != "dark" else 0.42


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


def _hex_to_rgb(color: str) -> tuple[int, int, int]:
    h = color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _sample_scale(colors: list[str], ratio: float) -> str:
    pos = min(max(ratio, 0.0), 1.0) * (len(colors) - 1)
    idx = min(int(pos), len(colors) - 2)
    frac = pos - idx
    c1 = _hex_to_rgb(colors[idx])
    c2 = _hex_to_rgb(colors[idx + 1])
    mixed = tuple(round(c1[i] * (1 - frac) + c2[i] * frac) for i in range(3))
    return "#" + "".join(f"{c:02x}" for c in mixed)


def gradient_styles(series: pd.Series, scale_colors: list[str]) -> list[str]:
    numeric = pd.to_numeric(series, errors="coerce")
    valid = numeric.dropna()
    if valid.empty:
        return [NULL_STYLE] * len(series)
    vmin, vmax = valid.min(), valid.max()
    span = vmax - vmin if vmax > vmin else 1.0
    result = []
    for val in numeric:
        if pd.isna(val):
            result.append(NULL_STYLE)
        else:
            tint = _sample_scale(scale_colors, (val - vmin) / span)
            bg = mix_hex(tint, pal["bg"], TINT_WEIGHT)
            result.append(
                f"background-color: {bg}; color: {pal['text']}; font-weight: 500;"
            )
    return result


income_color_map = {}
for _k, _v in INCOME_COLORS.items():
    income_color_map[t(_k, "en").lower()] = _v
    income_color_map[t(_k, "fr").lower()] = _v


def style_income_group(val) -> str:
    if _is_null(val):
        return NULL_STYLE
    color = income_color_map.get(str(val).lower())
    if not color:
        return ""
    bg = mix_hex(color, pal["bg"], 0.18 if mode_now != "dark" else 0.24)
    return f"background-color: {bg}; color: {pal['text']}; font-weight: 600;"


def style_text_cells(val) -> str:
    return NULL_STYLE if _is_null(val) else ""


cell_styles = {}
for col in pos_cols:
    cell_styles[col] = gradient_styles(df_display[col], SEQUENTIAL_BLUE)
for col in neg_cols:
    cell_styles[col] = gradient_styles(df_display[col], SEQUENTIAL_WARM)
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

from exports import export_excel, export_pdf

e1, e2 = st.columns(2)
with e1:
    st.download_button(
        t("export_xlsx", lang, n=len(df_display), y=data_year),
        data=lambda: export_excel(df_display, data_year, lang),
        file_name=f"world_economic_{data_year}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        width="stretch",
        key=f"dl_xlsx_{lang}_{data_year}",
    )
with e2:
    st.download_button(
        t("export_pdf", lang, n=len(df_display), y=data_year),
        data=lambda: export_pdf(df_display, data_year, lang),
        file_name=f"world_economic_{data_year}.pdf",
        mime="application/pdf",
        width="stretch",
        key=f"dl_pdf_{lang}_{data_year}",
    )

import dataquality

dataquality.render(df, lang, theme_mode=mode_now)
