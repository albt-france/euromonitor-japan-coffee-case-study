# Coffee in Japan: fewer beans, higher prices - a market snapshot built like a freelance research project

**[Read the report (PDF)](https://albt-france.github.io/euromonitor-japan-coffee-case-study/report/euromonitor_japan_coffee_case_study.pdf) · [Open the interactive dashboard](https://albt-france.github.io/euromonitor-japan-coffee-case-study/dashboard/)**

<sub>Repository copies: [site/report/euromonitor_japan_coffee_case_study.pdf](site/report/euromonitor_japan_coffee_case_study.pdf) · [site/dashboard/index.html](site/dashboard/index.html)</sub>

A case study for the Euromonitor **Freelance Market Research Analyst - Japan** role: **how big is the market for coffee at home in Japan, how does the green-coffee price shock reach the shelf, and how does a freelance analyst show it by combining desk research, a shelf audit and trade interviews?**
It uses real public data (Statistics Bureau of Japan, All Japan Coffee Association, UN Comtrade, OpenStreetMap, World Bank) and **simulated** fieldwork (two shelf-audit waves in 120 real but anonymised stores, 14 trade interviews), labelled PUBLIC DATA, SIMULATED or PUBLIC + SIMULATED on every visual.
The simulated fieldwork is fictional (brands "Brand A" to "Brand L", anonymous stores, interviewees as codes) and no figure comes from Euromonitor or its databases.

## Four key results
1. **Market size (public + simulated).** Coffee bought by households for home use is worth **JPY 380-410 bn** in 2025 (central JPY 392 bn, 100-118 kt of product): a top-down from household spending, a supply approach from imports and a bottom-up from the audit agree within 7%.
2. **Fewer beans, higher prices (public data).** Japan imported 359,382 t of green coffee in 2025, and the average import price rose **+49%** in one year (Brazil +60%). UN Comtrade: volume -18% and value +110% (USD) vs 2019.
3. **The shock reaches the shelf partly (simulated).** For the same SKU in the same store, beans and ground coffee cost **+22%** more per gram in October 2026 than a year before; ready-to-drink only +6%. One brand cut its pack from 200 g to 180 g at the same price.
4. **Demand differs by city (public data) and the trade expects value growth (simulated).** Coffee spend per household is **1.62x** higher in Otsu than in Shizuoka (FIES, households of 2+ persons; national JPY 3.30/g). Counted by organisation and without one isolated -30% view, trade interviews expect value +11.5% in 2026 on slightly lower volume.

![Report, page 0](docs/img/report_page0.png)

## What is in the repository
| Path | Content |
|---|---|
| `excel/japan_coffee_market_model.xlsx` | **Main tool**: sizing model with real formulas (README, FIES, Imports, Audit, Sizing, Sensitivity, Triangulation, Checks). Change a yellow cell, everything recalculates; the Checks sheet stays green. |
| `sql/` | DuckDB: `01_fies_long` to `13_market_sizing`, plus `99_tests.sql` (23 tests, including the 8 simulated events E1-E8 and the false signal F1). |
| `src/` | Collection (polite, cached), OpenStreetMap frame, simulation (seed 42), workbook, charts, dashboard, PDF. |
| `notebooks/japan_coffee_market.ipynb` | One executed notebook, from sources to the eight events. |
| `docs/` | Desk-research log, store-visit protocol, retail-audit form, trade-interview guide, cold-call script, sizing method, 2-page client note, data issues log, assumptions, Japanese-English glossary, sources. |
| `data/public/`, `data/sim/`, `data/output/` | Derived public tables, simulated fieldwork, SQL results (the clean database). |
| `site/` | GitHub Pages: home page, report (PDF), dashboard (5 tabs). |

## Methods
- **Desk research**: FIES city ranking (52 cities + national, 2023-2025; the file holds one independent ranking per pair of columns, reshaped to long format; Japanese labels translated by hand in `docs/glossary_jp_en.md`); AJCA import PDFs (tonnes and JPY/kg by origin, roasted and instant in green-bean equivalent; units and three countries checked by hand); UN Comtrade (one call per year); World Bank population.
- **Fieldwork plan**: real store frame from OpenStreetMap (Geofabrik extracts; Overpass returned 502 on small Tokyo tiles), stratified sample of 120 stores in Tokyo, Osaka, Kyoto, Sapporo and Fukuoka, visits on working days only (Japanese public holidays excluded).
- **Simulated fieldwork** (`src/simulate_fieldwork.py`, seed 42): 7,938 SKU lines over two waves and 14 interviews, calibrated on the public data, with 8 hidden events (pass-through, pre-tax prices typed by one auditor, unit errors, a Simpson effect, shrinkflation, a double-counted organisation, a circular validation, an isolated -30% view). Each event is found by a written rule and tested.
- **Sizing**: three approaches with low / central / high cases (`docs/market_sizing_method.md`), cross-checked against the supply approach, which shares no key input with the others; the same model in SQL and in Excel, compared value by value.

AI-assisted workflow: I used Claude, mainly to write scripts faster. I drove the project: I defined the questions, chose and validated the data sources, made the analytical decisions and checked every result.

## How to re-run
From the repository root (Windows, Python 3.10+, Microsoft Edge for the PDF, Excel or LibreOffice to recalculate the workbook):

```
pip install -r requirements.txt
python run_all.py
```

`run_all.py` runs, in order: `src/simulate_fieldwork.py`, `src/run_sql.py`, `src/build_workbook.py`, `src/run_sql.py` (all tests), `src/key_numbers.py`, `src/charts.py`, `src/build_dashboard.py`, `src/build_pdf.py`, then executes the notebook. It uses the derived public tables already in `data/public/`, so no network is needed.

To collect the public data again: `python run_all.py --collect` (runs `src/collect_public.py` and `src/osm_frame.py`). This downloads the OpenStreetMap Geofabrik extracts once (about 1.4 GB: Kanto 525 MB, Kansai 356 MB, Hokkaido 190 MB, Kyushu 319 MB) into `data/raw/`, which is not in the repository.

## Sources and licences
| Source | Use | Terms |
|---|---|---|
| Statistics Bureau of Japan, Family Income and Expenditure Survey, city ranking 2023-2025 (`stat.go.jp/data/kakei/5.html`) | household demand, top-down sizing | Government of Japan Standard Terms of Use (compatible with CC BY 4.0) |
| All Japan Coffee Association, import statistics (`coffee.ajca.or.jp/data/`), from Ministry of Finance Trade Statistics | imports, prices, supply sizing | public statistics, credited |
| UN Comtrade public preview API | imports in USD, cross-check | UN Comtrade terms, attribution |
| OpenStreetMap via Geofabrik extracts (24 Nov 2026) | store frame, chain outlet counts | ODbL 1.0, © OpenStreetMap contributors |
| World Bank WDI API; Nager.Date | population; public holidays | CC BY 4.0; MIT |
| Euromonitor job posting (official applicant-tracking page) and UK Companies House | job and company facts (as stated) | quoted; Open Government Licence |

All read on 26 November 2026. Details and reliability: `docs/sources.md`, `docs/desk_research_log.md`.

## Limits
- FIES covers households of two or more persons and averages 2023-2025; one-person households, census household counts, national outlet counts and rates of sale are assumptions with ranges, to verify before client use.
- Import values are in current yen or USD, not deflated; imports are not consumption (stocks, re-exports). The sources give no cause for the price rise, and none is assumed.
- OpenStreetMap coverage is uneven by district; counts are of mapped points.
- Store visits and interviews are simulated: they show the method, not the market. In Japan, trade calls would be made in Japanese.
- No investment advice, no health claim.

---
Independent case study based on public data · not affiliated with or endorsed by Euromonitor International
