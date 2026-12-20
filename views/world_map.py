"""World map page: choropleth and bubble views with regional medians."""

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from core.constants import GEO_STYLE, INCOME_COLORS, INCOME_ORDER, get_expressive_colorscale
from core.indicators import indicator_info, interpret_value, show_indicator_info
from core.theme import block_title, palette, style_plotly
from translations import t
from views.common import (
    cname,
    get_globals,
    get_theme_mode,
    ind_label,
    metric_card,
    render_filter_panel,
    render_kpi_strip,
    render_metric_row,
    render_page_header,
)

lang = st.session_state.get("lang", "en").lower()
mode = get_theme_mode()
pal = palette(mode)

render_page_header("tab_map", "page_map_desc", lang)
ctx = render_filter_panel(lang)
df, df_all = ctx["df"], ctx["df_all"]
sel_years = ctx["sel_years"]

render_kpi_strip(ctx, one_line=True)

g = get_globals()
c1, c2, c3 = st.columns([1.9, 1.4, 0.85], vertical_alignment="bottom")
with c1:
    map_ind = st.selectbox(
        t("map_indicator", lang),
        g["indicator_keys"],
        format_func=lambda x: ind_label(x, lang, with_pillar=True),
        key=f"map_ind_{lang}",
    )
with c2:
    map_type = st.segmented_control(
        t("map_type", lang),
        ["choropleth", "bubble"],
        format_func=lambda x: t(x, lang),
        default="choropleth",
        key=f"map_type_{lang}",
    ) or "choropleth"
with c3:
    map_year = st.selectbox(
        t("ref_year", lang),
        sorted(sel_years, reverse=True),
        index=0,
        key="map_yr",
    )
show_indicator_info(map_ind, lang)

size_choice_key = None
if map_type == "bubble":
    size_options = [map_ind]
    if "population_mn" in df.columns and map_ind != "population_mn":
        size_options.append("population_mn")
    size_choice_key = st.radio(
        t("bubble_size_label", lang),
        size_options,
        format_func=lambda x: ind_label(x, lang),
        index=0,
        horizontal=True,
    )

df_map = df[df["year"] == map_year].dropna(subset=[map_ind]).copy()
ilabel = ind_label(map_ind, lang)
cscale = get_expressive_colorscale(map_ind)
df_map["_cname"] = df_map["country"].map(lambda n: cname(n, lang))
world_median_map = (
    df_all[df_all["year"] == map_year][map_ind].median() if map_ind in df_all.columns else None
)
df_map["_interpret"] = df_map[map_ind].apply(
    lambda v: interpret_value(map_ind, v, world_median_map, lang)
)
df_map["_region"] = df_map["region"].map(lambda r: t(r, lang))
df_map["_income"] = df_map["income_group"].map(lambda gname: t(gname, lang))

if map_type == "choropleth":
    zmin, zmax = None, None
    if not df_map.empty and df_map[map_ind].nunique() > 1:
        zmin = float(np.percentile(df_map[map_ind], 2))
        zmax = float(np.percentile(df_map[map_ind], 98))
        if zmax <= zmin:
            zmin, zmax = None, None
    fig_map = go.Figure(
        go.Choropleth(
            locations=df_map["iso3"],
            z=df_map[map_ind],
            text=df_map["_cname"],
            customdata=df_map[[map_ind, "_region", "_income", "_interpret"]].values,
            zmin=zmin,
            zmax=zmax,
            hovertemplate=(
                "<b>%{text}</b><br>"
                + f"{ilabel}: %{{customdata[0]:,.2f}}<br>"
                + "<b>%{customdata[3]}</b><br>"
                + f"{t('region', lang)}: %{{customdata[1]}}<br>"
                + f"{t('income_level', lang)}: %{{customdata[2]}}<br><extra></extra>"
            ),
            colorscale=cscale,
            colorbar=dict(
                tickfont=dict(color=pal["muted"], size=10),
                len=0.62,
                thickness=12,
                outlinewidth=0,
            ),
            marker_line_color=pal["map_border"],
            marker_line_width=0.5,
        )
    )
else:
    size_col = size_choice_key if size_choice_key else map_ind
    df_map["_size"] = df_map[size_col].fillna(0).clip(lower=0)
    fig_map = go.Figure()
    for ig in INCOME_ORDER:
        sub = df_map[df_map["income_group"] == ig]
        if sub.empty or sub["_size"].max() <= 0:
            continue
        fig_map.add_trace(
            go.Scattergeo(
                locations=sub["iso3"],
                marker=dict(
                    size=sub["_size"],
                    sizemode="area",
                    sizeref=2.0 * sub["_size"].max() / (42 ** 2),
                    sizemin=4,
                    color=INCOME_COLORS[ig],
                    opacity=0.82,
                    line=dict(color=pal["bg"], width=0.6),
                ),
                text=sub["_cname"],
                customdata=sub[[map_ind, "_region", size_col, "_interpret"]].values,
                hovertemplate=(
                    "<b>%{text}</b><br>"
                    + f"{ilabel}: %{{customdata[0]:,.2f}}<br>"
                    + "<b>%{customdata[3]}</b><br>"
                    + f"{t('region', lang)}: %{{customdata[1]}}<br>"
                    + f"{ind_label(size_col, lang)}: %{{customdata[2]:,.2f}}<br><extra></extra>"
                ),
                name=t(ig, lang),
            )
        )

fig_map.update_layout(
    title=dict(text=f"{ilabel} - {map_year}"),
    geo=dict(**GEO_STYLE, projection_type="natural earth"),
    margin=dict(t=40, b=8, l=0, r=0),
    height=500,
)
if map_type == "bubble":
    fig_map.update_layout(legend=dict(orientation="h", y=-0.08, font_size=11))
st.plotly_chart(style_plotly(fig_map, mode), width="stretch", theme="streamlit")

if not df_map.empty and "region" in df_map.columns:
    block_title(t("median_by_region", lang, ind=ilabel, y=map_year))
    reg_med = (
        df_map.groupby("region")[map_ind]
        .median()
        .round(2)
        .sort_values(ascending=False)
        .reset_index()
    )
    region_help_base = indicator_info(map_ind, lang, "tip") or indicator_info(map_ind, lang, "desc")
    region_cards = []
    for _, row in reg_med.iterrows():
        region_name = t(row["region"], lang)
        region_cards.append(
            metric_card(
                region_name,
                f"{row[map_ind]:,.1f}",
                min_h=98,
                help_text=(
                    f"{t('region_median_help', lang, region=region_name, y=map_year)} "
                    f"· {ilabel}: {row[map_ind]:,.2f} · {region_help_base}"
                ),
            )
        )
    render_metric_row(region_cards, one_line=True)
