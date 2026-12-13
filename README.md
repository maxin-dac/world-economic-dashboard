# Global Economic Intelligence Dashboard

This Streamlit app lets you explore 58 indicators for 217 countries and economies from 2000 to 2024. The indicators cover six PESTEL areas. The app is available in English and French; data availability varies by country, indicator and year.

Most indicators come from the World Bank. The Human Development Index and Corruption Perceptions Index come from Our World in Data; the latter is based on Transparency International data.

> **Version française :** [README-fr.md](README-fr.md)

<p>
<img src="https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python" />
<img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white" alt="Streamlit" />
<img src="https://img.shields.io/badge/License-MIT-green?style=flat" alt="MIT License" />
</p>

![Dashboard overview](docs/screenshots/overview.jpeg)



## What you can explore

- **World map:** View a selected indicator across countries and compare regional values.
- **Trends:** Follow regional or income-group medians over time, with reference lines for 2008, 2020 and 2022. The scatter plot lets you compare two indicators for a selected year.
- **Country profile:** Review key indicators, a PESTEL radar, sector composition, historical trends and countries with similar profiles.
- **Country comparison:** Compare up to 12 countries for a selected indicator.
- **Economic structure:** Compare sector shares and indicator medians across regions and income groups, view country rankings and explore GDP per capita and recovery from economic shocks.
- **Data explorer:** Filter the dataset, review its coverage and freshness, inspect potential outliers and export the selected data to Excel.

Use the shared filters, switch between light and dark themes, and save favorite countries from the sidebar.

## Power BI report

A companion Power BI report is available at `powerbi/GEID.pbix`. Its data model and supporting files are in the `powerbi/` directory.

![overview](docs/screenshots/PowerBI-overview.png)

## Data and methodology

| Area | Indicators | Examples |
| --- | --- | --- |
| Political | 4 | Military expenditure, Government Effectiveness, Political Stability (WGI) |
| Economic | 20 | GDP, GDP/capita, Growth, Inflation, Public Debt, Trade Openness, FDI, Current Account |
| Social | 16 | Population, Life Expectancy, HDI, Gini, Unemployment, Literacy, Infant Mortality |
| Technological | 7 | R&D, Researchers, High-tech exports, Internet users, Mobile subscriptions |
| Environmental | 4 | PM2.5, Electricity access, Power losses, Cereal yield |
| Legal and governance | 7 | Corruption, rule of law, regulatory quality, transparency |

The dataset includes missing values; comparisons should be read alongside the coverage information in the app.

Group summaries use medians where indicated in the charts. PESTEL scores are relative: each available indicator is normalized against the global minimum and maximum for the selected year, inverse indicators are adjusted, and the resulting values are averaged within each pillar. A score is a comparison aid, not an absolute rating. Similarity and correlation views are descriptive and do not establish cause and effect.

## Project layout

- `app.py` starts the Streamlit app.
- `views/` contains the dashboard pages.
- `core/` contains shared data, indicator and display logic.
- `data/world_economic.csv` is the dataset used by the app.
- `powerbi/` contains the companion report and its build files.

## Try the dashboard

- [Open the Streamlit demo](https://world-bi-dashboard.streamlit.app/)
- [Open the Render deployment](https://world-economic-dashboard.onrender.com/)

## Run locally

Python 3.11 or later is required.

```powershell
git clone https://github.com/maxin-dac/world-economic-dashboard.git
cd world-economic-dashboard
python -m venv .venv
```

Activate the environment with `.\.venv\Scripts\Activate.ps1` in Windows PowerShell or `source .venv/bin/activate` on macOS and Linux, then run:

```sh
python -m pip install -r requirements.txt
streamlit run app.py
```

To run the tests, use `python -m pytest -q`.

You can also run the app with Docker:

```bash
docker build -t world-economic-dashboard .
docker run -p 8501:8501 world-economic-dashboard
```

Then open `http://localhost:8501`.

## Author

Maxime NDACLEU

<p>
<a href="https://github.com/maxin-dac"><img src="https://img.shields.io/badge/GitHub-maxin--dac-181717?style=flat&logo=github&logoColor=white" alt="GitHub" /></a>
<a href="https://www.linkedin.com/in/maximendacleu"><img src="https://img.shields.io/badge/LinkedIn-maximendacleu-0A66C2?style=flat&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
</p>

## License

The application code is distributed under the [MIT License](LICENSE). Data remain subject to the terms of their original sources: [World Bank Open Data](https://data.worldbank.org/) and [Our World in Data](https://ourworldindata.org/).
