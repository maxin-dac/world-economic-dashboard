"""World Map page: KPI overview + interactive world map + regional medians."""
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from core.constants import INCOME_ORDER, INCOME_COLORS, GEO_STYLE, get_expressive_colorscale
from core.indicators import interpret_value, indicator_info, show_indicator_info
from core.theme import style_plotly
from translations import t
from views.common import (get_theme_mode, cname, get_globals, ind_label, metric_card,
                          render_filter_panel, render_kpi_strip, render_metric_row,
                          render_page_header)

lang = st.session_state.get("lang", "en").lower()
render_page_header("tab_map", "page_map_desc", lang)
ctx = render_filter_panel(lang)
df, df_all = ctx["df"], ctx["df_all"]
sel_years, latest_year = ctx["sel_years"], ctx["latest_year"]

render_kpi_strip(ctx)
st.divider()

c1, c2, c3 = st.columns([2, 1, 1])
g = get_globals()
with c1:
    map_ind = st.selectbox(t("map_indicator", lang), g["indicator_keys"],
                           format_func=lambda x: ind_label(x, lang, with_pillar=True), key=f"map_ind_{lang}")
with c2:
    map_type = st.radio(t("map_type", lang), ["choropleth", "bubble"],
                        format_func=lambda x: t(x, lang), horizontal=True)
with c3:
    map_year = st.selectbox(t("ref_year", lang), sorted(sel_years, reverse=True), index=0, key="map_yr")
show_indicator_info(map_ind, lang)

size_choice_key = None
if map_type == "bubble":
    size_options = [map_ind]
    if "population_mn" in df.columns and map_ind != "population_mn":
        size_options.append("population_mn")
    size_choice_key = st.radio(t("bubble_size_label", lang), size_options,
                               format_func=lambda x: ind_label(x, lang), index=0, horizontal=True)

df_map = df[df["year"] == map_year].dropna(subset=[map_ind]).copy()
ilabel = ind_label(map_ind, lang)
cscale = get_expressive_colorscale(map_ind)
df_map["_cname"] = df_map["country"].map(lambda n: cname(n, lang))
world_median_map = (df_all[df_all["year"] == map_year][map_ind].median() if map_ind in df_all.columns else None)
df_map["_interpret"] = df_map[map_ind].apply(lambda v: interpret_value(map_ind, v, world_median_map, lang))

if map_type == "choropleth":
    zmin, zmax = None, None
    if not df_map.empty and df_map[map_ind].nunique() > 1:
        zmin = float(np.percentile(df_map[map_ind], 2))
        zmax = float(np.percentile(df_map[map_ind], 98))
        if zmax <= zmin:
            zmin, zmax = None, None
    fig_map = go.Figure(go.Choropleth(
        locations=df_map["iso3"], z=df_map[map_ind], text=df_map["_cname"],
        customdata=df_map[[map_ind, "region", "income_group", "_interpret"]].values,
        zmin=zmin, zmax=zmax,
        hovertemplate=("<b>%{text}</b><br>" + f"{ilabel}: %{{customdata[0]:,.2f}}<br>"
                       + "<b>%{customdata[3]}</b><br>" + f"{t('region', lang)}: %{{customdata[1]}}<br>"
                       + f"{t('income_level', lang)}: %{{customdata[2]}}<br><extra></extra>"),
        colorscale=cscale, colorbar=dict(title=ilabel, len=0.6, thickness=15, tickfont=dict(size=10)),
        marker_line_color="#78909c", marker_line_width=0.6))
    fig_map.update_layout(title=dict(text=f"{ilabel} - {map_year}", font=dict(size=15)),
                          geo=dict(**GEO_STYLE, projection_type="natural earth"),
                          margin=dict(t=50, b=0, l=0, r=0), height=520)
else:
    size_col = size_choice_key if size_choice_key else map_ind
    df_map["_size"] = df_map[size_col].fillna(0).clip(lower=0)
    fig_map = go.Figure()
    for ig in INCOME_ORDER:
        sub = df_map[df_map["income_group"] == ig]
        if sub.empty or sub["_size"].max() <= 0:
            continue
        fig_map.add_trace(go.Scattergeo(
            locations=sub["iso3"],
            marker=dict(size=sub["_size"], sizemode="area",
                        sizeref=2. * sub["_size"].max() / (42 ** 2), sizemin=4,
                        color=INCOME_COLORS[ig], opacity=0.85, line=dict(color="white", width=0.5)),
            text=sub["_cname"],
            customdata=sub[[map_ind, "region", size_col, "_interpret"]].values,
            hovertemplate=("<b>%{text}</b><br>" + f"{ilabel}: %{{customdata[0]:,.2f}}<br>"
                           + "<b>%{customdata[3]}</b><br>"
                           + f"{t('region', lang)}: %{{customdata[1]}}<br>"
                           + f"{ind_label(size_col, lang)}: %{{customdata[2]:,.2f}}<br><extra></extra>"),
            name=t(ig, lang)))
    fig_map.update_layout(title=dict(text=f"{ilabel} - {map_year}", font=dict(size=15)),
                          geo=dict(**GEO_STYLE, projection_type="natural earth"),
                          margin=dict(t=50, b=0, l=0, r=0), height=520,
                          legend=dict(orientation="h", y=-0.1, font_size=11))
st.plotly_chart(style_plotly(fig_map, get_theme_mode()), width="stretch", theme="streamlit")

st.markdown(t("median_by_region", lang, ind=ilabel, y=map_year))
if not df_map.empty and "region" in df_map.columns:
    reg_med = df_map.groupby("region")[map_ind].median().round(2).sort_values(ascending=False).reset_index()
    region_help_base = indicator_info(map_ind, lang, "tip") or indicator_info(map_ind, lang, "desc")
    region_cards = []
    for _, row in reg_med.iterrows():
        region_name = t(row["region"], lang)
        region_cards.append(metric_card(
            region_name, f"{row[map_ind]:,.1f}", min_h=132,
            help_text=(f"{t('region_median_help', lang, region=region_name, y=map_year)} "
                       f"· {ilabel}: {row[map_ind]:,.2f} · {region_help_base}"),
            text_value=False))
    render_metric_row(region_cards)
