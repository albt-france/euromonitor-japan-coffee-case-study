# Market sizing method

**Market** = coffee bought by households for home use in Japan (beans, ground, instant, stick mix, capsules), **retail value including the 8% consumption tax**, year 2025. Ready-to-drink coffee is reported apart (FIES "coffee beverages": JPY 5,704 per household of 2+ persons).

Three approaches, each independent of the others for its key input, each with a low / central / high case. Inputs: `data/assumptions.csv` (analyst assumptions) and the interview quartiles. Code: `sql/13_market_sizing.sql`; the same formulas are in the Excel model (`excel/japan_coffee_market_model.xlsx`, sheet Sizing), which is recalculated and compared with SQL (test X01).

## 1. Top-down (demand)
```
value (JPY bn) = (households 2+ + one-person households x spend ratio) x FIES coffee spend per household / 1,000
volume (kt)    = same households x FIES grams per household / 1,000
```
- FIES 2023-2025: JPY 8,389 and 2,544 g per household of 2+ persons (JPY 3.30/g).
- Households: 34.55 M (2+ persons) and 21.15 M (one person), census headlines to verify; spend ratio 0.55 (0.45-0.65).
- Result: JPY 387 bn (358-418), 117 kt. Reads low for 2025 because FIES averages 2023-2025 prices.

## 2. Supply (imports to home use)
```
volume (kt)    = green-bean equivalent supply x (1 - re-exports) x share bought for home x product yield / 1,000
value (JPY bn) = volume (kt) x basket price (JPY/g)
```
- Supply 2025: 359,382 t green + 7,566 t (roasted) + 41,681 t (instant), in green-bean equivalent (AJCA) = 408,629 t.
- Share bought by households for home: interview consensus 34.2% (33.0-35.3%); yield 0.72 (0.66-0.78).
- Basket price: audit medians by segment (October 2025) weighted by the at-home gram mix = JPY 4.10/g.
- Result: JPY 408 bn (365-451), 100 kt.

## 3. Bottom-up (shelf audit)
```
value (JPY bn) = sum over channels [outlets x SKUs listed x weekly units per SKU x average pack price] x 52 / 1e9 / (1 - online share)
```
- SKUs listed and pack prices from the audit (wave 1, at-home segments); outlets and weekly units are assumptions set **before** any comparison with FIES; online share from interviews (14.5%).
- Result: JPY 380 bn (225-568), 109 kt. The widest range: rate of sale and outlet counts drive it.

## Triangulation
- Central values within 7% of each other; the final range is the span of the three central values, rounded to JPY 10 bn: **JPY 380-410 bn**, central JPY 392 bn; volume 100-118 kt.
- The cross-check uses the **supply** approach, which shares no key input with the other two.
- **E7 (circular validation)**: scaling the bottom-up rate of sale by 1.019 makes it equal FIES exactly; "validating" it on FIES then proves nothing. It is kept as a warning and excluded.
- Indicative 2026: central x (1 + interview value growth +11.5%) = about JPY 437 bn; for planning only.

## What would tighten the range
1. Census household tables (counts by size) and the FIES one-person household tables.
2. Store counts from trade associations (supermarkets, convenience stores, drugstores).
3. Sell-out data from two retailers to replace the assumed rate of sale.
4. A third audit wave (April 2027) to see whether prices keep rising or stabilise.
