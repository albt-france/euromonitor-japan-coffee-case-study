# Data issues log

Format: one line per issue, with the rule that detects it, the fix, the rows affected and the test that proves it. Severity: **error** (value wrong, fixed or excluded before use), **warning** (possible but suspicious, flagged), **info** (context). Fixes live in SQL (`sql/10_audit_clean.sql`, `sql/12_interviews.sql`, `sql/13_market_sizing.sql`), never by hand in the data.

## Public data

| ID | Source | Issue | Severity | Rule / detection | Fix | Status |
|---|---|---|---|---|---|---|
| PUB-01 | FIES `rank11.xlsx` | Each pair of columns is an independent ranking sorted by value: a row is not a city | error | header row 3 = item, row 4 = unit; the value is in the column to the right of the city | reshaped to long format (`item, unit, rank, city, value`) | fixed, test K01 (53 rows per item) |
| PUB-02 | FIES | Some items have two columns (amount JPY and quantity g) | info | unit read from the `金額` / `数量：ｇ` header | `unit` column | fixed |
| PUB-03 | FIES | One-person households are not covered | warning | survey scope | one-person households added as an assumption with a range | open (limit) |
| PUB-04 | AJCA PDFs | Text extraction reads numbers with thousands separators and Japanese country names | warning | regex on each line, 10 numbers per country | parsed, three countries checked by hand | fixed, test K03 |
| PUB-05 | AJCA | Units differ between files (tonnes vs kg) | error | file 1 total 359,382 t vs top-24 file total 359,381,973 kg | compared after conversion | fixed, test K03 |
| PUB-06 | AJCA, Comtrade | Prices in current yen / current USD | info | - | stated on every chart; no deflation | limit |
| PUB-07 | UN Comtrade | Several years in one call return 400; 429 when too fast | info | HTTP status | one call per year, 3 s apart, cache | fixed, test K04 |
| PUB-08 | Comtrade vs AJCA | Green volumes differ by up to 1.4% | info | yearly comparison | explained: AJCA includes decaffeinated beans (HS 0901.12) | explained, test K05 |
| PUB-09 | OpenStreetMap | A store may be a node or a building outline (way) | warning | both types read; ways placed at the mean of their nodes | deduplicated on OSM id | fixed |
| PUB-10 | OpenStreetMap | `brand` tags often missing; mapping uneven by district | warning | chain = brand with a Wikidata id, or a brand on 10+ points | counts reported as "mapped points" | limit |
| PUB-11 | Overpass API | 502 even on 0.045-degree tiles in central Tokyo; very slow elsewhere | info | HTTP status | planned fallback: Geofabrik regional extracts (one download each, cached) | fixed |

## Simulated fieldwork

| ID | Event | Issue | Severity | Rule / detection | Fix | Rows | Test |
|---|---|---|---|---|---|---|---|
| AUD-01 | E2 | One auditor typed **tax-exclusive** prices (Osaka, wave 2) | error | per auditor x city x wave, share of prices ending in 8 > 50% (Japanese pre-tax list prices end in 8; after 8% tax only about 10% do). AU3 / Osaka / 2026-10: 100% vs 7-11% elsewhere | price x 1.08 for the flagged group | 787 priced lines | E2 |
| AUD-02 | E3 | Ready-to-drink sizes typed with unit `g` | error | segment RTD and unit <> ml | unit set to ml | 390 | E3 |
| AUD-03 | E3 | RTD sizes typed x10 (for example 1,850 ml for a 185 ml can) | error | size > 3 x segment median | size / 10 | 6 | E3 |
| AUD-04 | E5 | Pack size changed at the same price (Brand C ground 200 g to 180 g) | warning | same SKU, smaller size, pack price change < 1% | **not a data error**: kept, reported as shrinkflation | 61 SKUs | E5 |
| AUD-05 | E4 | Kyoto dearer than Tokyo in total, cheaper in every channel | warning | compare total and each channel in one table | report by channel; never compare city averages across different channel mixes | - | E4 |
| AUD-06 | - | Out-of-stock lines have no price | info | `out_of_stock` | excluded from price statistics | 443 | Q02 |
| AUD-07 | - | Promotions | info | `promo` | regular price used for price tracking | 765 | - |
| INT-01 | E6 | Two interviewees from the same organisation (I05, I09 in ORG04) | warning | `org_id` shared | averaged first, counted once | 2 interviews | E6 |
| INT-02 | E8 / F1 | One interviewee says the market fell 30% (I11); notes say it lost a large contract | warning | robust z-score (median absolute deviation) > 3.5 | reported as isolated, not used in the consensus | 1 | E8, F1 |
| MOD-01 | E7 | A bottom-up calibrated on FIES and validated on FIES | error | gap vs FIES = 0 by construction | kept only as a warning; validation against supply (independent) | - | E7 |

## Privacy rules applied
- No store name, address, OSM id or coordinates in published files (test P01); coordinates rounded to 0.01 degree in internal files only.
- No published group under 5 stores (test P02).
- Interviewees are codes with a generic role (test P03).
