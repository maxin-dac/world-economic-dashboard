"""Resilience module: shock magnitude & recovery speed (2008 / 2020).
Self-contained: own labels + own math, rendered via Streamlit.
Real GDP/capita index compounded from annual real growth (price-base agnostic).

Redesigned for a general audience: quadrant-annotated scatter, plain wording."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from translations import t
from core.constants import INCOME_ORDER as CORE_INCOME_ORDER, REGION_COLORS
from core.theme import html_table, style_plotly
from views.common import metric_card, render_metric_row

L = {
    "en": {
        "title": "Resilience to economic shocks",
        "tip": ("Real GDP per capita index (compounded from annual real growth). "
                "Drop = % change at the shock year. Recovery = years to return to the pre-shock peak."),
        "kpi_drop09": "Median drop (2009)", "kpi_drop20": "Median drop (2020)",
        "kpi_rec": "Recovered by 2024 (2020 shock)",
        "kpi_drop09_tip": "Median year-on-year change of the real GDP/capita index at the 2009 shock, across all countries. Closer to 0 (or positive) = milder average shock.",
        "kpi_drop20_tip": "Median year-on-year change of the real GDP/capita index at the 2020 shock, across all countries. Closer to 0 (or positive) = milder average shock.",
        "kpi_rec_tip": "Share of countries whose real GDP/capita index returned to or exceeded its 2019 peak by 2024.",
        "scatter": "Who recovered fastest from the 2020 shock?",
        "x": "GDP drop 2020 (%)", "y": "Years to recover",
        "rank": "Resilience ranking", "score": "Resilience score",
        "top": "Most resilient", "bottom": "Least resilient",
        "traj": "Country trajectory", "select": "Country",
        "not_rec": "not recovered by 2024", "country_col": "Country",
        "d09": "Drop 2009 (%)", "r09": "Recovery 2008 (yrs)",
        "d20": "Drop 2020 (%)", "r20": "Recovery 2019 (yrs)",
        "q_tl": "Mild shock,<br>quick recovery",
        "q_tr": "Hard hit,<br>quick recovery",
        "q_bl": "Mild shock,<br>slow recovery",
        "q_br": "Hard hit,<br>slow recovery",
        "median_drop": "median drop", "median_rec": "median recovery time",
        "cap_not_rec": "Not recovered by 2024",
        "baseline": "Pre-shock peak = 100",
        "grp_title": "Resilience by income group or region",
        "grp_by": "Group by",
        "grp_income": "Income group",
        "grp_region": "Region",
        "grp_drop20": "Median 2020 GDP drop (%)",
        "grp_rec_rate": "Recovered by 2024 (%)",
    },
    "fr": {
        "title": "Résilience aux chocs économiques",
        "tip": ("Indice de PIB réel par habitant (composé depuis la croissance réelle annuelle). "
                "Chute = % de variation l'année du choc. Récupération = années pour revenir au pic d'avant-choc."),
        "kpi_drop09": "Chute médiane (2009)", "kpi_drop20": "Chute médiane (2020)",
        "kpi_rec": "Rétabli d'ici 2024 (choc 2020)",
        "kpi_drop09_tip": "Variation médiane (d'une année sur l'autre) de l'indice de PIB réel/hab. lors du choc 2009, tous pays confondus. Proche de 0 (ou positif) = choc moyen plus faible.",
        "kpi_drop20_tip": "Variation médiane (d'une année sur l'autre) de l'indice de PIB réel/hab. lors du choc 2020, tous pays confondus. Proche de 0 (ou positif) = choc moyen plus faible.",
        "kpi_rec_tip": "Part des pays dont l'indice de PIB réel/hab. est revenu au pic de 2019 (ou au-dessus) d'ici 2024.",
        "scatter": "Qui s'est le mieux relevé du choc de 2020 ?",
        "x": "Chute PIB 2020 (%)", "y": "Années pour récupérer",
        "rank": "Classement de résilience", "score": "Score de résilience",
        "top": "Les plus résilients", "bottom": "Les moins résilients",
        "traj": "Trajectoire du pays", "select": "Pays",
        "not_rec": "non rétabli en 2024", "country_col": "Pays",
        "d09": "Chute 2009 (%)", "r09": "Récup. 2008 (ans)",
        "d20": "Chute 2020 (%)", "r20": "Récup. 2019 (ans)",
        "q_tl": "Choc modéré,<br>rebond rapide",
        "q_tr": "Fortement touché,<br>rebond rapide",
        "q_bl": "Choc modéré,<br>rebond lent",
        "q_br": "Fortement touché,<br>rebond lent",
        "median_drop": "chute médiane", "median_rec": "temps de récupération médian",
        "cap_not_rec": "Non rétabli en 2024",
        "baseline": "Pic d'avant-choc = 100",
        "grp_title": "Résilience par groupe de revenu ou par région",
        "grp_by": "Grouper par",
        "grp_income": "Groupe de revenu",
        "grp_region": "Région",
        "grp_drop20": "Chute médiane du PIB en 2020 (%)",
        "grp_rec_rate": "Taux de rétablissement en 2024 (%)",
    },
}
INCOME_COLORS = {"High income": "#059669", "Upper middle income": "#2563eb",
                 "Lower middle income": "#e8871e", "Low income": "#dc2626"}
NOT_RECOVERED_CAP = 5.0


def _t(lang, k):
    return L[lang][k]


def _real_index(series):
    idx = {}
    base = None
    for year, growth in series.items():
        if pd.isna(growth):
            continue
        base = 100.0 if base is None else base * (1 + growth / 100.0)
        idx[int(year)] = base
    return idx


def _shock(idx, peak):
    if peak not in idx or peak + 1 not in idx:
        return None, None
    p = idx[peak]
    drop = (idx[peak + 1] - p) / p * 100
    rec = next((y - peak for y in sorted(idx) if y > peak and idx[y] >= p), None)
    return drop, rec


@st.cache_data(show_spinner=False)
def compute_resilience(df_all):
    rows = []
    for country, group in df_all.groupby("country"):
        sub = group.set_index("year")["gdp_growth_pct"]
        idx = _real_index(sub.to_dict())
        d09, r09 = _shock(idx, 2008)
        d20, r20 = _shock(idx, 2019)
        meta = group.iloc[0]
        rows.append({"country": country, "iso3": meta.get("iso3"), "region": meta.get("region"),
                     "income_group": meta.get("income_group"),
                     "drop_2009": d09, "rec_2009": r09, "drop_2020": d20, "rec_2020": r20, "_idx": idx})
    df = pd.DataFrame(rows).dropna(subset=["drop_2020"])
    if df.empty:
        return df
    d = df["drop_2020"]
    sd = (d - d.min()) / (d.max() - d.min() + 1e-9)
    rec = df["rec_2020"].fillna(df["rec_2020"].max() + 1 if df["rec_2020"].notna().any() else 5)
    sr = 1 - (rec - rec.min()) / (rec.max() - rec.min() + 1e-9)
    df["score"] = (100 * (0.5 * sd + 0.5 * sr)).round(1)
    return df


TIER_RGB = {"high": (5, 150, 105), "mid": (217, 119, 6), "low": (220, 38, 38)}


def _tier(score):
    if pd.isna(score):
        return "mid"
    return "high" if score >= 60 else ("low" if score < 40 else "mid")


def render(df_all, lang, theme_mode="dark", countries=None):
    st.divider()
    st.markdown(f'<div class="section-head"><span class="sh-num">04</span><span class="sh-title">{_t(lang, "title")}</span></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="indicator-banner">{_t(lang, "tip")}</div>', unsafe_allow_html=True)

    df = compute_resilience(df_all)
    if countries is not None:
        df = df[df["country"].isin(countries)].copy()
    df["_cname"] = df["country"].map(lambda n: t(n, lang))
    if df.empty:
        st.info("-")
        return

    kpis = [
        metric_card(_t(lang, "kpi_drop09"), f"{df['drop_2009'].median():.1f}%",
                    help_text=_t(lang, "kpi_drop09_tip"), min_h=132),
        metric_card(_t(lang, "kpi_drop20"), f"{df['drop_2020'].median():.1f}%",
                    help_text=_t(lang, "kpi_drop20_tip"), min_h=132),
        metric_card(_t(lang, "kpi_rec"), f"{df['rec_2020'].notna().mean() * 100:.0f}%",
                    help_text=_t(lang, "kpi_rec_tip"), min_h=132),
    ]
    render_metric_row(kpis)

    
    med_x = df["drop_2020"].median()
    med_y = df["rec_2020"].fillna(NOT_RECOVERED_CAP).median()
    fig = go.Figure()
    for inc in ["High income", "Upper middle income", "Lower middle income", "Low income"]:
        grp = df[df["income_group"] == inc]
        if grp.empty:
            continue
        y_vals = grp["rec_2020"].fillna(NOT_RECOVERED_CAP)
        fig.add_trace(go.Scatter(
            x=grp["drop_2020"], y=y_vals, mode="markers", name=t(inc, lang),
            marker=dict(size=10, color=INCOME_COLORS.get(inc, "#64748b"), opacity=.85),
            customdata=grp["rec_2020"].isna().map({True: _t(lang, "cap_not_rec"), False: ""}),
            text=grp["_cname"],
            hovertemplate="<b>%{text}</b><br>" + _t(lang, "x") + ": %{x:.1f}%<br>"
                          + _t(lang, "y") + ": %{y:.0f} %{customdata}<extra></extra>"))
    fig.add_vline(x=med_x, line_dash="dash", line_color="#94a3b8")
    fig.add_hline(y=med_y, line_dash="dash", line_color="#94a3b8")
    annotations = [
        dict(x=0.02, y=0.02, text=_t(lang, "q_tl"), ax="left", ay="top", bg="rgba(5,150,105,0.18)", tc="rgb(5,150,105)"),
        dict(x=0.98, y=0.02, text=_t(lang, "q_tr"), ax="right", ay="top", bg="rgba(217,119,6,0.15)", tc="rgb(217,119,6)"),
        dict(x=0.02, y=0.98, text=_t(lang, "q_bl"), ax="left", ay="bottom", bg="rgba(217,119,6,0.15)", tc="rgb(217,119,6)"),
        dict(x=0.98, y=0.98, text=_t(lang, "q_br"), ax="right", ay="bottom", bg="rgba(220,38,38,0.18)", tc="rgb(220,38,38)"),
    ]
    for a in annotations:
        fig.add_annotation(xref="paper", yref="paper", x=a["x"], y=a["y"],
                           text=f"<b>{a['text']}</b>", showarrow=False,
                           xanchor=a["ax"], yanchor=a["ay"],
                           font=dict(size=10, color=a["tc"]),
                           bgcolor=a["bg"], borderpad=4)
    fig.update_layout(title=_t(lang, "scatter"),
                      xaxis_title=_t(lang, "x"), yaxis_title=_t(lang, "y"), height=430,
                      margin=dict(t=50, b=20, l=10, r=10), legend=dict(orientation="h", y=-.18))
    st.plotly_chart(style_plotly(fig, theme_mode), width="stretch", theme="streamlit")

    st.markdown(f"**{_t(lang, 'rank')}**")
    cols = ["_cname", "drop_2009", "rec_2009", "drop_2020", "rec_2020", "score"]
    disp = df.sort_values("score", ascending=False)[cols].rename(columns={
        "_cname": _t(lang, "country_col"), "drop_2009": _t(lang, "d09"), "rec_2009": _t(lang, "r09"),
        "drop_2020": _t(lang, "d20"), "rec_2020": _t(lang, "r20"), "score": _t(lang, "score")})
    disp = disp.round(1)
    score_col = _t(lang, "score")
    country_lbl = _t(lang, "country_col")
    disp_fmt = disp.copy()
    for c in disp.columns:
        if c != country_lbl:
            disp_fmt[c] = disp[c].map(lambda v: "-" if pd.isna(v) else f"{v:.1f}")
    
    col_tier_rows = []
    for _, r in disp.iterrows():
        val = pd.to_numeric(r[score_col], errors="coerce")
        rr, gg, bb = TIER_RGB[_tier(val)]
        col_tier_rows.append((rr, gg, bb))
    cell_styles = {}
    for c in disp_fmt.columns:
        styles = []
        for (rr, gg, bb) in col_tier_rows:
            if c == score_col:
                styles.append(f"background-color: rgba({rr},{gg},{bb},0.20); font-weight: 700; color: rgb({rr},{gg},{bb})")
            else:
                styles.append(f"background-color: rgba({rr},{gg},{bb},0.07)")
        cell_styles[c] = styles
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"**{_t(lang, 'top')}**")
        html_table(disp_fmt.head(10).reset_index(drop=True), cell_styles={
            k: v[:10] for k, v in cell_styles.items()}, max_height=460)
    with c2:
        st.markdown(f"**{_t(lang, 'bottom')}**")
        html_table(disp_fmt.tail(10).reset_index(drop=True), cell_styles={
            k: v[-10:] for k, v in cell_styles.items()}, max_height=460)

    st.markdown(f"**{_t(lang, 'grp_title')}**")
    grp_col = (
        st.segmented_control(
            _t(lang, "grp_by"),
            ["income_group", "region"],
            format_func=lambda x: _t(lang, "grp_income" if x == "income_group" else "grp_region"),
            default="income_group",
            key="resil_group_by",
        )
        or "income_group"
    )
    if grp_col in df.columns:
        grp_stats = (
            df.dropna(subset=[grp_col])
            .assign(_rec=lambda d_: d_["rec_2020"].notna().astype(float) * 100.0)
            .groupby(grp_col, observed=True)
            .agg(drop_med=("drop_2020", "median"), rec_pct=("_rec", "mean"), n=("country", "count"))
            .reset_index()
        )
        if not grp_stats.empty:
            if grp_col == "income_group":
                order_map = {ig: i for i, ig in enumerate(CORE_INCOME_ORDER)}
                grp_stats["_o"] = grp_stats[grp_col].astype(str).map(order_map).fillna(99)
                grp_stats = grp_stats.sort_values("_o", ascending=False).drop(columns="_o")
                grp_colors = [INCOME_COLORS.get(str(v), "#3b82f6") for v in grp_stats[grp_col]]
            else:
                grp_stats = grp_stats.sort_values("rec_pct", ascending=True)
                grp_colors = [REGION_COLORS.get(str(v), "#3b82f6") for v in grp_stats[grp_col]]

            grp_labels = [t(str(v), lang) for v in grp_stats[grp_col]]
            g1, g2 = st.columns(2)
            with g1:
                lo_d = float(min(0.0, grp_stats["drop_med"].min()))
                hi_d = float(max(0.0, grp_stats["drop_med"].max()))
                span_d = max(hi_d - lo_d, 1.0)
                fig_d = go.Figure(
                    go.Bar(
                        x=grp_stats["drop_med"],
                        y=grp_labels,
                        orientation="h",
                        marker=dict(color=grp_colors),
                        text=[f"{v:.1f}%" for v in grp_stats["drop_med"]],
                        textposition="outside",
                        textfont=dict(size=11),
                        customdata=grp_stats["n"],
                        hovertemplate="<b>%{y}</b><br>%{x:.1f}% (n=%{customdata})<extra></extra>",
                    )
                )
                fig_d.update_layout(
                    title=dict(text=_t(lang, "grp_drop20"), font=dict(size=13)),
                    showlegend=False,
                    height=320,
                    margin=dict(t=45, b=20, l=10, r=45),
                    xaxis=dict(
                        range=[lo_d - 0.22 * span_d, hi_d + 0.18 * span_d],
                        ticksuffix="%",
                        zeroline=True,
                        zerolinewidth=1.5,
                    ),
                )
                st.plotly_chart(style_plotly(fig_d, theme_mode), width="stretch", theme="streamlit")
            with g2:
                fig_r = go.Figure(
                    go.Bar(
                        x=grp_stats["rec_pct"],
                        y=grp_labels,
                        orientation="h",
                        marker=dict(color=grp_colors),
                        text=[f"{v:.0f}%" for v in grp_stats["rec_pct"]],
                        textposition="outside",
                        textfont=dict(size=11),
                        customdata=grp_stats["n"],
                        hovertemplate="<b>%{y}</b><br>%{x:.0f}% (n=%{customdata})<extra></extra>",
                    )
                )
                fig_r.update_layout(
                    title=dict(text=_t(lang, "grp_rec_rate"), font=dict(size=13)),
                    showlegend=False,
                    height=320,
                    margin=dict(t=45, b=20, l=10, r=45),
                    xaxis=dict(range=[0, 115], ticksuffix="%"),
                )
                st.plotly_chart(style_plotly(fig_r, theme_mode), width="stretch", theme="streamlit")
