# Retail audit form (one line per SKU)

> Template used to define the simulated audit file `data/sim/shelf_audit.csv`. Brands are fictional (`Brand A` to `Brand L`).

## Visit header

| Field | Example | Rule |
|---|---|---|
| store_id | S014 | anonymous id from the sample list |
| city / channel | Osaka / supermarket | from the sample list |
| wave | 2026-10 | |
| visit_date | 2026-10-07 | weekday, no public holiday |
| auditor | AU3 | auditor code |
| start / end time | 10:05 / 10:50 | |
| store open and accessible | yes | if no: replacement rule |

## SKU lines

| Field | Type | Rule |
|---|---|---|
| brand | text | as on pack (fictional brands in this study) |
| segment | list | beans, ground, instant, stick_mix, capsule, rtd_can, rtd_pet |
| pack_size | number | net content as printed (内容量) |
| unit | list | **g** for packaged coffee, **ml** for RTD |
| shelf_price_jpy | integer | price paid today, **tax included** (税込) |
| regular_price_jpy | integer | non-promotional price, tax included |
| promo | yes/no | promotion tag or price cut |
| out_of_stock | yes/no | tag present, facing empty: leave prices blank |
| facings | integer | number of facings |
| photo_ref | text | internal reference, never published |

## Quick checks before leaving the store
1. Tax-inclusive price copied (not the large tax-exclusive figure).
2. Units: ml for RTD.
3. Sizes in the usual range (packaged 50-500 g, RTD 180-600 ml).
4. A known SKU with a new size: keep both sizes in the notes.
