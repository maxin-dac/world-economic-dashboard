# Tableau de bord économique mondial

Cette application Streamlit permet de consulter 58 indicateurs pour 217 pays et économies, de 2000 à 2024. Ils couvrent les six domaines PESTEL. L’interface est disponible en français et en anglais ; la disponibilité des données varie selon le pays, l’indicateur et l’année.

La plupart des séries proviennent de la Banque mondiale. L’indice de développement humain et l’indice de perception de la corruption sont repris par Our World in Data ; ce dernier est établi à partir des données de Transparency International.

> **English version:** [README.md](README.md)

<p>
<img src="https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python" />
<img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white" alt="Streamlit" />
<img src="https://img.shields.io/badge/Licence-MIT-green?style=flat" alt="Licence MIT" />
</p>

![Aperçu du tableau de bord](docs/screenshots/overview.jpeg)

## Explorer le tableau de bord

- **Carte mondiale :** visualiser un indicateur par pays et comparer les valeurs régionales.
- **Tendances :** suivre les médianes par région ou groupe de revenu, avec des repères pour 2008, 2020 et 2022. Le nuage de points permet de comparer deux indicateurs pour une année donnée.
- **Profil pays :** consulter les principaux indicateurs, le radar PESTEL, la structure sectorielle et l’évolution dans le temps, puis repérer des pays aux profils proches.
- **Comparaison de pays :** comparer jusqu’à 12 pays pour un indicateur choisi.
- **Structure économique :** comparer les parts sectorielles et les médianes par région ou groupe de revenu, consulter des classements et explorer le revenu par habitant et la reprise après des chocs économiques.
- **Explorateur de données :** filtrer les données, consulter leur couverture et leur fraîcheur, repérer des valeurs atypiques et exporter la sélection au format Excel.

Les filtres communs, le thème clair ou sombre et les favoris de pays sont accessibles depuis la barre latérale.

## Rapport Power BI

Un rapport Power BI complémentaire est disponible dans `powerbi/GEID.pbix`. Le modèle de données et les fichiers associés se trouvent dans le dossier `powerbi/`.

![aperçu](docs/screenshots/PowerBI-overview.png)

## Données et méthode

| Domaine | Indicateurs | Exemples |
|---|---|---|
| Politique | 4 | Dépenses militaires, Efficacité gouvernementale, Stabilité politique (WGI) |
| Économique | 20 | PIB, PIB/hab., Croissance, Inflation, Dette publique, Ouverture commerciale, IDE, Compte courant |
| Social | 16 | Population, Espérance de vie, IDH, Gini, Chômage, Alphabétisation, Mortalité infantile |
| Technologique | 7 | R&D, Chercheurs, Exportations haute technologie, Utilisateurs internet, Abonnements mobiles |
| Environnemental | 4 | PM2,5, accès à l’électricité, pertes en réseau, rendement céréalier |
| Juridique et gouvernance | 7 | Corruption, État de droit, qualité réglementaire, transparence |

Le jeu de données comporte des valeurs manquantes ; les graphiques de couverture et de fraîcheur permettent d’en tenir compte.

Les comparaisons par groupe utilisent des médianes lorsque le graphique le précise. Pour le radar PESTEL, chaque indicateur disponible est normalisé entre les valeurs minimale et maximale observées dans le monde pour l’année choisie. Les indicateurs inversés sont réorientés, puis les valeurs sont moyennées au sein de chaque pilier. Le score est un outil de comparaison, pas une note absolue. Les corrélations et les ressemblances entre pays ne permettent pas, à elles seules, d’établir un lien de causalité.

## Organisation du dépôt

- `app.py` lance l’application Streamlit.
- `views/` contient les pages du tableau de bord.
- `core/` regroupe le chargement des données et la logique partagée.
- `data/world_economic.csv` est le jeu de données utilisé par l’application.
- `powerbi/` contient le rapport Power BI et ses fichiers de construction.

## Accéder au tableau de bord

- [Ouvrir la démo Streamlit](https://world-bi-dashboard.streamlit.app/)
- [Ouvrir le déploiement Render](https://world-economic-dashboard.onrender.com/)

## Installation locale

Python 3.11 ou une version ultérieure est requis.

```powershell
git clone https://github.com/maxin-dac/world-economic-dashboard.git
cd world-economic-dashboard
python -m venv .venv
```

Activez l’environnement avec `.\.venv\Scripts\Activate.ps1` dans Windows PowerShell ou `source .venv/bin/activate` sur macOS et Linux, puis installez les dépendances :

```sh
python -m pip install -r requirements.txt
streamlit run app.py
```

Pour lancer les tests : `python -m pytest -q`.

L’application peut également être lancée avec Docker :

```bash
docker build -t world-economic-dashboard .
docker run -p 8501:8501 world-economic-dashboard
```

Ouvrez ensuite `http://localhost:8501`.

## Auteur

Maxime NDACLEU

<p>
<a href="https://github.com/maxin-dac"><img src="https://img.shields.io/badge/GitHub-maxin--dac-181717?style=flat&logo=github&logoColor=white" alt="GitHub" /></a>
<a href="https://www.linkedin.com/in/maximendacleu"><img src="https://img.shields.io/badge/LinkedIn-maximendacleu-0A66C2?style=flat&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
</p>

## Licence

Le code de l’application est distribué sous [licence MIT](LICENSE). Les données restent soumises aux conditions de leurs sources : [World Bank Open Data](https://data.worldbank.org/) et [Our World in Data](https://ourworldindata.org/).
