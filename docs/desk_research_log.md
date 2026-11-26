# Desk research log

All sources read on **26 November 2026**. Reliability: A = official statistics, B = industry body compiling official data, C = open / crowd-sourced, D = company statement.

| # | Source | What it says (used here) | Reliability | Limit |
|---|---|---|---|---|
| 1 | Statistics Bureau of Japan, FIES city ranking, beverages (`stat.go.jp/data/kakei/5.html`, file `rank11.xlsx`) | Annual spend per household, 2023-2025 average: coffee JPY 8,389 and 2,544 g (JPY 3.30/g), coffee beverages JPY 5,704, tea beverages JPY 8,633; Otsu and Kyoto highest on coffee, Shizuoka lowest | A | Households of **2+ persons only**; 3-year average (hides the 2025 price rise); purchases for home, not cafés; each pair of columns is a separate ranking |
| 2 | All Japan Coffee Association, import data (`coffee.ajca.or.jp/data/`) | Green coffee imports by origin, tonnes and JPY/kg (2010, 2020, 2023-2025); roasted and instant imports with green-bean equivalents; top-24 origins in kg (2021-2025) | B (from Ministry of Finance trade statistics) | Current yen (no inflation or exchange-rate correction); units differ between files (t vs kg); imports are not consumption (stocks, re-exports) |
| 3 | UN Comtrade, public preview API | Japan imports 2015-2025, HS 0901.11 (green), 0901.21 (roasted), 2101.11 (extracts, incl. instant), USD and kg | A | USD; 0901.11 excludes decaffeinated; 2101.11 is wider than "instant coffee"; one call per year (several years in one call: error 400) |
| 4 | OpenStreetMap (Geofabrik Kanto extract for Tokyo; Overpass API for the other cities) | Real store points by channel; chain outlet counts by brand tag | C | Uneven mapping by district; brand tags often missing; counts are of **mapped** points, not of all stores |
| 5 | World Bank API, SP.POP.TOTL | Population of Japan: 123,366,734 (2025) | A | Mid-year estimate |
| 6 | Nager.Date API | Japanese public holidays 2025-2026 (visit planning) | C | Calendar only |
| 7 | Euromonitor job posting on its official applicant-tracking page (`apply.workable.com/euromonitor/j/3D98715A81/`) | Role, missions, profile; company facts **as stated by Euromonitor**: founded 1972, 16 countries and regions, 1,000+ local analysts, research in 100+ countries | D | Company statement, not verified independently |
| 8 | UK Companies House search | EUROMONITOR INTERNATIONAL LIMITED, company number 01040587, incorporated 31 January 1972 | A | Only the registration facts were read (no officer data stored) |
| 9 | 2020 Census headline (Statistics Bureau) | About 55.7 million private households, about 38% one-person | A, **not downloaded** | The results page gave no usable figure and e-Stat needs an account: used as an assumption with a range, to verify |

## Sources tried and not used
- Ministry of Economy, Trade and Industry website: 403 to automated requests, not retried.
- e-Stat API: needs a registered application id; no account was created.
- CPI CSV on stat.go.jp: 404 at the tested address.

## Cross-checks done
- AJCA green total 2025 (file 1, tonnes) = top-24 file grand total (kg): 359,382 t both ways.
- AJCA vs Comtrade green volume: within 5% every year (AJCA includes decaffeinated beans).
- Three countries checked by hand against the AJCA PDF (Brazil, Vietnam, Colombia).
