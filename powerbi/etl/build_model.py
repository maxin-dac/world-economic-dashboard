"""
Power BI clean rebuild kit - star schema generator.
Reads the master dataset (world_economic.csv) and produces
a clean, enriched, validated star schema in model/ :

  Dim_Country, Dim_Time, Dim_Indicator, Dim_InvestmentWeights
  Fact_EconomicIndicators, Fact_Scores, Fact_Similarity,
  Fact_CountryPca, Fact_IndicatorCoverage
  Fact_Resilience, Fact_ResilienceIndex

Enrichments vs the legacy pipeline:
  - cleaned text (trimmed), bilingual labels (EN/FR) and country names
  - units, direction ("higher_is_better" / "lower_is_better"),
    descriptions (EN/FR), stable sort keys
  - similarity pre-computed with the exact methodology of the Streamlit app
    (PCA + k-means + standardized distance) for EVERY country
  - PESTEL pillar scores and investment score pre-computed (0-100)
  - per-year indicator coverage table for the data-quality page
  - shock resilience (2008 / 2020) pre-computed with the exact methodology of
    the Streamlit app: real GDP per capita index compounded from annual real
    growth (base 100 at the first year with data), drop % at the shock year,
    years to return to the pre-shock peak, resilience score (0-100)
  - referential integrity + duplicate-key validation, no silent failures

Usage:
  python etl/build_model.py                # default source: ../dashboard
  python etl/build_model.py --source PATH  # explicit dashboard folder

Output: model/*.csv (utf-8-sig, Excel-friendly) + model/_build_report.txt
"""
from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

# ---------------------------------------------------------------------------
# Configuration (mirrors the app's core constants - kept in sync manually)
# ---------------------------------------------------------------------------
PESTEL_PILLAR_ORDER = ["political", "economic", "social", "technological",
                       "environmental", "legal"]

PESTEL_INDICATORS = {
    "political": ["govt_effectiveness_index", "military_expenditure_pct_gdp",
                  "military_expenditure_pct_govt", "political_stability_index"],
    "economic": ["agriculture_pct", "cpi_index_raw", "current_account_pct_gdp",
                 "debt_pct_gdp", "exchange_rate", "exports_pct_gdp", "fdi_pct_gdp",
                 "gdp_growth_pct", "gdp_per_capita", "gdp_per_capita_ppp",
                 "gdp_total_bn", "gross_fixed_capital_formation_pct_gdp",
                 "imports_pct_gdp", "industry_pct", "inflation",
                 "remittances_pct_gdp", "reserves_months_imports", "services_pct",
                 "tax_revenue_pct_gdp", "trade_openness_pct_gdp"],
    "social": ["basic_sanitation_access_pct", "education_expenditure_pct_gdp",
               "fertility_rate", "gini_index", "health_expenditure_per_capita",
               "hdi", "labor_force_participation_pct", "life_expectancy",
               "literacy_rate", "population_mn", "primary_completion_rate_pct",
               "school_enrollment_secondary_pct", "under5_mortality_per_1000",
               "unemployment_pct", "urban_population_pct", "youth_unemployment_pct"],
    "technological": ["bank_account_ownership_pct", "fixed_broadband_per_100",
                      "high_tech_exports_pct", "internet_users_pct",
                      "mobile_subscriptions_per_100", "rd_expenditure_pct_gdp",
                      "researchers_per_million"],
    "environmental": ["cereal_yield_kg_per_ha", "electric_power_losses_pct",
                      "electricity_access_pct", "pm25_air_pollution"],
    "legal": ["control_of_corruption", "corruption_perception_index",
              "regulatory_quality", "rule_of_law_index",
              "transparency_corruption_score", "voice_accountability",
              "women_parliament_pct"],
}
INDICATOR_TO_PILLAR = {i: p for p, inds in PESTEL_INDICATORS.items() for i in inds}

INVERSE_INDICATORS = {"inflation", "cpi_index_raw", "debt_pct_gdp",
                      "imports_pct_gdp", "unemployment_pct", "youth_unemployment_pct",
                      "pm25_air_pollution", "military_expenditure_pct_gdp",
                      "military_expenditure_pct_govt", "gini_index",
                      "under5_mortality_per_1000", "fertility_rate",
                      "electric_power_losses_pct"}

INCOME_ORDER = ["High income", "Upper middle income",
                "Lower middle income", "Low income"]

