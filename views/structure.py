"""Economic Structure page - redesigned for a general audience.

Three plain-language questions:
1. How is wealth produced?      -> sector mix (donut + income-group stacked bars)
2. How rich are countries?      -> GDP per capita (group stats + ladder chart)
3. Rankings & resilience        -> top/bottom performers + shock resilience
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core.constants import INCOME_ORDER, INCOME_COLORS, SECTOR_COLORS, INVERSE_INDICATORS
from core.indicators import show_indicator_info
from core.theme import palette, style_plotly
from translations import t
from views.common import (get_theme_mode, cname, get_globals, ind_label, render_filter_panel,
                          render_page_header, section_head)

lang = st.session_state.get("lang", "en").lower()
render_page_header("tab_struct", "page_struct_desc", lang)
ctx = render_filter_panel(lang)
df, df_all = ctx["df"], ctx["df_all"]
sel_years, latest_year = ctx["sel_years"], ctx["latest_year"]
g = get_globals()

# ---------- 00. Intro explainer ----------
st.markdown(
    f'''<div class="struct-intro">
    <div class="si-title">{t("struct_intro_title", lang)}</div>
    <div class="si-body">{t("struct_intro", lang)}</div>
    </div>''', unsafe_allow_html=True)

SECTOR_DEFS = [
    ("agriculture_pct", "Agriculture", "sector_agri_desc", SECTOR_COLORS["Agriculture"]),
    ("industry_pct", "Industry", "sector_ind_desc", SECTOR_COLORS["Industry"]),
    ("services_pct", "Services", "sector_svc_desc", SECTOR_COLORS["Services"]),
]

# ---------- 01. How is wealth produced ----------
section_head("01", "struct_s1_title", lang)
st.markdown(f'<div class="page-desc">{t("struct_s1_desc", lang)}</div>', unsafe_allow_html=True)

sel_struct_country = st.selectbox(
    t("struct_sector_country", lang), g["all_countries"],
    index=(g["all_countries"].index("Cameroon") if "Cameroon" in g["all_countries"] else 0),
    key=f"struct_country_{lang}", format_func=lambda n: cname(n, lang))
struct_year = st.selectbox(t("ref_year", lang), sorted(sel_years, reverse=True), index=0, key="struct_year")

row_c = df[(df["country"] == sel_struct_country) & (df["year"] == struct_year)]
sect_vals = {key: (float(row_c[key].iloc[0]) if (not row_c.empty and key in row_c.columns
                                                and pd.notna(row_c[key].iloc[0])) else np.nan)
             for key, _, _, _ in SECTOR_DEFS}
income_of_country = (str(row_c["income_group"].iloc[0]) if not row_c.empty else None)
group_ref = df[(df["year"] == struct_year) & (df["income_group"] == income_of_country)]
group_med = {key: (float(group_ref[key].median()) if key in group_ref.columns else np.nan)
             for key, _, _, _ in SECTOR_DEFS}

if all(pd.notna(v) for v in sect_vals.values()):
    left, right = st.columns([1, 1.15])
    with left:
        fig_donut = go.Figure(go.Pie(
            labels=[t(label_key, lang) for _, label_key, _, _ in SECTOR_DEFS],
            values=[sect_vals[k] for k, _, _, _ in SECTOR_DEFS],
            hole=0.58,
            marker_colors=[c for _, _, _, c in SECTOR_DEFS],
            texttemplate="%{label}<br><b>%{value:.1f}%</b>",
            textposition="inside", insidetextorientation="horizontal",
            hovertemplate="%{label}: %{value:.1f}%<extra></extra>", sort=False))
        pal = palette(get_theme_mode())
        fig_donut.add_annotation(
            text=(f"<b>{cname(sel_struct_country, lang)}</b><br>"
                  f"<span style='font-size:11px;color:{pal['muted']}'>{struct_year}</span>"),
            showarrow=False, font=dict(size=14, color=pal["text"]))
        fig_donut.update_layout(title=dict(text=t("share_of_gdp", lang), font=dict(size=13)),
                                margin=dict(t=45, b=10, l=10, r=10), height=360,
                                showlegend=False, uniformtext=dict(minsize=10, mode="hide"))
        st.plotly_chart(style_plotly(fig_donut, get_theme_mode()), width="stretch", theme="streamlit")
    with right:
        cards_html = ""
        for key, label_key, desc_key, color in SECTOR_DEFS:
            val = sect_vals[key]
            gm = group_med[key]
            delta_txt = ""
            if pd.notna(gm):
                delta = val - gm
                arrow = "+" if delta >= 0 else "&#8722;"
                cls = "up" if delta >= 0 else "down"
                delta_txt = (f"<div class='sc-delta {cls}'>{t('sector_vs_income', lang, v=f'{gm:.1f}', delta=f'{arrow}{abs(delta):.1f} pp')}</div>")
            cards_html += f'''
            <div class="sector-card" style="border-left-color:{color};">
              <div class="sc-head"><span class="sc-dot" style="background:{color};"></span>
                <span class="sc-name">{t(label_key, lang)}</span>
                <span class="sc-value">{val:.1f}%</span></div>
              <div class="sc-desc">{t(desc_key, lang)}</div>
              {delta_txt}
            </div>'''
        st.markdown(f'<div class="sector-cards">{cards_html}</div>', unsafe_allow_html=True)
else:
    st.info(t("struct_not_available", lang))

st.markdown(f"**{t('sector_mix_by_income', lang, y=struct_year)}**")
sect_cols = [s for s in ["agriculture_pct", "industry_pct", "services_pct"] if s in df.columns]
df_grp = (df[df["year"] == struct_year]
          .groupby("income_group", observed=True)[sect_cols].median().dropna(how="all").reset_index())
if not df_grp.empty:
    # Plain strings (avoid categorical reindex pitfalls) + explicit display order:
    # data order maps bottom-to-top on horizontal bars, so reverse INCOME_ORDER
    # to show High income on top.
    df_grp["income_group"] = df_grp["income_group"].astype(str)
    order_map = {ig: i for i, ig in enumerate(INCOME_ORDER)}
    df_grp["_o"] = df_grp["income_group"].map(order_map).fillna(99)
    df_grp = df_grp.sort_values("_o", ascending=False).drop(columns="_o").reset_index(drop=True)
    fig_stack = go.Figure()
    for key, label_key, _, color in SECTOR_DEFS:
        if key not in df_grp.columns:
            continue
        vals = df_grp[key].fillna(0)
        fig_stack.add_trace(go.Bar(
            y=[t(ig, lang) for ig in df_grp["income_group"]],
            x=vals, name=t(label_key, lang), orientation="h",
            marker=dict(color=color), text=[f"{v:.0f}%" for v in vals],
            textposition="inside", insidetextanchor="middle",
            textfont=dict(color="#0b1220", size=12),
            hovertemplate="%{y} · " + t(label_key, lang) + ": %{x:.1f}%<extra></extra>"))
    fig_stack.update_layout(barmode="stack", height=280,
                            margin=dict(t=20, b=10, l=10, r=10),
                            legend=dict(orientation="h", y=-0.18, font_size=11),
                            xaxis=dict(visible=False, range=[0, 100]),
                            bargap=0.35)
    st.plotly_chart(style_plotly(fig_stack, get_theme_mode()), width="stretch", theme="streamlit")
    st.caption(t("sector_mix_caption", lang))

# ---------- 02. How rich are countries ----------
st.divider()
section_head("02", "struct_s2_title", lang)
st.markdown(f'<div class="page-desc">{t("struct_s2_desc", lang)}</div>', unsafe_allow_html=True)

if "gdp_per_capita" in df.columns:
    df_wealth = df[df["year"] == struct_year].dropna(subset=["gdp_per_capita"]).copy()
    df_wealth = df_wealth[df_wealth["gdp_per_capita"] > 0]
    world_med_gdp = float(df_all[df_all["year"] == struct_year]["gdp_per_capita"].median())

    st.markdown(f"**{t('struct_income_stats', lang, y=struct_year)}**")
    stat_html = ""
    for ig in INCOME_ORDER:
        sub = df_wealth[df_wealth["income_group"] == ig]["gdp_per_capita"]
        if sub.empty:
            continue
        color = INCOME_COLORS[ig]
        med, lo, hi = sub.median(), sub.min(), sub.max()
        stat_html += f'''
        <div class="income-stat" style="border-top-color:{color};">
          <div class="is-name"><span class="sc-dot" style="background:{color};"></span>{t(ig, lang)}</div>
          <div class="is-med">${med:,.0f}</div>
          <div class="is-caption">{t("struct_median", lang)}</div>
          <div class="is-range">${lo:,.0f} – ${hi:,.0f}</div>
          <div class="is-caption">{t("struct_range", lang)}</div>
        </div>'''
    st.markdown(f'<div class="income-stats">{stat_html}</div>', unsafe_allow_html=True)

    st.markdown(f"**{t('struct_ladder', lang, y=struct_year)}**")
    ladder_c1, ladder_c2, ladder_c3 = st.columns([1.2, 1, 1])
    with ladder_c1:
        which = st.radio(t("struct_ladder_select", lang), ["richest", "poorest"],
                         format_func=lambda x: t(f"struct_ladder_{x}", lang),
                         horizontal=True, key="struct_ladder_side")
    with ladder_c2:
        n_show = st.slider(t("struct_ladder_n", lang), 5, 30, 12, key="struct_ladder_n")
    with ladder_c3:
        scale = st.radio(t("struct_scale", lang), ["linear", "log"],
                         format_func=lambda x: t(f"struct_scale_{x}", lang),
                         horizontal=True, key="struct_ladder_scale",
                         help=t("struct_scale_log_hint", lang))

    df_lad = df_wealth.copy()
    df_lad["_cname"] = df_lad["country"].map(lambda n: cname(n, lang))
    df_lad["income_label"] = df_lad["income_group"].map(lambda x: t(x, lang))
    df_lad = df_lad.sort_values("gdp_per_capita", ascending=False)
    df_lad = df_lad.head(n_show) if which == "richest" else df_lad.tail(n_show).sort_values("gdp_per_capita")
    color_seq = {t(ig, lang): INCOME_COLORS[ig] for ig in INCOME_ORDER}

    if scale == "linear":
        fig_lad = go.Figure(go.Bar(
            x=df_lad["gdp_per_capita"], y=df_lad["_cname"], orientation="h",
            marker=dict(color=[color_seq.get(v, "#64748b") for v in df_lad["income_label"]]),
            text=[f"${v:,.0f}" for v in df_lad["gdp_per_capita"]],
            textposition="outside", textfont=dict(size=11),
            customdata=df_lad["income_label"],
            hovertemplate="<b>%{y}</b><br>$%{x:,.0f}<br>%{customdata}<extra></extra>"))
        fig_lad.update_layout(height=max(320, 34 * len(df_lad) + 60),
                              margin=dict(t=10, b=20, l=10, r=95),
                              xaxis=dict(title="$ / person"),
                              yaxis=dict(autorange="reversed" if which == "richest" else True))
        fig_lad.add_vline(x=world_med_gdp, line_dash="dash", line_color="#94a3b8", line_width=1.2)
        fig_lad.add_annotation(x=world_med_gdp, y=1, yref="paper", showarrow=False,
                               text=t("struct_world_median_line", lang, v=world_med_gdp),
                               font=dict(size=10, color="#94a3b8"), yanchor="bottom", xanchor="left")
        st.plotly_chart(style_plotly(fig_lad, get_theme_mode()), width="stretch", theme="streamlit")
    else:
        fig_lad = go.Figure()
        for ig_label, sub in df_lad.groupby("income_label"):
            fig_lad.add_trace(go.Scatter(
                x=sub["gdp_per_capita"], y=sub["_cname"], mode="markers",
                marker=dict(size=13, color=color_seq.get(ig_label, "#64748b"),
                            line=dict(color="rgba(255,255,255,0.6)", width=1)),
                name=ig_label,
                hovertemplate="<b>%{y}</b><br>$%{x:,.0f}<extra></extra>"))
        fig_lad.update_layout(height=max(320, 34 * len(df_lad) + 60),
                              margin=dict(t=10, b=20, l=10, r=40),
                              xaxis=dict(title="$ / person (log scale)", type="log"),
                              legend=dict(orientation="h", y=-0.22, font_size=10))
        fig_lad.add_vline(x=world_med_gdp, line_dash="dash", line_color="#94a3b8", line_width=1.2)
        fig_lad.add_annotation(x=world_med_gdp, y=1, yref="paper", showarrow=False,
                               text=t("struct_world_median_line", lang, v=world_med_gdp),
                               font=dict(size=10, color="#94a3b8"), yanchor="bottom", xanchor="left")
        st.plotly_chart(style_plotly(fig_lad, get_theme_mode()), width="stretch", theme="streamlit")
    if scale == "log":
        st.caption(t("struct_ladder_log_note", lang))

# ---------- 03. Rankings ----------
st.divider()
section_head("03", "struct_ranking_title", lang)
rank_ind = st.selectbox(t("ranking_indicator", lang), g["indicator_keys"],
                        format_func=lambda x: ind_label(x, lang, with_pillar=True), key=f"rank_ind_{lang}")
show_indicator_info(rank_ind, lang)
direction_note = (t("struct_rank_lower", lang) if rank_ind in INVERSE_INDICATORS
                  else t("struct_rank_higher", lang))
st.markdown(f'<div class="direction-note">{direction_note}</div>', unsafe_allow_html=True)

df_rank_struct = df[df["year"] == struct_year].dropna(subset=[rank_ind]).copy()
if not df_rank_struct.empty:
    df_rank_struct["_cname"] = df_rank_struct["country"].map(lambda n: cname(n, lang))
    ascending = rank_ind in INVERSE_INDICATORS
    top10 = df_rank_struct.sort_values(rank_ind, ascending=ascending).head(10)
    bottom10 = df_rank_struct.sort_values(rank_ind, ascending=not ascending).head(10)
    r1, r2 = st.columns(2)
    with r1:
        fig_top = go.Figure(go.Bar(
            x=top10[rank_ind][::-1], y=top10["_cname"][::-1], orientation="h",
            marker=dict(color="#3778C2"),
            text=[f"{v:,.1f}" for v in top10[rank_ind][::-1]],
            textposition="outside", textfont=dict(size=11),
            hovertemplate="<b>%{y}</b><br>%{x:,.2f}<extra></extra>"))
        fig_top.update_layout(title=t("top10", lang, ind=ind_label(rank_ind, lang), y=struct_year),
                              showlegend=False, margin=dict(t=50, b=20, l=10, r=60), height=380,
                              xaxis_title=ind_label(rank_ind, lang))
        st.plotly_chart(style_plotly(fig_top, get_theme_mode()), width="stretch", theme="streamlit")
    with r2:
        fig_bot = go.Figure(go.Bar(
            x=bottom10[rank_ind][::-1], y=bottom10["_cname"][::-1], orientation="h",
            marker=dict(color="#5B7490"),
            text=[f"{v:,.1f}" for v in bottom10[rank_ind][::-1]],
            textposition="outside", textfont=dict(size=11),
            hovertemplate="<b>%{y}</b><br>%{x:,.2f}<extra></extra>"))
        fig_bot.update_layout(title=t("bottom10", lang, ind=ind_label(rank_ind, lang), y=struct_year),
                              showlegend=False, margin=dict(t=50, b=20, l=10, r=60), height=380,
                              xaxis_title=ind_label(rank_ind, lang))
        st.plotly_chart(style_plotly(fig_bot, get_theme_mode()), width="stretch", theme="streamlit")
    st.caption(t("struct_rank_note", lang))

# ---------- 04. Resilience ----------
import resilience
resilience.render(df_all, lang, theme_mode=get_theme_mode())
