"""Country profile page: overview metrics, thematic charts and similar countries."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from core.constants import (
    DIVERGING_SCALE,
    GEO_STYLE,
    INCOME_COLORS,
    PESTEL_LABEL_KEYS,
    PESTEL_PILLAR_ORDER,
    SECTOR_COLORS,
    SECTOR_LABEL_KEYS,
)
from core.indicators import indicator_info
from core.theme import FONT_STACK, hex_to_rgba, palette, style_plotly
from translations import t
from views.common import (
    cname,
    get_globals,
    get_pestel_scores,
    get_theme_mode,
    ind_label,
    metric_card,
    previous_year,
    render_filter_panel,
    render_metric_row,
    render_page_header,
    safe_delta,
    section_head,
)
from views.favorites import (
    consume_pending_country,
    favorite_star,
    profile_widget_key,
    render_favorite_chips,
)

lang = st.session_state.get("lang", "en").lower()
mode = get_theme_mode()
pal = palette(mode)

render_page_header("tab_country", "page_country_desc", lang)
ctx = render_filter_panel(lang)
df, df_all = ctx["df"], ctx["df_all"]
g = get_globals()
ALL_COUNTRIES = g["all_countries"]

pending_country = consume_pending_country(lang, ALL_COUNTRIES)
if pending_country:
    default_idx = ALL_COUNTRIES.index(pending_country)
elif "Cameroon" in ALL_COUNTRIES:
    default_idx = ALL_COUNTRIES.index("Cameroon")
else:
    default_idx = 0

sel_col, star_col = st.columns([5, 1.2], vertical_alignment="bottom")
with sel_col:
    sel_country = st.selectbox(
        t("select_country", lang),
        ALL_COUNTRIES,
        index=default_idx,
        key=profile_widget_key(lang),
        format_func=lambda n: cname(n, lang),
    )
with star_col:
    favorite_star(lang, sel_country)
render_favorite_chips(lang, sel_country)

df_c = df[df["country"] == sel_country].sort_values("year")
if df_c.empty:
    st.warning(t("no_data", lang))
else:
    meta_row = df_c.dropna(subset=["latitude", "longitude"]).head(1)
    lat = float(meta_row["latitude"].iloc[0]) if not meta_row.empty else 0.0
    lon = float(meta_row["longitude"].iloc[0]) if not meta_row.empty else 0.0
    income_grp = str(df_c["income_group"].iloc[-1])
    region_val = str(df_c["region"].iloc[-1])
    years_c = sorted(df_c["year"].unique())
    latest_year_c = years_c[-1]
    prev_year_c = previous_year(years_c, latest_year_c)
    latest_c = df_c[df_c["year"] == latest_year_c].iloc[0]
    prev_c = df_c[df_c["year"] == prev_year_c].iloc[0]

    income_dot = INCOME_COLORS.get(income_grp, "#5F6368")
    st.markdown(
        f'<div class="country-head"><h2 class="country-name">'
        f'{cname(sel_country, lang)}</h2>'
        f'<div class="country-meta">'
        f'<span class="cm-item"><span class="cm-dot" style="background:{income_dot};"></span>'
        f'{t(income_grp, lang)}</span>'
        f'<span class="cm-item">{t(region_val, lang)}</span>'
        f'<span class="cm-item">{t("year_label", lang)}: {latest_year_c}</span>'
        f'</div></div>',
        unsafe_allow_html=True,
    )

    section_head("01", "country_overview_title", lang)

    gdp_val = latest_c.get("gdp_per_capita", None)
    gdp_delta = safe_delta(gdp_val, prev_c.get("gdp_per_capita", None))
    inf_val = latest_c.get("inflation", None)
    inf_delta = safe_delta(inf_val, prev_c.get("inflation", None))
    growth_val = latest_c.get("gdp_growth_pct", None)
    growth_delta = safe_delta(growth_val, prev_c.get("gdp_growth_pct", None))
    pop_val = latest_c.get("population_mn", None)
    gdp_tot = latest_c.get("gdp_total_bn", None)

    world_med = (
        df_all[df_all["year"] == latest_year_c]["gdp_per_capita"].median()
        if "gdp_per_capita" in df_all.columns
        else None
    )
    gdp_help = indicator_info("gdp_per_capita", lang, "tip")
    if world_med is not None and pd.notna(gdp_val) and pd.notna(world_med):
        gdp_help = (
            f"{t('vs_world', lang)}: {gdp_val - world_med:+,.0f} - "
            f"{indicator_info('gdp_per_capita', lang, 'desc')}"
        )

    def _txt(v, fmt):
        return fmt.format(v) if pd.notna(v) else "N/A"

    overview_cards = [
        metric_card(
            ind_label("gdp_per_capita", lang),
            _txt(gdp_val, "${:,.0f}"),
            min_h=128,
            delta_text=f"{gdp_delta:+,.0f}" if gdp_delta is not None else "",
            delta_good=None if gdp_delta is None else gdp_delta > 0,
            help_text=gdp_help,
        ),
        metric_card(
            ind_label("inflation", lang),
            _txt(inf_val, "{:.1f}%"),
            min_h=128,
            delta_text=f"{inf_delta:+.1f} pp" if inf_delta is not None else "",
            delta_good=None if inf_delta is None else inf_delta < 0,
            help_text=indicator_info("inflation", lang, "desc"),
        ),
        metric_card(
            ind_label("gdp_growth_pct", lang),
            _txt(growth_val, "{:.1f}%"),
            min_h=128,
            delta_text=f"{growth_delta:+.1f} pp" if growth_delta is not None else "",
            delta_good=None if growth_delta is None else growth_delta > 0,
            help_text=indicator_info("gdp_growth_pct", lang, "desc"),
        ),
        metric_card(
            ind_label("population_mn", lang),
            _txt(pop_val, "{:,.1f}"),
            min_h=128,
            help_text=indicator_info("population_mn", lang, "desc"),
        ),
        metric_card(
            ind_label("gdp_total_bn", lang),
            _txt(gdp_tot, "{:,.1f}"),
            min_h=128,
            help_text=indicator_info("gdp_total_bn", lang, "desc"),
        ),
    ]
    render_metric_row(overview_cards)


    map_col, donut_col = st.columns([1.5, 1])
    with map_col:
        geo_centered = dict(
            **GEO_STYLE,
            projection_type="natural earth",
            center=dict(lon=lon, lat=lat),
            projection_scale=2.5,
        )
        df_geo = df_all[df_all["year"] == int(latest_year_c)].copy()
        hl_color = INCOME_COLORS.get(income_grp, pal["accent"])
        fig_geo = go.Figure()
        other = df_geo[df_geo["country"] != sel_country]
        fig_geo.add_trace(
            go.Choropleth(
                locations=other["iso3"],
                z=[0.5] * len(other),
                colorscale=[[0, pal["land"]], [1, pal["land"]]],
                showscale=False,
                marker_line_color=pal["map_border"],
                marker_line_width=0.4,
                hoverinfo="skip",
            )
        )
        sel_geo = df_geo[df_geo["country"] == sel_country]
        if not sel_geo.empty:
            fig_geo.add_trace(
                go.Choropleth(
                    locations=sel_geo["iso3"],
                    z=[1],
                    colorscale=[[0, hl_color], [1, hl_color]],
                    showscale=False,
                    marker_line_color=pal["bg"],
                    marker_line_width=2.2,
                    text=[cname(sel_country, lang)],
                    hovertemplate=(
                        f"<b>{cname(sel_country, lang)}</b><br>"
                        f"{t('income_group_label', lang)}: {t(income_grp, lang)}<extra></extra>"
                    ),
                )
            )
        fig_geo.update_layout(
            title=dict(text=t("country_map_title", lang, c=cname(sel_country, lang))),
            geo=geo_centered,
            margin=dict(t=44, b=10, l=0, r=0),
            height=330,
        )
        st.plotly_chart(style_plotly(fig_geo, mode), width="stretch", theme="streamlit")
    with donut_col:
        agr = latest_c.get("agriculture_pct", None)
        ind_ = latest_c.get("industry_pct", None)
        svc = latest_c.get("services_pct", None)
        if all(pd.notna(v) for v in [agr, ind_, svc]):
            fig_donut = go.Figure(
                go.Pie(
                    labels=[t("Agriculture", lang), t("Industry", lang), t("Services", lang)],
                    values=[agr, ind_, svc],
                    hole=0.58,
                    marker_colors=[
                        SECTOR_COLORS["Agriculture"],
                        SECTOR_COLORS["Industry"],
                        SECTOR_COLORS["Services"],
                    ],
                    marker=dict(line=dict(color=pal["bg"], width=1.5)),
                    textinfo="percent",
                    textposition="inside",
                    insidetextorientation="horizontal",
                    textfont=dict(color="#ffffff", size=11),
                    hovertemplate="%{label}: %{value:.1f}%<extra></extra>",
                )
            )
            fig_donut.update_layout(
                title=dict(text=t("sector_breakdown", lang, y=int(latest_year_c))),
                uniformtext=dict(mode="hide", minsize=10),
                margin=dict(t=44, b=10, l=10, r=10),
                legend=dict(orientation="h", y=-0.16, font_size=11),
                height=320,
            )
            st.plotly_chart(style_plotly(fig_donut, mode), width="stretch", theme="streamlit")

    section_head("02", "country_analytics_title", lang)
    col1, col2 = st.columns(2)
    with col1:
        year_radar = int(latest_year_c)
        world_med_df = df_all[df_all["year"] == year_radar]
        region_med_df = df_all[
            (df_all["year"] == year_radar) & (df_all["region"] == region_val)
        ]
        country_scores = get_pestel_scores(df_c, df_all, year_radar)
        region_scores = get_pestel_scores(region_med_df, df_all, year_radar)
        world_scores = get_pestel_scores(world_med_df, df_all, year_radar)
        categories = [t(PESTEL_LABEL_KEYS[p], lang) for p in PESTEL_PILLAR_ORDER]
        radar_series = [
            (cname(sel_country, lang), country_scores, pal["accent"]),
            (t("region_median", lang), region_scores, pal["accent2"]),
            (t("world_median", lang), world_scores, pal["muted"]),
        ]
        fig_radar = go.Figure()
        for name, scores, color in radar_series:
            fig_radar.add_trace(
                go.Scatterpolar(
                    r=[scores.get(p, 0) for p in PESTEL_PILLAR_ORDER],
                    theta=categories,
                    fill="toself",
                    fillcolor=hex_to_rgba(color, 0.16),
                    line=dict(color=color, width=2),
                    name=name,
                )
            )
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
            showlegend=True,
            title=dict(text=t("pestel_performance_radar", lang)),
            margin=dict(l=40, r=40, t=60, b=40),
            height=380,
            legend=dict(orientation="h", y=-0.12, font_size=11),
        )
        st.plotly_chart(style_plotly(fig_radar, mode), width="stretch", theme="streamlit")
    with col2:
        exports_val = latest_c.get("exports_pct_gdp", None)
        imports_val = latest_c.get("imports_pct_gdp", None)
        balance_val = latest_c.get("current_account_pct_gdp", None)
        if all(pd.notna(v) for v in [exports_val, imports_val, balance_val]):
            fig_wf = go.Figure(
                go.Waterfall(
                    name="Trade Balance",
                    orientation="v",
                    measure=["relative", "relative", "total"],
                    x=[t("exports", lang), t("imports", lang), t("current_account", lang)],
                    y=[exports_val, -imports_val, balance_val],
                    text=[f"+{exports_val:.1f}%", f"-{imports_val:.1f}%", f"{balance_val:.1f}%"],
                    textposition="outside",
                    textfont=dict(color=pal["text"], size=11),
                    connector={"line": {"color": pal["muted"], "width": 1}},
                    increasing={"marker": {"color": pal["good"]}},
                    decreasing={"marker": {"color": pal["bad"]}},
                    totals={"marker": {"color": pal["accent"]}},
                )
            )
            fig_wf.update_layout(
                title=t("trade_balance_waterfall", lang),
                height=380,
                margin=dict(l=20, r=20, t=46, b=20),
                yaxis_title=t("pct_gdp", lang),
            )
            st.plotly_chart(style_plotly(fig_wf, mode), width="stretch", theme="streamlit")
        else:
            st.info(t("trade_data_unavailable", lang))

    col3, col4 = st.columns(2)
    with col3:
        df_s = df_c[["year", "agriculture_pct", "industry_pct", "services_pct"]].dropna()
        if not df_s.empty:
            df_s_melt = df_s.melt(
                id_vars="year",
                value_vars=["agriculture_pct", "industry_pct", "services_pct"],
                var_name="sector_key",
                value_name="value",
            )
            df_s_melt["sector"] = df_s_melt["sector_key"].map(
                lambda k: t(SECTOR_LABEL_KEYS[k], lang)
            )
            fig_area = px.area(
                df_s_melt,
                x="year",
                y="value",
                color="sector",
                groupnorm="percent",
                labels={
                    "year": t("year_label", lang),
                    "value": t("share_of_gdp", lang),
                    "sector": t("sector", lang),
                },
                title=t("sector_evolution_title", lang),
                color_discrete_map={
                    t("Agriculture", lang): SECTOR_COLORS["Agriculture"],
                    t("Industry", lang): SECTOR_COLORS["Industry"],
                    t("Services", lang): SECTOR_COLORS["Services"],
                },
            )
            fig_area.update_layout(
                height=380,
                margin=dict(l=20, r=20, t=46, b=20),
                legend=dict(orientation="h", y=-0.18),
            )
            st.plotly_chart(style_plotly(fig_area, mode), width="stretch", theme="streamlit")
        else:
            st.info(t("sector_data_unavailable", lang))
    with col4:
        indicators_hm = [
            "gdp_per_capita",
            "inflation",
            "debt_pct_gdp",
            "unemployment_pct",
            "life_expectancy",
            "electricity_access_pct",
            "internet_users_pct",
            "pm25_air_pollution",
        ]
        avail_hm = [i for i in indicators_hm if i in df_c.columns]
        if avail_hm and len(df_c) > 1:
            df_hm = df_c[["year"] + avail_hm].set_index("year").tail(10)
            df_norm = (df_hm - df_hm.min()) / (df_hm.max() - df_hm.min() + 1e-9)
            df_norm.columns = [ind_label(c, lang) for c in df_norm.columns]
            fig_hm = px.imshow(
                df_norm.T,
                labels=dict(
                    x=t("year_label", lang),
                    y=t("indicator", lang),
                    color=t("normalized_score", lang),
                ),
                title=t("indicator_trends_title", lang),
                color_continuous_scale=DIVERGING_SCALE,
                aspect="auto",
                zmin=0,
                zmax=1,
            )
            fig_hm.update_layout(height=380, margin=dict(l=60, r=20, t=50, b=20))
            st.plotly_chart(style_plotly(fig_hm, mode), width="stretch", theme="streamlit")
        else:
            st.info(t("heatmap_unavailable", lang))

    if "gdp_per_capita" in df_c.columns and "inflation" in df_c.columns:
        fig_comb = make_subplots(specs=[[{"secondary_y": True}]])
        fig_comb.add_trace(
            go.Scatter(
                x=df_c["year"],
                y=df_c["gdp_per_capita"],
                name=ind_label("gdp_per_capita", lang),
                line=dict(color=pal["accent"], width=2),
            ),
            secondary_y=False,
        )
        fig_comb.add_trace(
            go.Scatter(
                x=df_c["year"],
                y=df_c["inflation"],
                name=ind_label("inflation", lang),
                line=dict(color=pal["accent2"], width=2, dash="dot"),
            ),
            secondary_y=True,
        )
        fig_comb.update_layout(
            title=t("gdp_inflation_title", lang),
            legend=dict(orientation="h", y=-0.22),
            margin=dict(t=46, b=20, l=10, r=10),
            height=310,
        )
        axis_extra = dict(
            showgrid=False,
            tickfont=dict(color=pal["muted"], size=11),
            title_font=dict(color=pal["muted"], size=11),
            linecolor=pal["axis"],
        )
        fig_comb.update_yaxes(
            title_text=ind_label("gdp_per_capita", lang), secondary_y=False, **axis_extra
        )
        fig_comb.update_yaxes(
            title_text=ind_label("inflation", lang), secondary_y=True, **axis_extra
        )
        st.plotly_chart(style_plotly(fig_comb, mode), width="stretch", theme="streamlit")

    MINI_SPECS = [
        ("unemployment_pct", "gauge", [0, 30], pal["bad"]),
        ("gdp_growth_pct", "delta", None, None),
        ("primary_completion_rate_pct", "gauge", [0, 100], pal["good"]),
        ("life_expectancy", "gauge", [40, 90], pal["good"]),
        ("internet_users_pct", "gauge", [0, 100], pal["accent"]),
        ("electricity_access_pct", "gauge", [0, 100], pal["warning"]),
    ]
    mini_cols = st.columns(len(MINI_SPECS))
    for col, (key, mini_mode, grange, gcolor) in zip(mini_cols, MINI_SPECS):
        val = latest_c.get(key, None)
        if not pd.notna(val):
            continue
        label = ind_label(key, lang)
        with col:
            if mini_mode == "gauge":
                fig_mini = go.Figure(
                    go.Indicator(
                        mode="number+gauge",
                        value=val,
                        title={"text": label, "font": {"size": 11, "color": pal["muted"]}},
                        domain={"x": [0, 1], "y": [0, 1]},
                        gauge={
                            "axis": {"range": grange, "tickfont": {"size": 9, "color": pal["muted"]}},
                            "bar": {"color": gcolor, "thickness": 0.55},
                            "bgcolor": "rgba(0,0,0,0)",
                            "borderwidth": 0,
                        },
                        number={"font": {"size": 17, "color": pal["text"]}, "valueformat": ".1f"},
                    )
                )
            else:
                prev_val = prev_c.get(key, 0)
                fig_mini = go.Figure(
                    go.Indicator(
                        mode="number+delta",
                        value=val,
                        title={"text": label, "font": {"size": 11, "color": pal["muted"]}},
                        number={"font": {"size": 17, "color": pal["text"]}, "valueformat": ".1f"},
                        delta={
                            "reference": prev_val if pd.notna(prev_val) else 0,
                            "valueformat": ".1f",
                            "font": {"size": 11},
                        },
                    )
                )
            fig_mini.update_layout(
                height=150,
                margin=dict(l=8, r=8, t=34, b=6),
                font=dict(family=FONT_STACK, color=pal["text"], size=11),
                paper_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(style_plotly(fig_mini, mode), width="stretch", theme="streamlit")

    import similar

    similar.render(df_all, lang, default_country=sel_country, theme_mode=mode)
