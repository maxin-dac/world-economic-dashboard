"""Trends page: group medians over time and indicator scatter plots."""

import plotly.express as px
import streamlit as st

from core.constants import INCOME_COLORS, INCOME_ORDER, REGION_COLORS
from core.indicators import show_indicator_info
from core.theme import hex_to_rgba, palette, style_plotly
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
mode = get_theme_mode()
pal = palette(mode)

render_page_header("tab_trend", "page_trends_desc", lang)
ctx = render_filter_panel(lang)
df = ctx["df"]
sel_years = ctx["sel_years"]
g = get_globals()

section_head("01", "trend_evolution_title", lang)
t1, t2 = st.columns([2, 1.2], vertical_alignment="bottom")
with t1:
    trend_ind = st.selectbox(
        t("indicator", lang),
        g["indicator_keys"],
        format_func=lambda x: ind_label(x, lang, with_pillar=True),
        key=f"tr_ind_{lang}",
    )
with t2:
    group_col = st.radio(
        t("group_by", lang),
        ["income_group", "region"],
        format_func=lambda x: t("income_level" if x == "income_group" else "region", lang),
        horizontal=True,
    )
show_indicator_info(trend_ind, lang)

group_label_key = "income_level" if group_col == "income_group" else "region"
color_map_ = INCOME_COLORS if group_col == "income_group" else REGION_COLORS
cat_order_ = INCOME_ORDER if group_col == "income_group" else g["all_regions"]
df_tr = (
    df.groupby(["year", group_col])[trend_ind]
    .median()
    .reset_index()
    .rename(columns={trend_ind: "value"})
)
df_tr["group_label"] = df_tr[group_col].map(lambda x: t(x, lang))
display_color_map = {t(k, lang): v for k, v in color_map_.items()}
display_order = [t(x, lang) for x in cat_order_]

fig_tr = px.line(
    df_tr,
    x="year",
    y="value",
    color="group_label",
    color_discrete_map=display_color_map,
    category_orders={"group_label": display_order},
    markers=True,
    labels={
        "year": t("year_label", lang),
        "value": ind_label(trend_ind, lang),
        "group_label": "",
    },
    title=t(
        "trend_title",
        lang,
        ind=ind_label(trend_ind, lang),
        grp=t(group_label_key, lang).lower(),
        y0=min(sel_years),
        y1=max(sel_years),
    ),
)
fig_tr.update_traces(line_width=2.2, marker_size=4.5)
fig_tr.update_layout(
    margin=dict(t=48, b=20, l=10, r=30),
    hovermode="x unified",
    legend=dict(orientation="h", y=-0.28, font_size=11),
    height=420,
)
for event_year, label_key in [(2008, "ev_2008"), (2020, "ev_2020"), (2022, "ev_2022")]:
    if min(sel_years) <= event_year <= max(sel_years):
        fig_tr.add_vline(x=event_year, line_dash="dot", line_color=pal["muted"], line_width=1)
        fig_tr.add_annotation(
            x=event_year,
            y=1,
            yref="paper",
            text=t(label_key, lang).replace("\n", "<br>"),
            showarrow=False,
            yanchor="top",
            font=dict(size=10, color=pal["muted"]),
            bgcolor=hex_to_rgba(pal["bg"], 0.94),
            bordercolor=pal["axis"],
            borderwidth=1,
            borderpad=3,
        )
st.plotly_chart(style_plotly(fig_tr, mode), width="stretch", theme="streamlit")

section_head("02", "trend_scatter_title", lang)
s1, s2, s3 = st.columns(3, vertical_alignment="bottom")
with s1:
    x_ind = st.selectbox(
        t("x_axis", lang),
        g["indicator_keys"],
        format_func=lambda x: ind_label(x, lang),
        index=0,
        key=f"sx_{lang}",
    )
with s2:
    y_ind = st.selectbox(
        t("y_axis", lang),
        g["indicator_keys"],
        format_func=lambda x: ind_label(x, lang),
        index=min(2, len(g["indicator_keys"]) - 1),
        key=f"sy_{lang}",
    )
with s3:
    sc_yr = st.selectbox(
        t("year_label", lang),
        sorted(sel_years, reverse=True),
        index=0,
        key="syr",
    )

df_sc = df[df["year"] == sc_yr].dropna(subset=[x_ind, y_ind]).copy()
size_col = "gdp_total_bn" if "gdp_total_bn" in df_sc.columns else None
if size_col:
    df_sc = df_sc.dropna(subset=[size_col])
if not df_sc.empty:
    df_sc["income_label"] = df_sc["income_group"].map(lambda x: t(x, lang))
    df_sc["_cname"] = df_sc["country"].map(lambda n: cname(n, lang))
    fig_sc = px.scatter(
        df_sc,
        x=x_ind,
        y=y_ind,
        color="income_label",
        color_discrete_map={t(k, lang): v for k, v in INCOME_COLORS.items()},
        category_orders={"income_label": [t(v, lang) for v in INCOME_ORDER]},
        size=size_col,
        size_max=42,
        hover_name="_cname",
        labels={
            x_ind: ind_label(x_ind, lang),
            y_ind: ind_label(y_ind, lang),
            "income_label": t("income_level", lang),
        },
        title=t(
            "scatter_chart_title",
            lang,
            xi=ind_label(x_ind, lang),
            yi=ind_label(y_ind, lang),
            y=sc_yr,
        ),
    )
    fig_sc.update_traces(marker=dict(line=dict(width=0.6, color=pal["bg"]), opacity=0.85))
    fig_sc.update_layout(
        margin=dict(t=48, b=20, l=10, r=30),
        legend=dict(orientation="h", y=-0.2, font_size=11),
        height=440,
    )
    st.plotly_chart(style_plotly(fig_sc, mode), width="stretch", theme="streamlit")
else:
    st.info(t("no_data", lang))
