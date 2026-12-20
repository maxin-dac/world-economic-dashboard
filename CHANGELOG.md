# Changelog

Monthly data refreshes are appended below automatically by the GitHub Actions pipeline.

## 2026-12-20 - v4.1.0 Flat refinement: Streamlit font, zebra tables, one-line strips
- Typography switched to Streamlit's default font: every font-family override removed from the stylesheets, the theme config and the Plotly layout, so the UI and all charts render in the platform's own Source Sans.
- Table rows now alternate on a clearly visible grey band (#F1F3F4); the outer frame and the per-row separator lines are gone, leaving a grey header band under the sticky head and clean stripes.
- Every decorative rule removed: the divider lines before each section, the underlines below the page title, section headers, country header, sidebar brand and credits blocks, the sidebar nav separator and the footer rule; sections are now separated by whitespace only, and charts float directly on the page without frames or card outlines.
- Surface system inverted to a cleaner Google flat look: pure white page and sidebar, while KPI cards, income-group stats, the intro card and the analysis-period panel become filled light-grey (#F8F9FA) surfaces with no border; GitHub and LinkedIn buttons restyled as filled tonal chips.
- World Map page: the world-overview KPI strip and the seven regional median cards hold a single line on desktop (equal widths, shared value baseline) and become a swipeable scroll strip on phones; no horizontal page scrollbar at any width.
- Streamlit theme palettes fixed: chartSequentialColors and chartDivergingColors extended to the required ten values, silencing the config warnings printed at startup and on every rerun.
- Country Profile: sector donut labels forced horizontal and uniformly sized so small-slice percentages hide instead of clipping; the country mini-map gains bottom breathing room.
- 12/12 tests pass.

## 2026-12-20 - v4.0.0 UI redesign: institutional flat design, mobile pass
- Full visual overhaul on a Google-style flat design system: new color tokens (blue #0B57D0 on grey #F8F9FA surfaces, hairline #DADCE0 borders, 4-8px radii, no shadows or gradients), rewritten light and dark stylesheets and updated Plotly palettes, chart colors and Streamlit theme.
- Country Profile page restructured: country name, income group and region now form a header band above the overview, which drops from seven cards to five (GDP/capita, inflation, growth, population, total GDP); the sector donut shows percentages only, with names in the legend.
- Economic Structure page: reference year and the "fill missing countries" toggle grouped in a bordered controls card next to the intro; in-bar sector labels only shown for shares of 8% or more, horizontal and never rotated; chart legends moved below the axis labels.
- Chart polish across all pages: dark tooltip surfaces, event annotations on Trends with a bordered background chip, wider right margins on line charts, map colorbar without a duplicated title.
- Mobile pass: page content now starts below the expand button instead of sliding under it, tightened paddings, KPI grid and segmented controls resized for small screens, slider bounds recolored.
- Multiselect value chips and segmented controls restyled; KPI labels reserve two lines so values align across cards; the "Median" prefix moved to the strip caption.
- 12/12 tests pass.

## 2026-12-13 - v3.3.2 Economic Structure: sector mix by region, medians only
- Section 01 of the Economic Structure page: the world sector-mix donut is replaced by "Sector mix by region" - horizontal stacked bars of the median Agriculture/Industry/Services shares for each region, ordered by agriculture share (descending) like the Power BI report page, next to the existing income-group chart. Long region names wrap on two lines; values stay available on hover (no in-bar labels), mirroring the Power BI visual.
- Median/Mean aggregation choice removed from the page: sector mixes are now computed with medians only, and every related caption states it. Dead translation keys (donut, aggregation control, mean label) removed from both languages.
- Bilingual labels for the new chart; 12/12 tests pass.

## 2026-11-30 - v3.3.1 Fix: KPI accent bar overflowing the rounded corners
- The blue-to-violet gradient bar on top of every KPI card (metric_card) was drawn as a square-cornered ::before overlay, so it poked past the card's rounded corners at the top-left/top-right. It is now painted as a background layer of the card itself: backgrounds are always clipped to the rounded border box, so the bar follows the corners exactly - same clean edge as the income-group stat cards, whose colored top line is a real border. overflow:hidden could not be used on .kpi-card because the "?" tooltip must be allowed to escape the card. The bar keeps its 3px visible thickness (painted 4px, 1px under the translucent top border). Applies to every KPI strip (World Map, Country Profile, region medians, resilience) in both themes.

## 2026-11-30 - v3.3.0 Uniform KPI cards, fully light-mode tables, SVG icons
- Country Profile overview rebuilt on uniform KPI cards (metric_card): identical height across each row, "?" tooltip on EVERY card (full label + value + plain-language context), long income/region labels no longer truncated. Same treatment for the World Map KPI strip, region-median cards and resilience KPIs.
- Light mode completed: all tables now follow the theme. st.dataframe renders in an iframe locked to the dark base theme, so every table (Data Explorer, similar countries, compare summary, data-quality, resilience rankings) moved to a themed HTML renderer (core.theme.html_table) with sticky header, zebra rows and the same gradients/badges as before. The Data Explorer gained explicit "sort by / order" controls to replace click-to-sort.
- Globe watermark now visible in light mode too (CSS-inverted, slightly higher opacity) instead of being hidden - visual coherence between themes.
- All emojis replaced by theme-aware SVG icons (new core/icons.py registry): info/pin banners, footer globe, social buttons.
- All GitHub Actions / pipeline mentions removed from the UI (freshness badge, "Data pipeline & freshness" panel, sidebar refresh line): technical elements a general audience does not need. The monthly workflow itself is untouched; sidebar now shows the public dataset line (217 countries · 2000-2024).
- Data Explorer: region and income-group labels are now localized (FR) in the table.
- 12/12 tests pass.

## 2026-11-30 - v3.2.0 Light mode, favorites & CI-connected freshness
- Light mode added: sidebar segmented toggle (Dark/Light) persisted to the URL (`?theme=light`); complete light design system in assets/style-light.css (variables-only override, so the whole UI re-skins); every Plotly chart re-themes via core.theme.palette()/style_plotly; data grids intentionally keep a dark terminal-style canvas for readability.
- Country favorites added: star toggle on the Country Profile page, "My countries" menu in the sidebar (one-click navigation straight to the profile), quick-switch chips under the country selector; selection stored in session state and mirrored to URL params (`?fav=ISO3`) so it survives reloads and can be shared.
- Monthly GitHub Actions refresh now connected to the pages: update-data.yml generates and commits data/refresh_meta.json (data/write_refresh_meta.py) with last/next run, dataset stats, commit and run links; every page shows a live freshness badge; the Data page gained a "Data pipeline & freshness" section (KPIs, 6-step pipeline description, workflow links); sidebar brand card shows the real data-through year and last refresh date; graceful local fallback when the workflow metadata is absent.
- Theme-aware chart annotations (sector donut center), theme toggle + favorites + pipeline styling added to the design system; 4 new tests for the refresh schedule math (first-Monday gate) and metadata fallback; 12/12 tests pass.

## 2026-11-30 - v3.1.0 UI/UX overhaul
- Navigation moved to the sidebar (st.navigation, one page per module, URL routing) - top tabs removed.
- Fixed the sidebar toggle bug: collapse/expand buttons were hidden by CSS, blocking mobile navigation entirely.
- Global data filters (years / regions / income) moved from the sidebar to a filter panel at the top of every page; years switched to a compact range slider; filter selections survive language switches.
- Economic Structure view redesigned for a general audience: sector-mix donut with plain-language sector cards, income-group 100% stacked bars, income-group stat cards, GDP-per-capita ladder (richest/poorest, linear/log with explanation), themed rankings with direction note, resilience scatter with explicit quadrant labels.
- Theme rewritten from scratch (single design system in assets/style.css): sidebar nav styling, brand card, filter panel, sector/stat cards, responsive mobile rules; removed ~500 lines of duplicated tab CSS.
- PESTEL radar now transparent (dark-theme coherent); resilience ranking tables formatted (1 decimal, "-" for missing); GDP ladder labels no longer clipped.
- Bilingual (EN/FR) labels for all new UI elements; language switch now updates every page instantly.

## 2026-09-05
- Coverage: 217 countries, 2000-2024, 58 indicators
- Overall null rate: 23.4%
- Lowest coverage: bank_account_ownership_pct (13%), literacy_rate (17%), debt_pct_gdp (21%)
- Auto-generated by monthly GitHub Actions pipeline.

## 2026-09-04
- Coverage: 217 countries, 2000-2024, 58 indicators
- Overall null rate: 23.4%
- Lowest coverage: bank_account_ownership_pct (13%), literacy_rate (17%), debt_pct_gdp (21%)
- Auto-generated by monthly GitHub Actions pipeline.

## 2026-09-03
- Coverage: 217 countries, 2000-2024, 58 indicators
- Overall null rate: 23.4%
- Lowest coverage: bank_account_ownership_pct (13%), literacy_rate (17%), debt_pct_gdp (21%)
- Auto-generated by monthly GitHub Actions pipeline.

## 2026-09-02
- Coverage: 217 countries, 2000-2024, 58 indicators
- Overall null rate: 23.4%
- Lowest coverage: bank_account_ownership_pct (13%), literacy_rate (17%), debt_pct_gdp (21%)
- Auto-generated by monthly GitHub Actions pipeline.

## 2026-09-01
- Coverage: 217 countries, 2000-2024, 58 indicators
- Overall null rate: 23.4%
- Lowest coverage: bank_account_ownership_pct (13%), literacy_rate (17%), debt_pct_gdp (21%)
- Auto-generated by monthly GitHub Actions pipeline.

## 2026-08-31
- Coverage: 217 countries, 2000-2024, 58 indicators
- Overall null rate: 23.4%
- Lowest coverage: bank_account_ownership_pct (13%), literacy_rate (17%), debt_pct_gdp (21%)
- Auto-generated by monthly GitHub Actions pipeline.

## 2026-08-24
- Coverage: 217 countries, 2000-2024, 58 indicators
- Overall null rate: 23.4%
- Lowest coverage: bank_account_ownership_pct (13%), literacy_rate (17%), debt_pct_gdp (21%)
- Auto-generated by monthly GitHub Actions pipeline.

## 2026-08-23
- Coverage: 217 countries, 2000-2024, 58 indicators
- Overall null rate: 23.4%
- Lowest coverage: bank_account_ownership_pct (13%), literacy_rate (17%), debt_pct_gdp (21%)
- Auto-generated by monthly GitHub Actions pipeline.

## 2026-08-17
- Coverage: 217 countries, 2000-2024, 54 indicators
- Overall null rate: 23.5%
- Lowest coverage: bank_account_ownership_pct (13%), literacy_rate (17%), debt_pct_gdp (21%)
- Auto-generated by monthly GitHub Actions pipeline.

## 2026-08-12
- Coverage: 217 countries, 2000-2024, 58 indicators
- Overall null rate: 23.4%
- Lowest coverage: bank_account_ownership_pct (13%), literacy_rate (17%), debt_pct_gdp (21%)
- Auto-generated by monthly GitHub Actions pipeline.

## 2026-08-12
- Coverage: 217 countries, 2000-2024, 58 indicators
- Overall null rate: 23.4%
- Lowest coverage: bank_account_ownership_pct (13%), literacy_rate (17%), debt_pct_gdp (21%)
- Auto-generated by monthly GitHub Actions pipeline.

## 2026-08-12
- Coverage: 217 countries, 2000-2024, 58 indicators
- Overall null rate: 23.4%
- Lowest coverage: bank_account_ownership_pct (13%), literacy_rate (17%), debt_pct_gdp (21%)
- Auto-generated by monthly GitHub Actions pipeline.

## 2026-08-10
- Coverage: 217 countries, 2000-2024, 58 indicators
- Overall null rate: 23.4%
- Lowest coverage: bank_account_ownership_pct (13%), literacy_rate (17%), debt_pct_gdp (21%)
- Auto-generated by monthly GitHub Actions pipeline.
