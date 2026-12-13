
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core.constants import (
    INCOME_COLORS,
    INCOME_ORDER,
    INVERSE_INDICATORS,
    REGION_COLORS,
    SECTOR_COLORS,
)
from core.indicators import show_indicator_info
from core.theme import style_plotly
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
render_page_header("tab_struct", "page_struct_desc", lang)
ctx = render_filter_panel(lang)
df, df_all = ctx["df"], ctx["df_all"]
sel_years, latest_year = ctx["sel_years"], ctx["latest_year"]
g = get_globals()

# ---------- 00. Intro & reference year ----------
intro_col, year_col = st.columns([3.2, 1], vertical_alignment="center")
with intro_col:
    st.markdown(
        f"""<div class="struct-intro">
        <div class="si-title">{t("struct_intro_title", lang)}</div>
        <div class="si-body">{t("struct_intro", lang)}</div>
        </div>""",
        unsafe_allow_html=True,
    )
with year_col:
    struct_year = st.selectbox(
        t("ref_year", lang),
        sorted(sel_years, reverse=True),
        index=0,
        key="struct_year",
    )

SECTOR_DEFS = [
    ("agriculture_pct", "Agriculture", SECTOR_COLORS["Agriculture"]),
    ("industry_pct", "Industry", SECTOR_COLORS["Industry"]),
    ("services_pct", "Services", SECTOR_COLORS["Services"]),
]


def _fmt_val(v: float) -> str:
    
    av = abs(v)
    if av >= 1000:
        return f"{v:,.0f}"
    if av >= 10:
        return f"{v:,.1f}"
    return f"{v:,.2f}"


def _padded_bounds(series: pd.Series, pad_ratio: float = 0.18) -> list[float]:
    
    lo = float(min(0.0, series.min()))
    hi = float(max(0.0, series.max()))
    span = hi - lo
    if span <= 0:
        span = 1.0
    pad_lo = span * pad_ratio if lo < 0 else 0.0
    pad_hi = span * pad_ratio if hi > 0 else 0.0
    return [lo - pad_lo, hi + pad_hi]


df_year = df[df["year"] == struct_year]
theme_mode = get_theme_mode()

# Global & income-group sector structure
section_head("01", "struct_s1_title", lang)
st.markdown(f'<div class="page-desc">{t("struct_s1_desc", lang)}</div>', unsafe_allow_html=True)

use_latest_sect = st.toggle(
    t("struct_latest_fallback", lang, y=struct_year),
    value=False,
    key="struct_sector_latest",
    help=t("struct_latest_fallback_help", lang, y=struct_year),
)

sect_cols = [k for k, _, _ in SECTOR_DEFS if k in df_year.columns]
if sect_cols:
    if use_latest_sect:
        df_upto = df[df["year"] <= struct_year].sort_values("year")
        df_sect_src = df_upto.groupby("country", as_index=False)[["income_group", "region"] + sect_cols].last()
        n_exact_sect = int(df_year[sect_cols].dropna(how="all").shape[0])
    else:
        df_sect_src = df_year[["country", "income_group", "region"] + sect_cols].copy()
        n_exact_sect = int(df_sect_src[sect_cols].dropna(how="all").shape[0])
    df_sect = df_sect_src[sect_cols].dropna(how="all")
    df_reg = (
        df_sect_src.groupby("region", observed=True)[sect_cols]
        .median()
        .dropna(how="all")
        .reset_index()
    )
    df_grp = (
        df_sect_src.groupby("income_group", observed=True)[sect_cols]
        .median()
        .dropna(how="all")
        .reset_index()
    )
else:
    df_sect = pd.DataFrame()
    df_reg = pd.DataFrame()
    df_grp = pd.DataFrame()
    n_exact_sect = 0

