"""Shared helpers for page layout, filters, metrics and labels."""

import html as _html

import numpy as np
import pandas as pd
import streamlit as st

from core.constants import (
    INDICATOR_TO_PILLAR,
    INVERSE_INDICATORS,
    PESTEL_INDICATORS,
    PESTEL_LABEL_KEYS,
    PESTEL_PILLAR_ORDER,
)
from core.data import load_data
from core.icons import svg
from core.indicators import indicator_info
from translations import TRANSLATIONS, t


def get_theme_mode() -> str:
    return st.session_state.get("theme_mode", "light")


ISO3_TO_FR = {
    "AFG": "Afghanistan", "ALB": "Albanie", "DZA": "Algérie", "ASM": "Samoa américaines", "AND": "Andorre", "AGO": "Angola", "AIA": "Anguilla", "ATG": "Antigua-et-Barbuda", "ARG": "Argentine", "ARM": "Arménie", "ABW": "Aruba", "AUS": "Australie", "AUT": "Autriche", "AZE": "Azerbaïdjan", "BHS": "Bahamas", "BHR": "Bahreïn", "BGD": "Bangladesh", "BRB": "Barbade", "BLR": "Bélarus", "BEL": "Belgique", "BLZ": "Belize", "BEN": "Bénin", "BMU": "Bermudes", "BTN": "Bhoutan", "BOL": "Bolivie", "BIH": "Bosnie-Herzégovine", "BWA": "Botswana", "BRA": "Brésil", "VGB": "Îles Vierges britanniques", "BRN": "Brunéi Darussalam", "BGR": "Bulgarie", "BFA": "Burkina Faso", "BDI": "Burundi", "CPV": "Cabo Verde", "KHM": "Cambodge", "CMR": "Cameroun", "CAN": "Canada", "CYM": "Îles Caïmans", "CAF": "République centrafricaine", "TCD": "Tchad", "CHL": "Chili", "CHI": "Îles Anglo-Normandes", "CHN": "Chine", "COL": "Colombie", "COM": "Comores", "COD": "Congo (Rép. dém.)", "COG": "Congo (Rép.)", "CRI": "Costa Rica", "CIV": "Côte d'Ivoire", "HRV": "Croatie", "CUB": "Cuba", "CUW": "Curaçao", "CYP": "Chypre", "CZE": "Tchéquie", "DNK": "Danemark", "DJI": "Djibouti", "DMA": "Dominique", "DOM": "République dominicaine", "ECU": "Équateur", "EGY": "Égypte", "SLV": "El Salvador", "GNQ": "Guinée équatoriale", "ERI": "Érythrée", "EST": "Estonie", "SWZ": "Eswatini", "ETH": "Éthiopie", "FRO": "Îles Féroé", "FJI": "Fidji", "FIN": "Finlande", "FRA": "France", "GUF": "Guyane", "PYF": "Polynésie française", "GAB": "Gabon", "GMB": "Gambie", "GEO": "Géorgie", "DEU": "Allemagne", "GHA": "Ghana", "GRC": "Grèce", "GRL": "Groenland", "GRD": "Grenade", "GUM": "Guam", "GTM": "Guatemala", "GIN": "Guinée", "GNB": "Guinée-Bissau", "GUY": "Guyana", "HTI": "Haïti", "HND": "Honduras", "HKG": "Hong Kong", "HUN": "Hongrie", "ISL": "Islande", "IND": "Inde", "IDN": "Indonésie", "IRN": "Iran", "IRQ": "Iraq", "IRL": "Irlande", "IMN": "Île de Man", "ISR": "Israël", "ITA": "Italie", "JAM": "Jamaïque", "JPN": "Japon", "JOR": "Jordanie", "KAZ": "Kazakhstan", "KEN": "Kenya", "KIR": "Kiribati", "PRK": "Corée du Nord", "KOR": "Corée du Sud", "XKX": "Kosovo", "KSV": "Kosovo", "KWT": "Koweït", "KGZ": "Kirghizistan", "LAO": "Laos", "LVA": "Lettonie", "LBN": "Liban", "LSO": "Lesotho", "LBR": "Libéria", "LBY": "Libye", "LIE": "Liechtenstein", "LTU": "Lituanie", "LUX": "Luxembourg", "MAC": "Macao", "MDG": "Madagascar", "MWI": "Malawi", "MYS": "Malaisie", "MDV": "Maldives", "MLI": "Mali", "MLT": "Malte", "MHL": "Îles Marshall", "MRT": "Mauritanie", "MUS": "Maurice", "MEX": "Mexique", "FSM": "Micronésie", "MDA": "Moldavie", "MCO": "Monaco", "MNG": "Mongolie", "MNE": "Monténégro", "MAR": "Maroc", "MOZ": "Mozambique", "MMR": "Myanmar", "NAM": "Namibie", "NRU": "Nauru", "NPL": "Népal", "NLD": "Pays-Bas", "NCL": "Nouvelle-Calédonie", "NZL": "Nouvelle-Zélande", "NIC": "Nicaragua", "NER": "Niger", "NGA": "Nigéria", "MKD": "Macédoine du Nord", "MNP": "Îles Mariannes du Nord", "NOR": "Norvège", "OMN": "Oman", "PAK": "Pakistan", "PLW": "Palaos", "PSE": "Palestine", "PAN": "Panama", "PNG": "Papouasie-Nouvelle-Guinée", "PRY": "Paraguay", "PER": "Pérou", "PHL": "Philippines", "POL": "Pologne", "PRT": "Portugal", "PRI": "Porto Rico", "QAT": "Qatar", "ROU": "Roumanie", "RUS": "Russie", "RWA": "Rwanda", "WSM": "Samoa", "SMR": "Saint-Marin", "STP": "Sao Tomé-et-Principe", "SAU": "Arabie saoudite", "SEN": "Sénégal", "SRB": "Serbie", "SYC": "Seychelles", "SLE": "Sierra Leone", "SGP": "Singapour", "SXM": "Saint-Martin (partie néerlandaise)", "SVK": "Slovaquie", "SVN": "Slovénie", "SLB": "Îles Salomon", "SOM": "Somalie", "ZAF": "Afrique du Sud", "SSD": "Soudan du Sud", "ESP": "Espagne", "LKA": "Sri Lanka", "KNA": "Saint-Kitts-et-Nevis", "LCA": "Sainte-Lucie", "MAF": "Saint-Martin (partie française)", "VCT": "Saint-Vincent-et-les-Grenadines", "SDN": "Soudan", "SUR": "Suriname", "SWE": "Suède", "CHE": "Suisse", "SYR": "Syrie", "TWN": "Taïwan", "TJK": "Tadjikistan", "TZA": "Tanzanie", "THA": "Thaïlande", "TLS": "Timor oriental", "TGO": "Togo", "TON": "Tonga", "TTO": "Trinité-et-Tobago", "TUN": "Tunisie", "TUR": "Türkiye", "TKM": "Turkménistan", "TCA": "Îles Turques-et-Caïques", "TUV": "Tuvalu", "UGA": "Ouganda", "UKR": "Ukraine", "ARE": "Émirats arabes unis", "GBR": "Royaume-Uni", "USA": "États-Unis", "URY": "Uruguay", "UZB": "Ouzbékistan", "VUT": "Vanuatu", "VEN": "Venezuela", "VNM": "Viet Nam", "VIR": "Îles Vierges américaines", "PSS": "Cisjordanie et Gaza", "YEM": "Yémen", "ZMB": "Zambie", "ZWE": "Zimbabwe",
}


