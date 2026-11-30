"""Shared context for all dashboard pages.

Provides:
- ISO3_TO_FR / cname(): localized country names
- ind_label / svg_icon / section_head: display helpers
- metric_card(): uniform KPI card with hover tooltip (replaces st.metric)
- get_globals(): dataset + derived lists (cached load)
- render_filter_panel(): global data filters rendered at the top of every page
- render_kpi_strip(): headline metrics (World Map page)
"""
import html as _html

import numpy as np
import pandas as pd
import streamlit as st
from translations import t, TRANSLATIONS

from core.data import load_data
from core.icons import ICONS, esc, svg, span
from core.constants import (INCOME_ORDER, PESTEL_PILLAR_ORDER, PESTEL_LABEL_KEYS,
    PESTEL_INDICATORS, INDICATOR_TO_PILLAR, INVERSE_INDICATORS)

def get_theme_mode() -> str:
    """Active theme mode ('dark' | 'light'), driven by the sidebar toggle."""
    return st.session_state.get("theme_mode", "dark")


SVG_ICONS = ICONS


def svg_icon(name: str, size: int = 18) -> str:
    """Return SVG icon with custom size (kept for backward compatibility)."""
    return span(name, size)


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


def section_head(num, key, lang):
    st.markdown(f'<div class="section-head"><span class="sh-num">{num}</span><span class="sh-title">{t(key, lang)}</span></div>', unsafe_allow_html=True)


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
                help_text: str = "", min_h: int = 140, text_value: bool = False) -> str:
    """Uniform KPI card (same height across a row) with a hover/tap "?" tooltip.

    Replaces st.metric so that:
    - every card in a row shares the exact same height (min_h + flex layout),
    - long labels/values never hide behind truncation: the tooltip always
      carries the full label + value + explanation,
    - the "?" info affordance is available on ALL cards (like PIB par habitant).

    delta_good: True = favorable change (green pill), False = unfavorable (red),
    None = neutral (no pill color / hidden).
    """
    tip_lines = [f"<b>{_html.escape(label)}</b>"]
    if value:
        tip_lines.append(f'<span class="tip-value">{_html.escape(value)}</span>')
    if help_text:
        tip_lines.append(f'<span class="tip-desc">{_html.escape(help_text)}</span>')
    tip_html = "".join(f"<div>{ln}</div>" for ln in tip_lines)

    help_html = (f'<span class="kpi-help" tabindex="0" role="note" aria-label="{_html.escape(label)}">'
                 f'{svg("help", 12)}'
                 f'<span class="kpi-tip">{tip_html}</span></span>') if help_text else ""

    delta_html = ""
    if delta_text:
        direction = "up" if delta_text.startswith(("+", "\u2191")) else "down"
        if delta_good is None:
            cls = "neutral"
            arrow = svg("arrow_up", 11) if direction == "up" else svg("arrow_down", 11)
        else:
            cls = "good" if delta_good else "bad"
            arrow = svg("arrow_up", 11) if direction == "up" else svg("arrow_down", 11)
        delta_html = (f'<div class="kpi-delta"><span class="kpi-pill {cls}">'
                      f'{arrow}<span>{_html.escape(delta_text)}</span></span></div>')

    value_cls = "kpi-value kpi-value--text" if text_value else "kpi-value"
    empty_delta = '<div class="kpi-delta kpi-delta--empty"></div>'
    return (f'<div class="kpi-card" style="min-height:{min_h}px;">'
            f'<div class="kpi-top"><span class="kpi-label">{_html.escape(label)}</span>{help_html}</div>'
            f'<div class="{value_cls}">{_html.escape(value)}</div>'
            f'{delta_html or empty_delta}'
            f'</div>')


def render_metric_row(cards_html: list[str]) -> None:
    """Render metric_card() outputs inside equally-sized columns."""
    cols = st.columns(len(cards_html))
    for col, card in zip(cols, cards_html):
        with col:
            st.markdown(card, unsafe_allow_html=True)


def get_globals():
    """Dataset + derived convenience lists (cheap, load_data is cached)."""
    df_all = load_data()
    indicator_keys = [ind for pillar in PESTEL_PILLAR_ORDER
                      for ind in sorted(PESTEL_INDICATORS[pillar], key=_en_label)
                      if ind in df_all.columns]
    return {
        "df_all": df_all,
        "indicator_keys": indicator_keys,
        "all_regions": sorted(df_all["region"].dropna().unique()) if "region" in df_all.columns else [],
        "all_countries": sorted(df_all["country"].dropna().unique()),
        "all_years": sorted(df_all["year"].unique()),
    }


