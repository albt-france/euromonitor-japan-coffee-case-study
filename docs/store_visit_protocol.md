# Store visit protocol (shelf audit, coffee)

> Document for the case study. In this repository the visits are **simulated**: no store was visited, no photo was taken.

## 1. Objective
Record, for the same stores and the same products, the shelf price, pack size, promotion and availability of coffee in two waves (October 2025 and October 2026), to measure how the green-coffee price shock reaches the shelf.

## 2. Sample
- **Frame**: real points from OpenStreetMap (supermarkets, convenience stores, drugstores, coffee shops selling beans) in Tokyo (23 wards), Osaka, Kyoto, Sapporo and Fukuoka.
- **Allocation**: stratified by city and channel, 120 stores. No published cell between 1 and 4 stores (a store must not be recognisable from a group average).
- **Same stores, same SKUs** in both waves (panel design): an SKU is store + brand + segment + original pack size.
- **Replacement rule**: if a store has closed, take the next point of the same city and channel in the random order, and log it.

## 3. Planning
- Weekdays only, no Japanese public holiday (holiday list from Nager.Date); 10:00-12:00 or 14:00-16:00, outside rush hours.
- At most 5 stores per auditor per day; one auditor per city where possible (a city effect and an auditor effect can then be confused: see the data checks in §6).
- Ask the store manager for permission when required; leave immediately if asked.

## 4. What to record (form: `retail_audit_form.md`)
- Every coffee SKU in scope: beans, ground, instant, stick mix, capsules / drip bags, RTD cans, RTD PET bottles.
- **Price including the 8% consumption tax** (税込). Japanese tags often show the tax-exclusive price in large digits: always copy the tax-inclusive figure.
- Pack size and **unit** (g for packaged coffee, ml for RTD), exactly as printed.
- Regular price and promotional price if a promotion is running; out-of-stock (empty facing with a tag); number of facings.

## 5. Photos
- Shelf photos only, **no people** in the frame (customers, staff), no faces, no screens; check before leaving.
- Photos are evidence for the price file, kept internally, never published.

## 6. Checks the same evening
- Prices: share of prices ending in 8 per auditor and day (a tax-exclusive entry is likely if most end in 8).
- Units: RTD in ml; sizes outside the usual range (for example 1,850 ml for a can) are typing errors.
- Pack size changed for a known SKU at the same price: record it (shrinkflation), do not "correct" it.
- Count of lines per store vs the previous wave (missing aisle?).

## 7. Ethics
No covert recording, no purchase or contact with staff beyond permission, no personal data. Store names stay internal; outputs use anonymous ids and channel/city only.