def cname(name, lang):
    """Localized country name (French mapping by ISO3, English passthrough)."""
    if lang != "fr":
        return name
    df_all = load_data()
    iso3 = df_all.loc[df_all["country"] == name, "iso3"].iloc[0] if name in df_all["country"].values else None
    if iso3 and iso3 in ISO3_TO_FR:
        return ISO3_TO_FR[iso3]
    return name


def _en_label(key: str) -> str:
    return TRANSLATIONS.get("en", {}).get(key, key.replace("_", " ").title())


def ind_label(key: str, current_lang: str, with_pillar: bool = False) -> str:
    label = t(key, current_lang)
    if label == key:
        label = key.replace("_", " ").title()
    if with_pillar:
        pillar = INDICATOR_TO_PILLAR.get(key)
        if pillar:
            return f"{t(PESTEL_LABEL_KEYS[pillar], current_lang)} - {label}"
    return label


def previous_year(years: list, current: int) -> int:
    earlier = [y for y in years if y < current]
    return max(earlier) if earlier else current


def safe_delta(current, previous):
    if pd.notna(current) and pd.notna(previous):
        return float(current) - float(previous)
    return None


def section_head(num, key, lang, *, raw: bool = False):
    title = key if raw else t(key, lang)
    st.markdown(
        f'<div class="section-head"><span class="sh-num">{num}</span>'
        f'<span class="sh-title">{_html.escape(str(title))}</span></div>',
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def get_pestel_scores(df_target: pd.DataFrame, df_world: pd.DataFrame, year: int) -> dict:
    world_year = df_world[df_world["year"] == year]
    target_year = df_target[df_target["year"] == year]
    scores = {}
    for pillar in PESTEL_PILLAR_ORDER:
        norms = []
        for ind in PESTEL_INDICATORS[pillar]:
            if ind not in target_year.columns or ind not in world_year.columns:
                continue
            value = target_year[ind].median(skipna=True)
            w_min = world_year[ind].min(skipna=True)
            w_max = world_year[ind].max(skipna=True)
            if pd.isna(value) or pd.isna(w_min) or pd.isna(w_max) or w_max <= w_min:
                continue
            norm = (value - w_min) / (w_max - w_min)
            if ind in INVERSE_INDICATORS:
                norm = 1.0 - norm
            norms.append(float(np.clip(norm, 0.0, 1.0)))
        scores[pillar] = round(100.0 * np.mean(norms), 1) if norms else 0.0
    return scores


def metric_card(label: str, value: str, *, delta_text: str = "", delta_good: bool | None = None,
                help_text: str = "", min_h: int = 124, text_value: bool = False) -> str:
    tip_lines = [f"<b>{_html.escape(label)}</b>"]
    if value:
        tip_lines.append(f'<span class="tip-value">{_html.escape(value)}</span>')
    if help_text:
        tip_lines.append(f'<span class="tip-desc">{_html.escape(help_text)}</span>')
    tip_html = "".join(f"<div>{line}</div>" for line in tip_lines)

    help_html = (
        f'<span class="kpi-help" tabindex="0" role="note" aria-label="{_html.escape(label)}">'
        f'{svg("help", 12)}<span class="kpi-tip">{tip_html}</span></span>'
    ) if help_text else ""

    delta_html = ""
    if delta_text:
        rising = delta_text.startswith(("+", "\u2191"))
        arrow = svg("arrow_up", 10) if rising else svg("arrow_down", 10)
        if delta_good is None:
            cls = "neutral"
        else:
            cls = "good" if delta_good else "bad"
        delta_html = (
            f'<div class="kpi-delta"><span class="kpi-delta-text {cls}">'
            f'{arrow}<span>{_html.escape(delta_text)}</span></span></div>'
        )

    value_cls = "kpi-value kpi-value--text" if text_value else "kpi-value"
    empty_delta = '<div class="kpi-delta kpi-delta--empty"></div>'
    return (
        f'<div class="kpi-card" style="min-height:{int(min_h)}px;">'
        f'<div class="kpi-top"><span class="kpi-label">{_html.escape(label)}</span>{help_html}</div>'
        f'<div class="{value_cls}">{_html.escape(value)}</div>'
        f'{delta_html or empty_delta}'
        f'</div>'
    )


def render_metric_row(cards_html: list[str], *, one_line: bool = False) -> None:
    cls = "kpi-row" if one_line else "kpi-grid"
    st.markdown(f'<div class="{cls}">{"".join(cards_html)}</div>', unsafe_allow_html=True)


def get_globals():
    df_all = load_data()
    indicator_keys = [
        ind
        for pillar in PESTEL_PILLAR_ORDER
        for ind in sorted(PESTEL_INDICATORS[pillar], key=_en_label)
        if ind in df_all.columns
    ]
    return {
        "df_all": df_all,
        "indicator_keys": indicator_keys,
        "all_regions": sorted(df_all["region"].dropna().unique()) if "region" in df_all.columns else [],
        "all_countries": sorted(df_all["country"].dropna().unique()),
        "all_years": sorted(df_all["year"].unique()),
    }


def render_page_header(title_key: str, desc_key: str, lang: str):
    st.markdown(
        f'<header class="page-head">'
        f'<h1 class="page-title">{_html.escape(t(title_key, lang))}</h1>'
        f'<p class="page-desc">{_html.escape(t(desc_key, lang))}</p>'
        f'</header>',
        unsafe_allow_html=True,
    )


def render_filter_panel(lang: str):
    g = get_globals()
    df_all = g["df_all"]
    all_years = [int(y) for y in g["all_years"]]
    first_year, last_year = all_years[0], all_years[-1]

    with st.container(border=True, key="global_filters"):
        f1, f2 = st.columns([1.55, 1], vertical_alignment="center")
        with f1:
            year_lo, year_hi = st.slider(
                t("period", lang),
                min_value=first_year,
                max_value=last_year,
                value=(first_year, last_year),
                step=1,
                key="f_years_range",
            )
        df = df_all[df_all["year"].between(int(year_lo), int(year_hi))].copy()
        sel_years = sorted(int(y) for y in df["year"].unique())
        if not sel_years:
            st.warning(t("no_data", lang))
            st.stop()
        latest_year = max(sel_years)
        prev_year = previous_year(sel_years, latest_year)
        summary_txt = t(
            "filter_summary",
            lang,
            n=df["country"].nunique(),
            y0=min(sel_years),
            y1=max(sel_years),
            ly=latest_year,
        )
        with f2:
            st.markdown(
                f'<div class="filter-summary">{_html.escape(summary_txt)}</div>',
                unsafe_allow_html=True,
            )

    return {
        "df": df,
        "df_all": df_all,
        "sel_years": sel_years,
        "latest_year": latest_year,
        "prev_year": prev_year,
        "df_latest": df[df["year"] == latest_year],
        "df_prev": df[df["year"] == prev_year],
        "lang": lang,
    }


def render_kpi_strip(ctx, *, one_line: bool = False):
    lang = ctx["lang"]
    df_latest, df_prev = ctx["df_latest"], ctx["df_prev"]
    latest_year, prev_year = ctx["latest_year"], ctx["prev_year"]

    def med(col):
        v = df_latest[col].median() if col in df_latest else None
        p = df_prev[col].median() if col in df_prev else None
        return v, safe_delta(v, p)

    specs = [
        ("gdp_per_capita", "${:,.0f}", "{:+,.0f}", False),
        ("inflation", "{:.1f}%", "{:+.1f} pp", True),
        ("debt_pct_gdp", "{:.1f}%", "{:+.1f} pp", True),
        ("unemployment_pct", "{:.1f}%", "{:+.1f} pp", True),
        ("life_expectancy", "{:.1f}", "{:+.1f}", False),
    ]
    cards = []
    for key, fmt, dfmt, inverse in specs:
        v, d = med(key)
        has_delta = d is not None and abs(d) > 1e-9
        delta_txt = dfmt.format(d) if has_delta else ""
        delta_good = None if not has_delta else ((d < 0) == inverse)
        help_txt = indicator_info(key, lang, "tip") or indicator_info(key, lang, "desc")
        cards.append(
            metric_card(
                ind_label(key, lang),
                fmt.format(v) if pd.notna(v) else "N/A",
                delta_text=delta_txt,
                delta_good=delta_good,
                help_text=help_txt,
            )
        )

    meta = t(
        "kpi_strip_meta",
        lang,
        n=df_latest["country"].nunique(),
        y=latest_year,
        py=prev_year,
    )
    st.markdown(
        f'<div class="kpi-strip-head"><span class="ksh-title">{_html.escape(t("kpi_strip_title", lang))}</span>'
        f'<span class="ksh-meta">{_html.escape(meta)}</span></div>',
        unsafe_allow_html=True,
    )
    render_metric_row(cards, one_line=one_line)
