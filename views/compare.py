"""Compare page: multi-country trajectories, ranking and summary table."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from core.constants import CATEGORICAL_COLORS, INVERSE_INDICATORS
from core.indicators import show_indicator_info
from core.theme import block_title, html_table, palette, style_plotly
from translations import t
from views.common import (
    cname,
    get_globals,
    get_theme_mode,
    ind_label,
    previous_year,
    render_filter_panel,
    render_page_header,
)

lang = st.session_state.get("lang", "en").lower()
mode = get_theme_mode()
pal = palette(mode)

render_page_header("tab_compare", "page_compare_desc", lang)
ctx = render_filter_panel(lang)
df = ctx["df"]
sel_years = ctx["sel_years"]
g = get_globals()
ALL_COUNTRIES = g["all_countries"]

defaults = [
    c
    for c in [
        "Cameroon",
        "France",
        "China",
        "Nigeria",
        "Brazil",
        "Germany",
        "India",
        "United States",
    ]
    if c in ALL_COUNTRIES
]
fc1, fc2 = st.columns([1.35, 1], vertical_alignment="bottom")
with fc1:
    sel_ctry = st.multiselect(
        t("select_countries", lang),
        ALL_COUNTRIES,
        default=defaults,
        max_selections=12,
        format_func=lambda n: cname(n, lang),
    )
with fc2:
    comp_ind = st.selectbox(
        t("indicator", lang),
        g["indicator_keys"],
        format_func=lambda x: ind_label(x, lang, with_pillar=True),
        key=f"cp_ind_{lang}",
    )
show_indicator_info(comp_ind, lang)

if not sel_ctry:
    st.info(t("select_least_one", lang))
else:
    df_cp = df[df["country"].isin(sel_ctry)].copy()
    df_cp["_cname"] = df_cp["country"].map(lambda n: cname(n, lang))
    fig_cp = px.line(
        df_cp,
        x="year",
        y=comp_ind,
        color="_cname",
        color_discrete_sequence=CATEGORICAL_COLORS,
        markers=True,
        labels={
            "year": t("year_label", lang),
            comp_ind: ind_label(comp_ind, lang),
            "_cname": "",
        },
        title=t("compare_evolution_title", lang),
    )
    fig_cp.update_traces(line_width=2, marker_size=4)
    fig_cp.update_layout(
        margin=dict(t=48, b=20, l=10, r=30),
        hovermode="x unified",
        legend=dict(orientation="h", y=-0.24, font_size=11),
        height=max(380, 320),
    )
    st.plotly_chart(style_plotly(fig_cp, mode), width="stretch", theme="streamlit")

    latest_year_cp = int(df_cp["year"].max())
    prev_year_cp = previous_year(sorted(df_cp["year"].unique()), latest_year_cp)
    df_latest_cp = df_cp[df_cp["year"] == latest_year_cp].dropna(subset=[comp_ind])
    if not df_latest_cp.empty:
        up_is_good = comp_ind not in INVERSE_INDICATORS
        df_rank = df_latest_cp.sort_values(comp_ind, ascending=up_is_good)
        fig_rank = go.Figure(
            go.Bar(
                x=df_rank[comp_ind],
                y=df_rank["_cname"],
                orientation="h",
                marker=dict(color=pal["accent"]),
                text=[f"{v:,.2f}" for v in df_rank[comp_ind]],
                textposition="outside",
                cliponaxis=False,
                textfont=dict(size=11, color=pal["muted"]),
                hovertemplate="<b>%{y}</b><br>"
                + ind_label(comp_ind, lang)
                + ": %{x:,.2f}<extra></extra>",
            )
        )
        fig_rank.update_layout(
            title=dict(
                text=t(
                    "ranking_title",
                    lang,
                    ind=ind_label(comp_ind, lang),
                    y=latest_year_cp,
                )
            ),
            showlegend=False,
            margin=dict(t=48, b=20, l=10, r=56),
            height=max(300, 34 * len(df_rank) + 90),
            xaxis_title=ind_label(comp_ind, lang),
        )
        st.plotly_chart(style_plotly(fig_rank, mode), width="stretch", theme="streamlit")

        df_prev_cp = df_cp[df_cp["year"] == prev_year_cp][["country", comp_ind]]
        summary = df_latest_cp[["country", comp_ind]].merge(
            df_prev_cp,
            on="country",
            how="left",
            suffixes=("_cur", "_prev"),
        )
        summary[t("delta", lang)] = summary[f"{comp_ind}_cur"] - summary[f"{comp_ind}_prev"]
        summary = summary.rename(
            columns={
                "country": t("col_country", lang),
                f"{comp_ind}_cur": ind_label(comp_ind, lang),
            }
        )
        summary = summary[
            [t("col_country", lang), ind_label(comp_ind, lang), t("delta", lang)]
        ]
        summary[t("col_country", lang)] = summary[t("col_country", lang)].map(
            lambda n: cname(n, lang)
        )
        block_title(t("summary_table", lang, y=latest_year_cp))

        cur_col, delta_col = ind_label(comp_ind, lang), t("delta", lang)
        disp = summary.copy()
        disp[cur_col] = disp[cur_col].map(lambda v: f"{v:,.2f}" if pd.notna(v) else "-")
        disp[delta_col] = disp[delta_col].map(lambda v: f"{v:+,.2f}" if pd.notna(v) else "-")
        delta_styles = []
        for d in summary[delta_col]:
            if pd.isna(d) or d == 0:
                delta_styles.append("")
            else:
                good = (d > 0) == up_is_good
                color = pal["good"] if good else pal["bad"]
                delta_styles.append(f"color: {color}; font-weight: 650;")
        html_table(disp, cell_styles={delta_col: delta_styles}, max_height=420)
