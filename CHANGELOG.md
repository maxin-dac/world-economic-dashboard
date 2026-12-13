# Changelog

Monthly data refreshes are appended below automatically by the GitHub Actions pipeline.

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