REGION_FR = {
    "East Asia & Pacific": "Asie de l'Est et Pacifique",
    "Europe & Central Asia": "Europe et Asie centrale",
    "Latin America & Caribbean": "Amérique latine et Caraïbes",
    "Middle East, North Africa, Afghanistan & Pakistan":
        "Moyen-Orient, Afrique du Nord, Afghanistan et Pakistan",
    "North America": "Amérique du Nord",
    "South Asia": "Asie du Sud",
    "Sub-Saharan Africa": "Afrique subsaharienne",
}
INCOME_FR = {"High income": "Revenu élevé",
             "Upper middle income": "Revenu intermédiaire supérieur",
             "Lower middle income": "Revenu intermédiaire inférieur",
             "Low income": "Faible revenu"}
PILLAR_FR = {"political": "Politique", "economic": "Économique",
             "social": "Social", "technological": "Technologique",
             "environmental": "Environnemental", "legal": "Légal"}

UNITS = {
    "gdp_per_capita": "USD", "gdp_per_capita_ppp": "USD",
    "gdp_total_bn": "bn USD", "health_expenditure_per_capita": "USD",
    "inflation": "%", "gdp_growth_pct": "%", "debt_pct_gdp": "%",
    "tax_revenue_pct_gdp": "%", "exports_pct_gdp": "%", "imports_pct_gdp": "%",
    "fdi_pct_gdp": "%", "current_account_pct_gdp": "%", "remittances_pct_gdp": "%",
    "trade_openness_pct_gdp": "%", "gross_fixed_capital_formation_pct_gdp": "%",
    "agriculture_pct": "%", "industry_pct": "%", "services_pct": "%",
    "military_expenditure_pct_gdp": "%", "military_expenditure_pct_govt": "%",
    "unemployment_pct": "%", "youth_unemployment_pct": "%",
    "labor_force_participation_pct": "%", "urban_population_pct": "%",
    "basic_sanitation_access_pct": "%", "education_expenditure_pct_gdp": "%",
    "rd_expenditure_pct_gdp": "%", "high_tech_exports_pct": "%",
    "internet_users_pct": "%", "bank_account_ownership_pct": "%",
    "electricity_access_pct": "%", "electric_power_losses_pct": "%",
    "women_parliament_pct": "%", "primary_completion_rate_pct": "%",
    "school_enrollment_secondary_pct": "%", "literacy_rate": "%",
    "life_expectancy": "years", "fertility_rate": "children per woman",
    "under5_mortality_per_1000": "per 1,000",
    "mobile_subscriptions_per_100": "per 100", "fixed_broadband_per_100": "per 100",
    "researchers_per_million": "per million", "population_mn": "millions",
    "reserves_months_imports": "months", "cereal_yield_kg_per_ha": "kg/ha",
    "pm25_air_pollution": "ug/m3", "exchange_rate": "LCU per USD",
    "hdi": "index (0-1)", "gini_index": "index (0-100)",
    "cpi_index_raw": "index (2010=100)",
    "corruption_perception_index": "index (0-100)",
    "transparency_corruption_score": "index (0-100)",
    "govt_effectiveness_index": "index (-2.5 to 2.5)",
    "political_stability_index": "index (-2.5 to 2.5)",
    "rule_of_law_index": "index (-2.5 to 2.5)",
    "regulatory_quality": "index (-2.5 to 2.5)",
    "control_of_corruption": "index (-2.5 to 2.5)",
    "voice_accountability": "index (-2.5 to 2.5)",
}

DECIMALS = {  # display decimals for the data page
    "gdp_per_capita": 0, "gdp_per_capita_ppp": 0, "gdp_total_bn": 1,
    "population_mn": 2, "exchange_rate": 2, "hdi": 3, "cpi_index_raw": 1,
}
SIMILARITY_FEATURES = ["gdp_per_capita", "gdp_growth_pct", "inflation",
                       "debt_pct_gdp", "trade_openness_pct_gdp", "agriculture_pct",
                       "industry_pct", "services_pct", "life_expectancy", "hdi",
                       "internet_users_pct", "electricity_access_pct",
                       "urban_population_pct", "unemployment_pct"]
SIM_TOP_PEERS = 8
SIM_MIN_FEATURES = 10          # quality gate: at least 10 of 14 features
SIM_N_CLUSTERS = 4
INVESTMENT_WEIGHTS = [         # (indicator_id, weight) - documented in Dim_InvestmentWeights
    ("gdp_growth_pct", 0.20), ("political_stability_index", 0.20),
    ("control_of_corruption", 0.15), ("inflation", 0.15),
    ("debt_pct_gdp", 0.10), ("trade_openness_pct_gdp", 0.10),
    ("electricity_access_pct", 0.05), ("internet_users_pct", 0.05),
]
RED_FLAG_THRESHOLDS = [("inflation", ">", 10), ("debt_pct_gdp", ">", 70),
                       ("unemployment_pct", ">", 15),
                       ("current_account_pct_gdp", "<", -5)]