if not df_reg.empty or not df_grp.empty:
    col_region, col_income = st.columns([1, 1])

    with col_region:
        if not df_reg.empty:
            
            if "agriculture_pct" in df_reg.columns:
                df_reg = df_reg.sort_values("agriculture_pct", ascending=False, na_position="last").reset_index(drop=True)
            region_labels = []
            for r in df_reg["region"]:
                lbl = t(str(r), lang)
                if len(lbl) > 28 and ", " in lbl:  
                    head, _, tail = lbl.rpartition(", ")
                    lbl = head + ",<br>" + tail
                region_labels.append(lbl)

            fig_reg_mix = go.Figure()
            for key, label_key, color in SECTOR_DEFS:
                if key not in df_reg.columns:
                    continue
                vals = df_reg[key].fillna(0)
                fig_reg_mix.add_trace(
                    go.Bar(
                        y=region_labels,
                        x=vals,
                        name=t(label_key, lang),
                        orientation="h",
                        marker=dict(color=color),
                        text=[f"{v:.0f}%" if v >= 4 else "" for v in vals],
                        textposition="inside",
                        insidetextanchor="middle",
                        textfont=dict(color="#0b1220", size=12),
                        hovertemplate="%{y} · " + t(label_key, lang) + ": %{x:.1f}%<extra></extra>",
                    )
                )
            fig_reg_mix.update_layout(
                title=dict(text=t("sector_mix_by_region", lang, y=struct_year), font=dict(size=13)),
                barmode="stack",
                height=340,
                margin=dict(t=48, b=24, l=10, r=10),
                legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center", font_size=11),
                xaxis=dict(range=[0, 105], ticksuffix="%", showgrid=True),
                yaxis=dict(autorange="reversed"),  
                bargap=0.32,
            )
            st.plotly_chart(style_plotly(fig_reg_mix, theme_mode), width="stretch", theme="streamlit")
            if use_latest_sect:
                n_countries_sect = int(df_sect.shape[0])
                n_fallback = max(0, n_countries_sect - n_exact_sect)
                if n_fallback > 0:
                    st.caption(
                        t(
                            "sector_mix_region_caption_fallback",
                            lang,
                            n=n_countries_sect,
                            nf=n_fallback,
                            y=struct_year,
                        )
                    )
                else:
                    st.caption(t("sector_mix_region_caption", lang))
            else:
                st.caption(t("sector_mix_region_caption", lang))
        else:
            st.info(t("struct_not_available", lang))

    with col_income:
        if not df_grp.empty:
            df_grp["income_group"] = df_grp["income_group"].astype(str)
            order_map = {ig: i for i, ig in enumerate(INCOME_ORDER)}
            df_grp["_o"] = df_grp["income_group"].map(order_map).fillna(99)
            df_grp = df_grp.sort_values("_o", ascending=False).drop(columns="_o").reset_index(drop=True)

            fig_stack = go.Figure()
            for key, label_key, color in SECTOR_DEFS:
                if key not in df_grp.columns:
                    continue
                vals = df_grp[key].fillna(0)
                fig_stack.add_trace(
                    go.Bar(
                        y=[t(ig, lang) for ig in df_grp["income_group"]],
                        x=vals,
                        name=t(label_key, lang),
                        orientation="h",
                        marker=dict(color=color),
                        text=[f"{v:.0f}%" if v >= 4 else "" for v in vals],
                        textposition="inside",
                        insidetextanchor="middle",
                        textfont=dict(color="#0b1220", size=12),
                        hovertemplate="%{y} · " + t(label_key, lang) + ": %{x:.1f}%<extra></extra>",
                    )
                )
            fig_stack.update_layout(
                title=dict(text=t("sector_mix_by_income", lang, y=struct_year), font=dict(size=13)),
                barmode="stack",
                height=340,
                margin=dict(t=48, b=24, l=10, r=10),
                legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center", font_size=11),
                xaxis=dict(range=[0, 105], ticksuffix="%", showgrid=True),
                bargap=0.32,
            )
            st.plotly_chart(style_plotly(fig_stack, theme_mode), width="stretch", theme="streamlit")
            st.caption(t("sector_mix_caption", lang))
        else:
            st.info(t("struct_not_available", lang))
else:
    st.info(t("struct_not_available", lang))

