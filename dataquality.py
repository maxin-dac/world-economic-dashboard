"""Data quality and coverage section for the data explorer page."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core.icons import info_banner
from core.theme import block_title, html_table, palette, style_plotly
from translations import t as tr
from views.common import section_head

META = {
    "iso3", "country", "region", "income_group", "capital", "latitude",
    "longitude", "year", "gdp_total_bn", "population_mn",
}

L = {
    "en": {
        "title": "Data Quality & Coverage",
        "tip": "Transparency layer: how complete and fresh the dataset is, and which values are statistical anomalies.",
        "cov_title": "Coverage per indicator (2000-2024)",
        "fresh_title": "Freshness: indicators not at the latest year",
        "fresh_ok": "All indicators are up to date.",
        "anom_title": "Statistical anomalies (robust z-score > 4, latest year)",
        "anom_none": "No anomaly detected for the latest year.",
        "null_title": "Missing-value rate per year (all indicators)",
        "country": "Country",
        "indicator": "Indicator",
        "value": "Value",
        "z": "Robust z-score",
        "coverage": "Coverage (%)",
        "latest": "Latest year",
    },
    "fr": {
        "title": "Qualité & couverture des données",
        "tip": "Couche de transparence : complétude et fraîcheur du jeu de données, et valeurs statistiquement anormales.",
        "cov_title": "Couverture par indicateur (2000-2024)",
        "fresh_title": "Fraîcheur : indicateurs non à jour",
        "fresh_ok": "Tous les indicateurs sont à jour.",
        "anom_title": "Anomalies statistiques (z-score robuste > 4, dernière année)",
        "anom_none": "Aucune anomalie détectée pour la dernière année.",
        "null_title": "Taux de valeurs manquantes par année (tous indicateurs)",
        "country": "Pays",
        "indicator": "Indicateur",
        "value": "Valeur",
        "z": "Z-score robuste",
        "coverage": "Couverture (%)",
        "latest": "Dernière année",
    },
}


def _inds(df):
    return [c for c in df.columns if c not in META and pd.api.types.is_numeric_dtype(df[c])]


def _robust_z(s):
    med = s.median()
    mad = (s - med).abs().median()
    if mad == 0 or pd.isna(mad):
        return pd.Series(0.0, index=s.index)
    return (s - med) / (1.4826 * mad)


def render(df_all, lang, theme_mode="light"):
    pal = palette(theme_mode)
    lbl = lambda k: L[lang][k]
    section_head("02", lbl("title"), lang, raw=True)
    st.markdown(info_banner(lbl("tip")), unsafe_allow_html=True)

    inds = _inds(df_all)
    latest = int(df_all["year"].max())
    cov = (df_all[inds].notna().mean() * 100).sort_values(ascending=False)
    fresh = pd.Series({
        c: int(df_all[df_all[c].notna()]["year"].max())
        for c in inds
        if df_all[c].notna().any()
    })

    dl = df_all[df_all["year"] == latest]
    rows = []
    for c in [x for x in inds if x not in ("exchange_rate", "cpi_index_raw")]:
        z = _robust_z(dl[c].dropna())
        for i in z[z.abs() > 4].index:
            rows.append({
                "country": tr(dl.loc[i, "country"], lang),
                "indicator": c,
                "value": round(float(dl.loc[i, c]), 2),
                "z": round(float(z.loc[i]), 1),
            })
    anom = pd.DataFrame(rows)

    block_title(lbl("cov_title"))
    bar_colors = [
        pal["good"] if v >= 90 else pal["warning"] if v >= 70 else pal["bad"]
        for v in cov.values
    ]
    fig = go.Figure(go.Bar(x=cov.values, y=cov.index, orientation="h", marker_color=bar_colors))
    fig.update_layout(
        xaxis_range=[0, 100],
        xaxis_title=lbl("coverage"),
        yaxis=dict(autorange="reversed"),
        height=max(500, len(cov) * 16),
        margin=dict(t=20, b=20, l=10, r=10),
    )
    fig.update_yaxes(tickfont=dict(size=9))
    st.plotly_chart(style_plotly(fig, theme_mode), width="stretch", theme="streamlit")

    block_title(lbl("null_title"))
    yearly = df_all[inds].isna().groupby(df_all["year"]).mean().mean(axis=1) * 100
    fig2 = go.Figure(
        go.Scatter(
            x=yearly.index,
            y=yearly.values,
            mode="lines+markers",
            line=dict(color=pal["accent"], width=2),
            marker=dict(size=5),
        )
    )
    fig2.update_layout(yaxis_title="%", height=320, margin=dict(t=30, b=20, l=10, r=10))
    st.plotly_chart(style_plotly(fig2, theme_mode), width="stretch", theme="streamlit")

    block_title(lbl("fresh_title"))
    old = fresh[fresh < latest].sort_values()
    if old.empty:
        st.success(lbl("fresh_ok"))
    else:
        fd = old.reset_index()
        fd.columns = [lbl("indicator"), lbl("latest")]
        fd[lbl("latest")] = fd[lbl("latest")].map(lambda v: str(int(v)))
        html_table(fd, max_height=380)

    block_title(lbl("anom_title"))
    if anom.empty:
        st.info(lbl("anom_none"))
    else:
        ad = anom.sort_values("z", key=abs, ascending=False).head(30)
        ad = ad.rename(columns={
            "country": lbl("country"),
            "indicator": lbl("indicator"),
            "value": lbl("value"),
            "z": lbl("z"),
        })
        z_col, v_col = lbl("z"), lbl("value")
        disp = ad.copy()
        disp[v_col] = disp[v_col].map(lambda v: f"{v:,.2f}")
        disp[z_col] = disp[z_col].map(lambda v: f"{v:+.1f}")
        html_table(
            disp,
            cell_styles={z_col: [f"color: {pal['bad']}; font-weight: 650;"] * len(disp)},
            max_height=420,
        )