COUNTRY_FR_COMPLEMENT = {      # ISO3 absent from ISO3_TO_FR (views/common.py)
    "GIB": "Gibraltar",
}

# ---------------------------------------------------------------------------
# Bilingual metadata extracted from the Streamlit source (AST, no imports)
# ---------------------------------------------------------------------------
def _extract_dict_constant(path: Path, name: str) -> dict:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == name:
                    return ast.literal_eval(node.value)
    return {}


def load_bilingual_metadata(dashboard: Path) -> tuple[dict, dict, dict]:
    """Returns (labels_en, labels_fr, indicator_info)."""
    labels = _extract_dict_constant(dashboard / "translations.py", "TRANSLATIONS")
    labels_en = labels.get("en", {})
    labels_fr = labels.get("fr", {})
    info = _extract_dict_constant(dashboard / "core" / "indicators.py", "INDICATOR_INFO")
    return labels_en, labels_fr, info


# ---------------------------------------------------------------------------
# Dimension builders
# ---------------------------------------------------------------------------
def clean_text(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    for col in cols:
        if col in df.columns:
            df[col] = (df[col].astype("string").str.strip()
                       .replace({"nan": None, "": None}))
    return df


def build_dim_country(df: pd.DataFrame, iso3_to_fr: dict) -> pd.DataFrame:
    dim = df.drop_duplicates(subset=["iso3"]).copy()
    dim = clean_text(dim, ["country", "region", "income_group", "capital"])
    dim["region_fr"] = dim["region"].map(REGION_FR).fillna(dim["region"])
    dim["income_group_fr"] = dim["income_group"].map(INCOME_FR).fillna(dim["income_group"])
    dim["income_group_sort"] = dim["income_group"].map(
        {g: i + 1 for i, g in enumerate(INCOME_ORDER)}).astype("Int64")
    dim["country_fr"] = dim["iso3"].map(iso3_to_fr).fillna(dim["country"])
    n_fr = int((dim["country_fr"] != dim["country"]).sum())
    print(f"OK    Dim_Country country_fr: {n_fr}/{len(dim)} names differ from EN")
    out = dim[["iso3", "country", "country_fr", "region", "region_fr",
               "income_group", "income_group_fr", "income_group_sort",
               "latitude", "longitude", "capital"]].copy()
    out = out.sort_values("country").reset_index(drop=True)
    return out


def build_dim_time(df: pd.DataFrame) -> pd.DataFrame:
    years = sorted(int(y) for y in df["year"].dropna().unique())
    latest = max(years)
    dim = pd.DataFrame({"year": years})
    dim["decade"] = (dim["year"] // 10) * 10
    dim["year_label"] = dim["year"].astype(str)
    dim["is_latest"] = dim["year"] == latest
    return dim


def build_dim_indicator(df: pd.DataFrame, labels_en: dict, labels_fr: dict,
                        info: dict) -> pd.DataFrame:
    rows = []
    for pillar_order, pillar in enumerate(PESTEL_PILLAR_ORDER, start=1):
        for code in PESTEL_INDICATORS[pillar]:
            in_fact = code in df.columns
            desc = info.get(code, ("", "", "", ""))
            rows.append({
                "indicator_id": code,
                "pillar": pillar,
                "pillar_fr": PILLAR_FR[pillar],
                "pillar_sort": pillar_order,
                "label_en": labels_en.get(code, code.replace("_", " ")),
                "label_fr": labels_fr.get(code, code.replace("_", " ")),
                "unit": UNITS.get(code, ""),
                "direction": ("lower_is_better" if code in INVERSE_INDICATORS
                              else "higher_is_better"),
                "description_en": desc[0],
                "description_fr": desc[2],
                "decimals": DECIMALS.get(code, 1),
                "in_fact": in_fact,
            })
    dim = pd.DataFrame(rows)
    missing = dim.loc[~dim["in_fact"], "indicator_id"].tolist()
    if missing:
        print(f"WARN  {len(missing)} PESTEL indicators absent from the source CSV: "
              f"{', '.join(missing)}")
    return dim.sort_values(["pillar_sort", "label_en"]).reset_index(drop=True)


def build_dim_investment_weights(labels_en: dict) -> pd.DataFrame:
    rows = [{"indicator_id": ind, "weight": w,
             "rationale_en": {
                 "gdp_growth_pct": "Growth momentum",
                 "political_stability_index": "Stability of the business climate",
                 "control_of_corruption": "Institutional quality",
                 "inflation": "Macroeconomic discipline (lower is better)",
                 "debt_pct_gdp": "Fiscal headroom (lower is better)",
                 "trade_openness_pct_gdp": "Market openness",
                 "electricity_access_pct": "Basic infrastructure",
                 "internet_users_pct": "Digital readiness",
             }.get(ind, "")}
            for ind, w in INVESTMENT_WEIGHTS]
    dim = pd.DataFrame(rows)
    dim["label_en"] = dim["indicator_id"].map(labels_en).fillna(dim["indicator_id"])
    return dim


# ---------------------------------------------------------------------------
# Fact builders
# ---------------------------------------------------------------------------
def build_fact(df: pd.DataFrame, dim_indicator: pd.DataFrame) -> pd.DataFrame:
    codes = [c for c in dim_indicator.loc[dim_indicator["in_fact"], "indicator_id"]
             if c in df.columns]
    fact = df[["iso3", "year"] + codes].melt(
        id_vars=["iso3", "year"], var_name="indicator_id", value_name="value")
    fact = fact.replace([np.inf, -np.inf], np.nan).dropna(subset=["value"])
    fact["year"] = fact["year"].astype("int64")
    fact["value"] = fact["value"].astype("float64")
    fact = fact.sort_values(["iso3", "indicator_id", "year"]).reset_index(drop=True)
    dup = fact.duplicated(subset=["iso3", "year", "indicator_id"]).sum()
    if dup:
        raise ValueError(f"{dup} duplicate keys (iso3, year, indicator_id) in fact")
    return fact


def build_fact_scores(fact: pd.DataFrame, dim_indicator: pd.DataFrame) -> pd.DataFrame:
    """PESTEL pillar scores + investment score + red flags, per country.

    Method (consistent with the Streamlit app):
      - per indicator and year: min-max normalization across countries,
        inverted for "lower_is_better" indicators
      - pillar score = median of the normalized values of the pillar's
        indicators, each taken at the country's latest year WITH data
      - investment score = weighted mean of the 8 weighted indicators (0-100)
      - red flags = count of breached thresholds at the latest year with data
    """
    dir_map = dict(zip(dim_indicator["indicator_id"], dim_indicator["direction"]))
    pillar_of = dict(zip(dim_indicator["indicator_id"], dim_indicator["pillar"]))
    codes = [c for c in dir_map if c in fact["indicator_id"].unique()]

    # normalized value per (iso3, indicator_id, year)
    norm = fact.copy()
    norm["direction"] = norm["indicator_id"].map(dir_map)
    year_min = norm.groupby(["indicator_id", "year"])["value"].transform("min")
    year_max = norm.groupby(["indicator_id", "year"])["value"].transform("max")
    span = (year_max - year_min).replace(0, np.nan)
    norm["norm"] = (norm["value"] - year_min) / span
    inverse = norm["direction"] == "lower_is_better"
    norm.loc[inverse, "norm"] = 1.0 - norm.loc[inverse, "norm"]

    # latest year with data, per (iso3, indicator)
    latest = (norm.groupby(["iso3", "indicator_id"])["year"].max()
              .rename("latest_year").reset_index())
    norm = norm.merge(latest, on=["iso3", "indicator_id"])
    norm_latest = norm[norm["year"] == norm["latest_year"]]

    rows = []
    for iso3, grp in norm_latest.groupby("iso3"):
        pillar_vals = {}
        for pillar in PESTEL_PILLAR_ORDER:
            vals = grp.loc[grp["indicator_id"].map(pillar_of) == pillar, "norm"]
            pillar_vals[pillar] = float(vals.median() * 100) if len(vals) else np.nan
        for pillar, score in pillar_vals.items():
            if pd.notna(score):
                rows.append({"iso3": iso3, "score_type": pillar, "score": score})
        # investment score
        num, den = 0.0, 0.0
        for ind, weight in INVESTMENT_WEIGHTS:
            v = grp.loc[grp["indicator_id"] == ind, "norm"]
            if len(v) and pd.notna(v.iloc[0]):
                num += float(v.iloc[0]) * weight
                den += weight
        if den > 0:
            rows.append({"iso3": iso3, "score_type": "investment",
                         "score": num / den * 100})
        # red flags
        flags = 0
        for ind, op, thr in RED_FLAG_THRESHOLDS:
            v = grp.loc[grp["indicator_id"] == ind, "value"]
            if len(v) and pd.notna(v.iloc[0]):
                val = float(v.iloc[0])
                if (op == ">" and val > thr) or (op == "<" and val < thr):
                    flags += 1
        rows.append({"iso3": iso3, "score_type": "red_flags", "score": flags})

    out = pd.DataFrame(rows)
    fr_map = {"investment": "Score d'investissement", "red_flags": "Signaux d'alerte"}
    sort_map = {**{p: i + 1 for i, p in enumerate(PESTEL_PILLAR_ORDER)},
                "investment": 7, "red_flags": 8}
    out["score_type_fr"] = out["score_type"].map(
        {**PILLAR_FR, **fr_map}).fillna(out["score_type"])
    out["score_type_sort"] = out["score_type"].map(sort_map)
    return out.sort_values(["iso3", "score_type_sort"]).reset_index(drop=True)


def build_fact_similarity(df: pd.DataFrame, labels_en: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Structural similarity for every country (PCA + k-means + distance).

    Replicates the app's similarity methodology: log GDP/capita, median-imputation,
    standardization, PCA(2, seed 42), KMeans(4, n_init=10, seed 42),
    similarity = 100 * (1 - dist / max_dist), top 8 peers.
    """
    year = int(df["year"].max())
    dfy = df[df["year"] == year].set_index("iso3")
    cols = [c for c in SIMILARITY_FEATURES if c in dfy.columns]
    X = dfy[cols].copy()
    if "gdp_per_capita" in X.columns:
        X["gdp_per_capita"] = np.log1p(X["gdp_per_capita"].clip(lower=0))
    X = X.apply(pd.to_numeric, errors="coerce")
    available = X.notna().sum(axis=1)
    keep = available[available >= SIM_MIN_FEATURES].index
    X = X.loc[keep]
    X = X.fillna(X.median()).fillna(0)
    if len(X) < 10:
        raise ValueError("Not enough countries for similarity computation")

    Z = StandardScaler().fit_transform(X.values)
    pca = PCA(n_components=2, random_state=42)
    coords = pca.fit_transform(Z)
    clusters = KMeans(n_clusters=SIM_N_CLUSTERS, n_init=10, random_state=42).fit_predict(Z)
    iso_order = list(X.index)

    pca_tbl = pd.DataFrame({
        "iso3": iso_order,
        "year": year,
        "pc1": coords[:, 0],
        "pc2": coords[:, 1],
        "cluster_id": clusters + 1,
        "features_available": available.loc[iso_order].values,
    })

    dist = np.linalg.norm(Z[:, None, :] - Z[None, :, :], axis=2)
    dmax = dist.max() or 1.0
    sim = 100.0 * (1.0 - dist / dmax)
    name_en = dfy["country"].to_dict()
    rows = []
    for i, target in enumerate(iso_order):
        order = np.argsort(dist[i])
        rank = 0
        for j in order:
            peer = iso_order[j]
            if peer == target:
                continue
            rank += 1
            rows.append({
                "iso3": target, "year": year, "peer_iso3": peer,
                "peer_name": name_en.get(peer, peer),
                "peer_name_fr": labels_fr_global.get(peer, name_en.get(peer, peer)),
                "similarity_score": round(float(sim[i, j]), 1),
                "similarity_rank": rank,
                "peer_gdp_per_capita": dfy["gdp_per_capita"].get(peer, np.nan),
                "peer_life_expectancy": dfy["life_expectancy"].get(peer, np.nan),
            })
            if rank >= SIM_TOP_PEERS:
                break
    return pd.DataFrame(rows), pca_tbl


def build_fact_coverage(fact: pd.DataFrame) -> pd.DataFrame:
    per_year_countries = fact.groupby("year")["iso3"].nunique()
    cov = (fact.groupby(["indicator_id", "year"])["iso3"].nunique()
           .rename("countries_with_data").reset_index())
    cov["total_countries"] = cov["year"].map(per_year_countries)
    cov["coverage_pct"] = (cov["countries_with_data"] / cov["total_countries"] * 100).round(1)
    return cov


def build_fact_resilience(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Shock resilience (2008 / 2020), exact replication of the Streamlit app
    (resilience.py): real GDP per capita index compounded from annual real
    growth (base 100 at the first year with a growth value), drop % = year-on-year
    change of the index at the shock year, recovery = years to return to the
    pre-shock peak (None if not recovered by the end of the series).

    Returns (Fact_Resilience, Fact_ResilienceIndex):
    - Fact_Resilience: one row per country with the 2020 shock (drop_2020 required)
      + recovered_2024 stored as 1/0 so AVERAGE() works in DAX.
    - Fact_ResilienceIndex: (iso3, year, index_value) time series for the
      trajectory chart (first year with data = 100)."""
    rows: list[dict] = []
    idx_rows: list[dict] = []
    for iso3, group in df.sort_values("year").groupby("iso3"):
        sub = group.set_index("year")["gdp_growth_pct"]
        idx: dict[int, float] = {}
        base: float | None = None
        for year, growth in sub.items():
            if pd.isna(growth):
                continue
            base = 100.0 if base is None else base * (1.0 + growth / 100.0)
            idx[int(year)] = base
        idx_rows.extend({"iso3": iso3, "year": y, "index_value": round(v, 2)}
                        for y, v in idx.items())

        def _shock(peak: int) -> tuple[float | None, int | None]:
            if peak not in idx or peak + 1 not in idx:
                return None, None
            p = idx[peak]
            drop = (idx[peak + 1] - p) / p * 100.0
            rec = next((y - peak for y in sorted(idx) if y > peak and idx[y] >= p), None)
            return drop, rec

        d09, r09 = _shock(2008)
        d20, r20 = _shock(2019)
        rows.append({"iso3": iso3, "drop_2009": d09, "rec_2009": r09,
                     "drop_2020": d20, "rec_2020": r20})

    res = pd.DataFrame(rows).dropna(subset=["drop_2020"]).copy()
    if res.empty:
        raise ValueError("no country has a 2020 shock - check gdp_growth_pct data")
    # Resilience score, same normalization as the app (2020 shock only):
    # 50% normalized drop severity + 50% normalized recovery speed (missing
    # recovery = worst value + 1 year), scaled to 0-100.
    d = res["drop_2020"]
    sd = (d - d.min()) / (d.max() - d.min() + 1e-9)
    rec = res["rec_2020"].fillna(res["rec_2020"].max() + 1 if res["rec_2020"].notna().any() else 5.0)
    sr = 1 - (rec - rec.min()) / (rec.max() - rec.min() + 1e-9)
    res["resilience_score"] = (100 * (0.5 * sd + 0.5 * sr)).round(1)
    res["recovered_2024"] = res["rec_2020"].notna().astype(int)
    for c in ("drop_2009", "drop_2020"):
        res[c] = res[c].astype(float).round(2)
    res = res.sort_values("resilience_score", ascending=False).reset_index(drop=True)
    idx_df = pd.DataFrame(idx_rows)
    idx_df = idx_df.sort_values(["iso3", "year"]).reset_index(drop=True)
    dup = idx_df.duplicated(subset=["iso3", "year"]).sum()
    if dup:
        raise ValueError(f"{dup} duplicate keys (iso3, year) in Fact_ResilienceIndex")
    print(f"OK    Fact_Resilience {len(res)} countries | Fact_ResilienceIndex "
          f"{len(idx_df):,} rows | recovered by 2024: "
          f"{res['recovered_2024'].mean() * 100:.0f} %")
    return res, idx_df


def build_param_indicator(dim_indicator: pd.DataFrame) -> pd.DataFrame:
    """Disconnected parameter table for the Trends scatter X/Y slicers.

    One slicer row per in-fact indicator: the slicer shows 'Indicateur'
    (French label), the scatter measures read 'indicator_id'. 'tri' is the
    sort key (PESTEL pillar then label) used by Trier par colonne.
    """
    d = dim_indicator.loc[
        dim_indicator["in_fact"].astype(bool),
        ["indicator_id", "label_fr", "pillar_sort"],
    ].copy()
    d["tri"] = d["pillar_sort"].astype(int).astype(str) + d["label_fr"].astype(str)
    out = (
        d.rename(columns={"label_fr": "Indicateur"})[["indicator_id", "Indicateur", "tri"]]
        .sort_values("tri")
        .reset_index(drop=True)
    )
    return out


# ---------------------------------------------------------------------------
# Validation & export
# ---------------------------------------------------------------------------
def serialize_bools(tables: dict[str, pd.DataFrame]) -> None:
    """Write booleans as lowercase true/false so Power Query type logical parses them."""
    for name, col in (("Dim_Time", "is_latest"), ("Dim_Indicator", "in_fact")):
        if col in tables[name].columns:
            tables[name][col] = tables[name][col].map({True: "true", False: "false"})


def validate(dim_country, dim_time, dim_indicator, facts: dict[str, pd.DataFrame]):
    errors = []
    country_ids = set(dim_country["iso3"])
    year_ids = set(dim_time["year"])
    ind_ids = set(dim_indicator.loc[dim_indicator["in_fact"], "indicator_id"])

    f = facts["Fact_EconomicIndicators"]
    if set(f["iso3"]) - country_ids:
        errors.append("unknown iso3 in Fact_EconomicIndicators")
    if set(f["year"]) - year_ids:
        errors.append("unknown years in Fact_EconomicIndicators")
    if set(f["indicator_id"]) - ind_ids:
        errors.append("unknown indicators in Fact_EconomicIndicators")
    for name in ("Fact_Similarity", "Fact_CountryPca"):
        t = facts[name]
        if set(t["iso3"]) - country_ids:
            errors.append(f"unknown iso3 in {name}")
    if set(facts["Fact_Similarity"]["peer_iso3"]) - country_ids:
        errors.append("unknown peer iso3 in Fact_Similarity")
    s = facts["Fact_Scores"]
    if set(s["iso3"]) - country_ids:
        errors.append("unknown iso3 in Fact_Scores")
    for name in ("Fact_Resilience", "Fact_ResilienceIndex"):
        t = facts[name]
        if set(t["iso3"]) - country_ids:
            errors.append(f"unknown iso3 in {name}")
    if set(facts["Fact_ResilienceIndex"]["year"]) - year_ids:
        errors.append("unknown years in Fact_ResilienceIndex")
    cov = facts["Fact_IndicatorCoverage"]
    if set(cov["indicator_id"]) - set(dim_indicator["indicator_id"]):
        errors.append("unknown indicators in Fact_IndicatorCoverage")

    if errors:
        raise ValueError("Referential integrity FAILED: " + "; ".join(errors))
    print("OK    referential integrity (all facts join their dimensions)")


def export_all(tables: dict[str, pd.DataFrame], out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    report: list[str] = []
    for name, df in tables.items():
        csv_path = out / f"{name}.csv"
        df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        try:
            df.to_parquet(out / f"{name}.parquet", index=False, compression="snappy")
        except Exception as exc:  # parquet optional
            print(f"WARN  parquet export skipped for {name}: {exc}")
        line = (f"OK    {name:<28} {len(df):>9,} rows  "
                f"csv {csv_path.stat().st_size / 1e6:5.2f} MB")
        print(line)
        report.append(line)
    (out / "_build_report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")


def write_dictionary(model_dir: Path, dim_indicator: pd.DataFrame,
                     fact: pd.DataFrame, cov: pd.DataFrame,
                     dim_country: pd.DataFrame) -> None:
    overall_cov = cov["countries_with_data"].sum() / (cov["total_countries"].sum()) * 100
    in_fact = dim_indicator["in_fact"]
    n_in_fact = int((in_fact == True).sum()) if in_fact.dtype == bool \
        else int((in_fact == "true").sum())
    lines = [
        "# Dictionnaire des donnees (genere automatiquement par etl/build_model.py)",
        "",
        f"- Pays: {len(dim_country)}",
        f"- Indicateurs PESTEL: {n_in_fact} "
        f"(sur {len(dim_indicator)} definis)",
        f"- Annees: {fact['year'].min()}-{fact['year'].max()}",
        f"- Lignes de faits: {len(fact):,}",
        f"- Couverture globale: {overall_cov:.1f} %",
        "",
        "## Tables",
        "| Table | Role | Lignes |",
        "|---|---|---|",
    ]
    roles = {
        "Dim_Country": "Dimensions pays (noms EN/FR, region, revenu, geolocalisation)",
        "Dim_Time": "Dimension temporelle (annee, decennie, flag derniere annee)",
        "Dim_Indicator": "Dimension indicateurs (libelles EN/FR, unite, direction, pilier PESTEL)",
        "Dim_InvestmentWeights": "Ponderations du score d'investissement",
        "Fact_EconomicIndicators": "Faits: valeur par pays x annee x indicateur",
        "Fact_Scores": "Faits: scores PESTEL (0-100), score d'investissement, red flags",
        "Fact_Similarity": "Faits: pays structurellement similaires (top 8 par pays)",
        "Fact_CountryPca": "Faits: coordonnées PCA + groupe structural par pays",
        "Fact_IndicatorCoverage": "Faits: couverture par indicateur x annee (qualite des donnees)",
        "Fact_Resilience": "Faits: resilience aux chocs 2008/2020 (chute %, annees de recuperation, score 0-100)",
        "Fact_ResilienceIndex": "Faits: indice de PIB reel par habitant (base 100 a la premiere annee avec donnees)",
    }
    for name, role in roles.items():
        t = pd.read_csv(model_dir / f"{name}.csv")
        lines.append(f"| {name} | {role} | {len(t):,} |")
    lines += ["", "## Couverture par pilier (derniere annee)", ""]
    latest = cov["year"].max()
    cov_latest = cov[cov["year"] == latest]
    merge = cov_latest.merge(dim_indicator[["indicator_id", "pillar"]], on="indicator_id")
    by_pillar = merge.groupby("pillar")["coverage_pct"].mean().round(1)
    for pillar, pct in by_pillar.items():
        lines.append(f"- {pillar}: {pct} %")
    lines.append("")
    dict_path = Path(__file__).resolve().parent.parent / "docs" / "DICTIONNAIRE.md"
    dict_path.parent.mkdir(parents=True, exist_ok=True)
    dict_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("OK    docs/DICTIONNAIRE.md generated")


# ---------------------------------------------------------------------------
def main() -> None:
    global labels_fr_global
    parser = argparse.ArgumentParser(description="Power BI star schema generator")
    parser.add_argument("--source", type=Path, default=None,
                        help="Dashboard folder containing data/world_economic.csv")
    args = parser.parse_args()

    kit_root = Path(__file__).resolve().parent.parent
    dashboard = args.source or kit_root.parent / "dashboard"
    csv_path = dashboard / "data" / "world_economic.csv"
    if not csv_path.exists():
        sys.exit(f"ERROR  master dataset not found: {csv_path}")

    labels_en, labels_fr, info = load_bilingual_metadata(dashboard)
    # Country names FR live in views/common.py (ISO3_TO_FR), NOT in
    # TRANSLATIONS whose keys are UI/indicator labels. Extracting ISO3-like
    # keys from TRANSLATIONS yielded an empty dict and left country_fr in
    # English - the bug fixed in v1.1.10.
    iso3_to_fr = _extract_dict_constant(
        dashboard / "views" / "common.py", "ISO3_TO_FR")
    if not iso3_to_fr:
        sys.exit("ERROR  ISO3_TO_FR not found in "
                 + str(dashboard / "views" / "common.py"))
    iso3_to_fr.update(COUNTRY_FR_COMPLEMENT)   # codes absent from the app
    labels_fr_global = iso3_to_fr

    print("=" * 64)
    print("Power BI clean rebuild kit - star schema generator")
    print("=" * 64)
    df = pd.read_csv(csv_path)
    df = clean_text(df, ["iso3"])
    print(f"OK    {len(df):,} country-year rows read from {csv_path.name}")

    dim_country = build_dim_country(df, iso3_to_fr)
    dim_time = build_dim_time(df)
    dim_indicator = build_dim_indicator(df, labels_en, labels_fr, info)
    dim_weights = build_dim_investment_weights(labels_en)
    fact = build_fact(df, dim_indicator)
    print(f"OK    Dim_Country {len(dim_country)} | Dim_Time {len(dim_time)} "
          f"| Dim_Indicator {int(dim_indicator['in_fact'].sum())} in fact "
          f"| Fact {len(fact):,} rows")

    fact_scores = build_fact_scores(fact, dim_indicator)
    fact_sim, fact_pca = build_fact_similarity(df, labels_fr)
    fact_cov = build_fact_coverage(fact)
    fact_res, fact_res_idx = build_fact_resilience(df)

    tables = {
        "Dim_Country": dim_country,
        "Dim_Time": dim_time,
        "Dim_Indicator": dim_indicator,
        "Dim_InvestmentWeights": dim_weights,
        "Fact_EconomicIndicators": fact,
        "Fact_Scores": fact_scores,
        "Fact_Similarity": fact_sim,
        "Fact_CountryPca": fact_pca,
        "Fact_IndicatorCoverage": fact_cov,
        "Fact_Resilience": fact_res,
        "Fact_ResilienceIndex": fact_res_idx,
    }
    param_ind = build_param_indicator(dim_indicator)
    tables["Param_IndicatorX"] = param_ind.copy()
    tables["Param_IndicatorY"] = param_ind.copy()
    validate(dim_country, dim_time, dim_indicator, tables)

    serialize_bools(tables)
    model_dir = kit_root / "model"
    export_all(tables, model_dir)
    write_dictionary(model_dir, dim_indicator, fact, fact_cov, dim_country)

    sc = fact_scores[fact_scores["score_type"] == "investment"]["score"]
    print(f"OK    investment score: n={len(sc)}, median={sc.median():.1f}, "
          f"min={sc.min():.1f}, max={sc.max():.1f}")
    print("OK    build complete -> model/")


labels_fr_global: dict = {}

if __name__ == "__main__":
    main()
