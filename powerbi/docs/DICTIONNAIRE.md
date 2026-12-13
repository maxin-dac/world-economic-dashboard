# Dictionnaire des donnees (genere automatiquement par etl/build_model.py)

- Pays: 217
- Indicateurs PESTEL: 58 (sur 58 definis)
- Annees: 2000-2024
- Lignes de faits: 241,627
- Couverture globale: 79.6 %

## Tables
| Table | Role | Lignes |
|---|---|---|
| Dim_Country | Dimensions pays (noms EN/FR, region, revenu, geolocalisation) | 217 |
| Dim_Time | Dimension temporelle (annee, decennie, flag derniere annee) | 25 |
| Dim_Indicator | Dimension indicateurs (libelles EN/FR, unite, direction, pilier PESTEL) | 58 |
| Dim_InvestmentWeights | Ponderations du score d'investissement | 8 |
| Fact_EconomicIndicators | Faits: valeur par pays x annee x indicateur | 241,627 |
| Fact_Scores | Faits: scores PESTEL (0-100), score d'investissement, red flags | 1,711 |
| Fact_Similarity | Faits: pays structurellement similaires (top 8 par pays) | 1,456 |
| Fact_CountryPca | Faits: coordonnées PCA + groupe structural par pays | 182 |
| Fact_IndicatorCoverage | Faits: couverture par indicateur x annee (qualite des donnees) | 1,399 |
| Fact_Resilience | Faits: resilience aux chocs 2008/2020 (chute %, annees de recuperation, score 0-100) | 210 |
| Fact_ResilienceIndex | Faits: indice de PIB reel par habitant (base 100 a la premiere annee avec donnees) | 5,168 |

## Couverture par pilier (derniere annee)

- economic: 78.3 %
- environmental: 83.0 %
- legal: 83.1 %
- political: 82.4 %
- social: 65.7 %
- technological: 53.1 %

