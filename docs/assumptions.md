# Assumptions

Two kinds: (1) **sizing inputs** that no public file in this study provides (values in `data/assumptions.csv`, the single source read by the SQL and copied into the workbook input cells), and (2) **calibration of the simulation** (how the fictional fieldwork was made realistic).

## 1. Sizing inputs (low / central / high)

| Input | Central | Range | Why |
|---|---|---|---|
| Households of 2+ persons | 34.55 M | 33.5-35.6 M | 2020 Census headline (about 55.7 M private households, about 38% one-person). **Not downloaded** in this study (results page without a usable figure, e-Stat needs an account): to verify before client use |
| One-person households | 21.15 M | 20.5-21.8 M | same |
| Coffee spend of a one-person household vs a 2+ person household | 0.55 | 0.45-0.65 | FIES table used here excludes one-person households; analyst assumption |
| Re-exports and stock change, share of imports | 1% | 0-2% | small for coffee; analyst assumption |
| Share of coffee (green-bean equivalent) bought by households for home | interview consensus | interview quartiles | trade interviews (simulated), by organisation |
| Product yield, kg of product per kg of green coffee | 0.72 | 0.66-0.78 | about 0.8 for roasted coffee, about 0.4 for instant, weighted by the at-home mix |
| Gram mix at home: ground / beans / instant / stick mix / capsules | 55 / 12 / 13 / 17 / 3% | fixed | used only to turn the supply volume into value with audit prices |
| National outlets: supermarkets / convenience / drugstores / coffee specialists | 23,000 / 56,000 / 23,000 / 5,000 | see csv | order of magnitude; to replace with trade-association counts |
| Weekly units sold per listed SKU, by channel | 5.0 / 2.5 / 3.5 / 3.0 | about ±30% | the weakest input; set **before** any comparison with FIES (otherwise the bottom-up becomes circular, see E7) |
| Online share of retail for home | interview consensus | interview quartiles | trade interviews (simulated) |

## 2. Calibration of the simulated fieldwork (`src/simulate_fieldwork.py`, seed 42)

- **Price level**: price per gram by segment set so that the at-home basket is close to the FIES implicit price (JPY 3.30/g, 2023-2025) plus the 2025 increase.
- **City price factors**: FIES implicit price per city / national, shrunk halfway to 1 (Tokyo highest, Fukuoka lowest).
- **Pass-through** of the green-coffee shock (AJCA total JPY/kg +49% in 2025): partial and lagged, larger where coffee is a large part of the product cost: beans and ground +22%, capsules +12%, instant and stick mix +9%, RTD +6%.
- **Channel mix** of the sample: stratified on the OpenStreetMap frame, with a specialist-heavy Kyoto sample (to plant the Simpson effect).
- **Tax**: shelf prices include the 8% reduced consumption-tax rate; tax-exclusive list prices end in 8 (JPY 398, 598...).
- **Interviews**: 14 fictional interviews in 13 organisations, answers around the audit and import signals, with one isolated value (I11).

Nothing in the simulation is a fact about a real company, brand, store or person.