# Group disparities & country rankings
st.divider()
section_head("02", "struct_disparity_title", lang)
st.markdown(f'<div class="page-desc">{t("struct_disparity_desc", lang)}</div>', unsafe_allow_html=True)

rank_ind = st.selectbox(
    t("ranking_indicator", lang),
    g["indicator_keys"],
    format_func=lambda x: ind_label(x, lang, with_pillar=True),
    key=f"rank_ind_{lang}",
)
show_indicator_info(rank_ind, lang)
direction_note = (
    t("struct_rank_lower", lang) if rank_ind in INVERSE_INDICATORS else t("struct_rank_higher", lang)
)
st.markdown(f'<div class="direction-note">{direction_note}</div>', unsafe_allow_html=True)

df_ind = df_year.dropna(subset=[rank_ind]).copy()
if not df_ind.empty:
    ilabel = ind_label(rank_ind, lang)

    m_col1, m_col2 = st.columns([1, 1.25])

    with m_col1:
        inc_med = (
            df_ind.groupby("income_group", observed=True)[rank_ind]
            .median()
            .dropna()
            .reset_index()
        )
        if not inc_med.empty:
            inc_med["income_group"] = inc_med["income_group"].astype(str)
            inc_order_map = {ig: i for i, ig in enumerate(INCOME_ORDER)}
            inc_med["_o"] = inc_med["income_group"].map(inc_order_map).fillna(99)
            inc_med = inc_med.sort_values("_o").drop(columns="_o")
            inc_labels = [t(ig, lang) for ig in inc_med["income_group"]]
            inc_colors = [INCOME_COLORS.get(ig, "#3b82f6") for ig in inc_med["income_group"]]

            fig_inc = go.Figure(
                go.Bar(
                    x=inc_labels,
                    y=inc_med[rank_ind],
                    marker=dict(color=inc_colors),
                    text=[_fmt_val(v) for v in inc_med[rank_ind]],
                    textposition="outside",
                    textfont=dict(size=11),
                    hovertemplate="<b>%{x}</b><br>" + ilabel + ": %{y:,.2f}<extra></extra>",
                )
            )
            fig_inc.update_layout(
                title=dict(text=t("median_by_income_title", lang, y=struct_year), font=dict(size=13)),
                showlegend=False,
                height=360,
                margin=dict(t=48, b=30, l=10, r=10),
                yaxis=dict(
                    title=ilabel,
                    range=_padded_bounds(inc_med[rank_ind]),
                    zeroline=True,
                    zerolinewidth=1.5,
                ),
                xaxis=dict(tickangle=-15),
            )
            st.plotly_chart(style_plotly(fig_inc, theme_mode), width="stretch", theme="streamlit")

    with m_col2:
        reg_med = (
            df_ind.groupby("region", observed=True)[rank_ind]
            .median()
            .dropna()
            .sort_values(ascending=True)
            .reset_index()
        )
        if not reg_med.empty:
            reg_labels = [t(r, lang) for r in reg_med["region"]]
            reg_colors = [REGION_COLORS.get(r, "#3b82f6") for r in reg_med["region"]]

            fig_reg = go.Figure(
                go.Bar(
                    x=reg_med[rank_ind],
                    y=reg_labels,
                    orientation="h",
                    marker=dict(color=reg_colors),
                    text=[_fmt_val(v) for v in reg_med[rank_ind]],
                    textposition="outside",
                    textfont=dict(size=11),
                    hovertemplate="<b>%{y}</b><br>" + ilabel + ": %{x:,.2f}<extra></extra>",
                )
            )
            fig_reg.update_layout(
                title=dict(text=t("median_by_region_title", lang, y=struct_year), font=dict(size=13)),
                showlegend=False,
                height=360,
                margin=dict(t=48, b=24, l=10, r=45),
                xaxis=dict(
                    title=ilabel,
                    range=_padded_bounds(reg_med[rank_ind]),
                    zeroline=True,
                    zerolinewidth=1.5,
                ),
            )
            st.plotly_chart(style_plotly(fig_reg, theme_mode), width="stretch", theme="streamlit")

    # Top 10 & Bottom 10 country rankings
    df_ind["_cname"] = df_ind["country"].map(lambda n: cname(n, lang))
    ascending = rank_ind in INVERSE_INDICATORS
    top10 = df_ind.sort_values(rank_ind, ascending=ascending).head(10)
    bottom10 = df_ind.sort_values(rank_ind, ascending=not ascending).head(10)

    r1, r2 = st.columns(2)
    with r1:
        fig_top = go.Figure(
            go.Bar(
                x=top10[rank_ind][::-1],
                y=top10["_cname"][::-1],
                orientation="h",
                marker=dict(color="#3778C2"),
                text=[_fmt_val(v) for v in top10[rank_ind][::-1]],
                textposition="outside",
                textfont=dict(size=11),
                hovertemplate="<b>%{y}</b><br>%{x:,.2f}<extra></extra>",
            )
        )
        fig_top.update_layout(
            title=dict(text=t("top10", lang, ind=ilabel, y=struct_year), font=dict(size=13)),
            showlegend=False,
            margin=dict(t=48, b=20, l=10, r=60),
            height=380,
            xaxis_title=ilabel,
        )
        st.plotly_chart(style_plotly(fig_top, theme_mode), width="stretch", theme="streamlit")
    with r2:
        fig_bot = go.Figure(
            go.Bar(
                x=bottom10[rank_ind][::-1],
                y=bottom10["_cname"][::-1],
                orientation="h",
                marker=dict(color="#5B7490"),
                text=[_fmt_val(v) for v in bottom10[rank_ind][::-1]],
                textposition="outside",
                textfont=dict(size=11),
                hovertemplate="<b>%{y}</b><br>%{x:,.2f}<extra></extra>",
            )
        )
        fig_bot.update_layout(
            title=dict(text=t("bottom10", lang, ind=ilabel, y=struct_year), font=dict(size=13)),
            showlegend=False,
            margin=dict(t=48, b=20, l=10, r=60),
            height=380,
            xaxis_title=ilabel,
        )
        st.plotly_chart(style_plotly(fig_bot, theme_mode), width="stretch", theme="streamlit")
    st.caption(t("struct_rank_note", lang))