def render_page_header(title_key: str, desc_key: str, lang: str):
    """Page title + one-line description, on every page."""
    st.markdown(f'<h1 class="page-title">{t(title_key, lang)}</h1>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-desc">{t(desc_key, lang)}</div>', unsafe_allow_html=True)


def render_filter_panel(lang: str):
    """Global data filters (years / regions / income), rendered on every page.

    Returns the filtered dataframe plus the selection context.
    Years use a compact range slider; regions/income stay multiselects.
    """
    g = get_globals()
    all_years = g["all_years"]
    all_regions = g["all_regions"]

    with st.container(border=False):
        st.markdown(
            f'<div class="filter-panel-head"><span class="fp-icon">{svg_icon("filter", 15)}</span>'
            f'<span>{t("filter_panel_title", lang)}</span>'
            f'<span class="fp-hint">· {t("filter_panel_hint", lang)}</span></div>',
            unsafe_allow_html=True)
        f1, f2, f3 = st.columns([1, 1.4, 1.4])
        with f1:
            year_lo, year_hi = st.select_slider(
                t("years_label", lang), options=all_years,
                value=(all_years[0], all_years[-1]), key="f_years_range")
            sel_years = list(range(int(year_lo), int(year_hi) + 1))
        # Language-scoped widget keys: Streamlit's frontend keeps stale option
        # labels when only format_func changes, so the key must change with the
        # language. Selections are mirrored to a stable state slot to survive
        # language switches.
        with f2:
            prev_regions = st.session_state.get("f_regions_state", all_regions)
            sel_regions = st.multiselect(t("regions", lang), all_regions,
                                         default=prev_regions, key=f"f_regions_{lang}",
                                         format_func=lambda x: t(x, lang))
            st.session_state["f_regions_state"] = list(sel_regions)
        with f3:
            prev_income = st.session_state.get("f_income_state", INCOME_ORDER)
            sel_income = st.multiselect(t("income_levels", lang), INCOME_ORDER,
                                        default=prev_income, key=f"f_income_{lang}",
                                        format_func=lambda x: t(x, lang))
            st.session_state["f_income_state"] = list(sel_income)
    if not sel_regions or not sel_income:
        st.warning(t("no_data", lang))
        st.stop()

    df_all = g["df_all"]
    mask = (df_all["year"].isin(sel_years)
            & df_all["region"].isin(sel_regions)
            & df_all["income_group"].isin(sel_income))
    df = df_all[mask].copy()
    if df.empty:
        st.warning(t("no_data", lang))
        st.stop()

    latest_year = int(df["year"].max())
    prev_year = previous_year(sorted(sel_years), latest_year)
    summary_txt = t("filter_summary", lang, n=df["country"].nunique(),
                    y0=min(sel_years), y1=max(sel_years), ly=latest_year)
    st.markdown(f'<div class="filter-summary">{summary_txt}</div>', unsafe_allow_html=True)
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


def render_kpi_strip(ctx):
    """Headline metrics computed on the filtered selection (uniform cards)."""
    from core.indicators import indicator_info
    lang = ctx["lang"]
    df_latest, df_prev = ctx["df_latest"], ctx["df_prev"]

    def med(col):
        v = df_latest[col].median() if col in df_latest else None
        p = df_prev[col].median() if col in df_prev else None
        return v, safe_delta(v, p)

    specs = [
        ("gdp_per_capita", "${:,.0f}", "+{:,.0f}", False),
        ("inflation", "{:.1f}%", "+{:.1f} pp", True),
        ("debt_pct_gdp", "{:.1f}%", "+{:.1f} pp", True),
        ("unemployment_pct", "{:.1f}%", "+{:.1f} pp", True),
        ("life_expectancy", "{:.1f}", "+{:.1f}", False),
    ]
    cards = []
    for key, fmt, dfmt, inverse in specs:
        v, d = med(key)
        delta_txt = dfmt.format(d) if d is not None else ""
        delta_good = (None if d is None or d == 0 else (d < 0) == inverse)
        help_txt = indicator_info(key, lang, "tip") or indicator_info(key, lang, "desc")
        cards.append(metric_card(ind_label(key, lang), fmt.format(v) if pd.notna(v) else "N/A",
                                 delta_text=delta_txt, delta_good=delta_good, help_text=help_txt))
    render_metric_row(cards)
