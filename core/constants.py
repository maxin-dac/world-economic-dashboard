INCOME_ORDER = ["High income", "Upper middle income", "Lower middle income", "Low income"]

INCOME_COLORS = {
    "High income": "#0B57D0",
    "Upper middle income": "#3E7CB1",
    "Lower middle income": "#C08A3E",
    "Low income": "#B0513C",
}

REGION_COLORS = {
    "East Asia & Pacific": "#2F6690",
    "Europe & Central Asia": "#3F7D5C",
    "Latin America & Caribbean": "#C08A3E",
    "Middle East & North Africa": "#7D5A7A",
    "Middle East, North Africa, Afghanistan & Pakistan": "#7D5A7A",
    "North America": "#2D7F8C",
    "South Asia": "#B0543C",
    "Sub-Saharan Africa": "#8A6F2A",
}

SECTOR_COLORS = {
    "Agriculture": "#4E7F5B",
    "Industry": "#3A6485",
    "Services": "#A9742C",
}

SECTOR_LABEL_KEYS = {
    "agriculture_pct": "Agriculture",
    "industry_pct": "Industry",
    "services_pct": "Services",
}

CATEGORICAL_COLORS = [
    "#0B57D0", "#B45309", "#146C2E", "#C5221F", "#7627BB", "#00796B",
    "#8A6D3B", "#27607B", "#9C4F5B", "#5B5F97", "#6B8E23", "#A35D6A",
]

SEQUENTIAL_BLUE = ["#F5F8FC", "#DCE8F7", "#C2D9F0", "#A3C6E6", "#7FAFD9", "#5A96CB", "#3B7DC0", "#0B57D0"]
SEQUENTIAL_WARM = ["#FBF5F0", "#F4E3D6", "#EAC7B1", "#DEA587", "#CE8160", "#B85F42", "#9A452F", "#7A2F21"]
DIVERGING_SCALE = [
    [0.0, "#C5221F"],
    [0.25, "#E9A79D"],
    [0.5, "#F1F3F4"],
    [0.75, "#93B5E3"],
    [1.0, "#0B57D0"],
]

GEO_STYLE = dict(
    showframe=False,
    showland=True,
    showocean=True,
    oceancolor="rgba(0,0,0,0)",
    showlakes=False,
    showcoastlines=False,
    showcountries=True,
    countrywidth=0.5,
)

PESTEL_PILLAR_ORDER = ["political", "economic", "social", "technological", "environmental", "legal"]
PESTEL_LABEL_KEYS = {
    "political": "pestel_political",
    "economic": "pestel_economic",
    "social": "pestel_social",
    "technological": "pestel_technological",
    "environmental": "pestel_environmental",
    "legal": "pestel_legal",
}
PESTEL_INDICATORS = {
    "political": ["govt_effectiveness_index", "military_expenditure_pct_gdp", "military_expenditure_pct_govt", "political_stability_index"],
    "economic": ["agriculture_pct", "cpi_index_raw", "current_account_pct_gdp", "debt_pct_gdp", "exchange_rate", "exports_pct_gdp", "fdi_pct_gdp", "gdp_growth_pct", "gdp_per_capita", "gdp_per_capita_ppp", "gdp_total_bn", "gross_fixed_capital_formation_pct_gdp", "imports_pct_gdp", "industry_pct", "inflation", "remittances_pct_gdp", "reserves_months_imports", "services_pct", "tax_revenue_pct_gdp", "trade_openness_pct_gdp"],
    "social": ["basic_sanitation_access_pct", "education_expenditure_pct_gdp", "fertility_rate", "gini_index", "health_expenditure_per_capita", "hdi", "labor_force_participation_pct", "life_expectancy", "literacy_rate", "population_mn", "primary_completion_rate_pct", "school_enrollment_secondary_pct", "under5_mortality_per_1000", "unemployment_pct", "urban_population_pct", "youth_unemployment_pct"],
    "technological": ["bank_account_ownership_pct", "fixed_broadband_per_100", "high_tech_exports_pct", "internet_users_pct", "mobile_subscriptions_per_100", "rd_expenditure_pct_gdp", "researchers_per_million"],
    "environmental": ["cereal_yield_kg_per_ha", "electric_power_losses_pct", "electricity_access_pct", "pm25_air_pollution"],
    "legal": ["control_of_corruption", "corruption_perception_index", "regulatory_quality", "rule_of_law_index", "transparency_corruption_score", "voice_accountability", "women_parliament_pct"],
}
INDICATOR_TO_PILLAR = {ind: p for p, inds in PESTEL_INDICATORS.items() for ind in inds}
CORE_INDICATORS = {ind: ind for group in PESTEL_INDICATORS.values() for ind in group}
INVERSE_INDICATORS = {
    "inflation", "cpi_index_raw", "debt_pct_gdp", "imports_pct_gdp", "unemployment_pct",
    "youth_unemployment_pct", "pm25_air_pollution", "military_expenditure_pct_gdp",
    "military_expenditure_pct_govt", "gini_index", "under5_mortality_per_1000",
    "fertility_rate", "electric_power_losses_pct",
}

INDICATOR_COLORSCALE = {
    "gdp_per_capita": "Viridis",
    "gdp_growth_pct": "RdYlGn",
    "inflation": "YlOrRd",
    "debt_pct_gdp": "YlOrRd",
    "agriculture_pct": "YlGn",
    "industry_pct": "YlGnBu",
    "services_pct": "YlGnBu",
    "life_expectancy": "RdYlGn",
    "hdi": "RdYlGn",
    "unemployment_pct": "YlOrRd",
    "internet_users_pct": "Cividis",
    "govt_effectiveness_index": "RdYlGn",
}


def get_expressive_colorscale(indicator_key: str) -> str:
    return INDICATOR_COLORSCALE.get(
        indicator_key, "YlOrRd" if indicator_key in INVERSE_INDICATORS else "Viridis"
    )
