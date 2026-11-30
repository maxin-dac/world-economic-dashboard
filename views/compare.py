"""Compare Countries page: multi-country trend lines, latest ranking and summary table."""
import pandas as pd
import plotly.express as px
import streamlit as st

from core.constants import INVERSE_INDICATORS
from core.indicators import show_indicator_info
from core.theme import html_table, style_plotly
from translations import t
from views.common import (get_theme_mode, cname, get_globals, ind_label, previous_year,
                          render_filter_panel, render_page_header)

lang = st.session_state.get("lang", "en").lower()
render_page_header("tab_compare", "page_compare_desc", lang)
ctx = render_filter_panel(lang)
df = ctx["df"]
sel_years = ctx["sel_years"]
g = get_globals()
ALL_COUNTRIES = g["all_countries"]

defaults = [c for c in ["Cameroon", "France", "China", "Nigeria", "Brazil", "Germany", "India", "United States"]
            if c in ALL_COUNTRIES]
sel_ctry = st.multiselect(t("select_countries", lang), ALL_COUNTRIES, default=defaults,
                          max_selections=12, format_func=lambda n: cname(n, lang))
comp_ind = st.selectbox(t("indicator", lang), g["indicator_keys"],
                        format_func=lambda x: ind_label(x, lang, with_pillar=True), key=f"cp_ind_{lang}")
show_indicator_info(comp_ind, lang)

if not sel_ctry:
    st.info(t("select_least_one", lang))
else:
    df_cp = df[df["country"].isin(sel_ctry)].copy()
    df_cp["_cname"] = df_cp["country"].map(lambda n: cname(n, lang))
    fig_cp = px.line(df_cp, x="year", y=comp_ind, color="_cname",
                     color_discrete_sequence=px.colors.qualitative.Set2, markers=True,
                     labels={"year": t("year_label", lang), comp_ind: ind_label(comp_ind, lang), "_cname": ""},
                     title=f"{ind_label(comp_ind, lang)} - {min(sel_years)}-{max(sel_years)}")
    fig_cp.update_layout(margin=dict(t=50, b=20, l=10, r=10), hovermode="x unified",
                         legend=dict(orientation="h", y=-0.25), height=400)
    st.plotly_chart(style_plotly(fig_cp, get_theme_mode()), width="stretch", theme="streamlit")

    latest_year_cp = int(df_cp["year"].max())
    prev_year_cp = previous_year(sorted(df_cp["year"].unique()), latest_year_cp)
    df_latest_cp = df_cp[df_cp["year"] == latest_year_cp].dropna(subset=[comp_ind])
    if not df_latest_cp.empty:
        ascending = comp_ind in INVERSE_INDICATORS
        df_rank = df_latest_cp.sort_values(comp_ind, ascending=ascending)
        fig_rank = px.bar(df_rank, x="_cname", y=comp_ind, color="_cname",
                          color_discrete_sequence=px.colors.qualitative.Set2,
                          labels={"_cname": t("col_country", lang), comp_ind: ind_label(comp_ind, lang)},
                          title=t("ranking_title", lang, ind=ind_label(comp_ind, lang), y=latest_year_cp))
        fig_rank.update_layout(showlegend=False, margin=dict(t=50, b=20, l=10, r=10), height=400)
        st.plotly_chart(style_plotly(fig_rank, get_theme_mode()), width="stretch", theme="streamlit")

        df_prev_cp = df_cp[df_cp["year"] == prev_year_cp][["country", comp_ind]]
        summary = df_latest_cp[["country", comp_ind]].merge(df_prev_cp, on="country", how="left",
                                                            suffixes=("_cur", "_prev"))
        summary[t("delta", lang)] = summary[f"{comp_ind}_cur"] - summary[f"{comp_ind}_prev"]
        summary = summary.rename(columns={"country": t("col_country", lang),
                                          f"{comp_ind}_cur": ind_label(comp_ind, lang)})
        summary = summary[[t("col_country", lang), ind_label(comp_ind, lang), t("delta", lang)]]
        summary[t("col_country", lang)] = summary[t("col_country", lang)].map(lambda n: cname(n, lang))
        st.markdown(f"**{t('summary_table', lang, y=latest_year_cp)}**")

        cur_col, delta_col = ind_label(comp_ind, lang), t("delta", lang)
        up_is_good = comp_ind not in INVERSE_INDICATORS
        disp = summary.copy()
        disp[cur_col] = disp[cur_col].map(lambda v: f"{v:,.2f}" if pd.notna(v) else "-")
        disp[delta_col] = disp[delta_col].map(lambda v: f"{v:+,.2f}" if pd.notna(v) else "-")
        delta_styles = []
        for d in summary[delta_col]:
            if pd.isna(d) or d == 0:
                delta_styles.append("")
            else:
                good = (d > 0) == up_is_good
                delta_styles.append(f"color: {'#1d9e75' if good else '#dc2626'}; font-weight: 700;")
        html_table(disp, cell_styles={delta_col: delta_styles}, max_height=420)