else:
    st.info(t("no_data", lang))

# Living standards & GDP per capita distribution
st.divider()
section_head("03", "struct_s2_title", lang)
st.markdown(f'<div class="page-desc">{t("struct_s2_desc", lang)}</div>', unsafe_allow_html=True)

if "gdp_per_capita" in df_year.columns:
    df_wealth = df_year.dropna(subset=["gdp_per_capita"]).copy()
    df_wealth = df_wealth[df_wealth["gdp_per_capita"] > 0]
    world_med_gdp = float(df_all[df_all["year"] == struct_year]["gdp_per_capita"].median())

    if not df_wealth.empty:
        st.markdown(f"**{t('struct_income_stats', lang, y=struct_year)}**")
        stat_html = ""
        for ig in INCOME_ORDER:
            sub = df_wealth[df_wealth["income_group"] == ig]["gdp_per_capita"]
            if sub.empty:
                continue
            color = INCOME_COLORS[ig]
            med, lo, hi = sub.median(), sub.min(), sub.max()
            stat_html += f"""
            <div class="income-stat" style="border-top-color:{color};">
              <div class="is-name"><span class="sc-dot" style="background:{color};"></span>{t(ig, lang)}</div>
              <div class="is-med">${med:,.0f}</div>
              <div class="is-caption">{t("struct_median", lang)}</div>
              <div class="is-range">${lo:,.0f} – ${hi:,.0f}</div>
              <div class="is-caption">{t("struct_range", lang)}</div>
            </div>"""
        st.markdown(f'<div class="income-stats">{stat_html}</div>', unsafe_allow_html=True)

        st.markdown(f"**{t('struct_ladder', lang, y=struct_year)}**")
        ladder_c1, ladder_c2, ladder_c3 = st.columns([1.2, 1, 1], vertical_alignment="bottom")
        with ladder_c1:
            which = (
                st.segmented_control(
                    t("struct_ladder_select", lang),
                    ["richest", "poorest"],
                    format_func=lambda x: t(f"struct_ladder_{x}", lang),
                    default="richest",
                    key="struct_ladder_side",
                )
                or "richest"
            )
        with ladder_c2:
            n_show = st.slider(t("struct_ladder_n", lang), 5, 30, 12, key="struct_ladder_n")
        with ladder_c3:
            scale = (
                st.segmented_control(
                    t("struct_scale", lang),
                    ["linear", "log"],
                    format_func=lambda x: t(f"struct_scale_{x}", lang),
                    default="linear",
                    key="struct_ladder_scale",
                    help=t("struct_scale_log_hint", lang),
                )
                or "linear"
            )

        df_lad = df_wealth.copy()
        df_lad["_cname"] = df_lad["country"].map(lambda n: cname(n, lang))
        df_lad["income_label"] = df_lad["income_group"].map(lambda x: t(x, lang))
        df_lad = df_lad.sort_values("gdp_per_capita", ascending=False)
        df_lad = df_lad.head(n_show) if which == "richest" else df_lad.tail(n_show).sort_values("gdp_per_capita")
        color_seq = {t(ig, lang): INCOME_COLORS[ig] for ig in INCOME_ORDER}

        if scale == "linear":
            fig_lad = go.Figure(
                go.Bar(
                    x=df_lad["gdp_per_capita"],
                    y=df_lad["_cname"],
                    orientation="h",
                    marker=dict(color=[color_seq.get(v, "#64748b") for v in df_lad["income_label"]]),
                    text=[f"${v:,.0f}" for v in df_lad["gdp_per_capita"]],
                    textposition="outside",
                    textfont=dict(size=11),
                    customdata=df_lad["income_label"],
                    hovertemplate="<b>%{y}</b><br>$%{x:,.0f}<br>%{customdata}<extra></extra>",
                )
            )
            fig_lad.update_layout(
                height=max(320, 34 * len(df_lad) + 60),
                margin=dict(t=10, b=20, l=10, r=95),
                xaxis=dict(title="$ / person"),
                yaxis=dict(autorange="reversed" if which == "richest" else True),
            )
        else:
            fig_lad = go.Figure()
            for ig_label, sub in df_lad.groupby("income_label"):
                fig_lad.add_trace(
                    go.Scatter(
                        x=sub["gdp_per_capita"],
                        y=sub["_cname"],
                        mode="markers",
                        marker=dict(
                            size=13,
                            color=color_seq.get(ig_label, "#64748b"),
                            line=dict(color="rgba(255,255,255,0.6)", width=1),
                        ),
                        name=ig_label,
                        hovertemplate="<b>%{y}</b><br>$%{x:,.0f}<extra></extra>",
                    )
                )
            fig_lad.update_layout(
                height=max(320, 34 * len(df_lad) + 60),
                margin=dict(t=10, b=20, l=10, r=40),
                xaxis=dict(title="$ / person (log scale)", type="log"),
                legend=dict(orientation="h", y=-0.22, font_size=10),
            )

        if pd.notna(world_med_gdp):
            fig_lad.add_vline(x=world_med_gdp, line_dash="dash", line_color="#94a3b8", line_width=1.2)
            fig_lad.add_annotation(
                x=world_med_gdp,
                y=1,
                yref="paper",
                showarrow=False,
                text=t("struct_world_median_line", lang, v=world_med_gdp),
                font=dict(size=10, color="#94a3b8"),
                yanchor="bottom",
                xanchor="left",
            )
        st.plotly_chart(style_plotly(fig_lad, theme_mode), width="stretch", theme="streamlit")
        if scale == "log":
            st.caption(t("struct_ladder_log_note", lang))
    else:
        st.info(t("no_data", lang))

# Resilience
import resilience

resilience.render(
    df_all,
    lang,
    theme_mode=theme_mode,
    countries=set(df["country"].unique()),
)
