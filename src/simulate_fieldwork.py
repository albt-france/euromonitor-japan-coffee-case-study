"""SIMULATED fieldwork (seed 42): 2 shelf-audit waves (Oct 2025, Oct 2026) in 120 real OSM points and 14 trade interviews.

Everything here is fictional: brands are 'Brand A'..'Brand L', stores are anonymous ids S001..S120 (city and channel
only), interviewees are codes I01..I14 with a generic role. Calibrated on public data (docs/assumptions.md):
  * price per gram around the FIES implicit coffee price (JPY 3.30/g, households of 2+ persons, 2023-2025);
  * city price factors = FIES implicit price per city / national, shrunk halfway to 1;
  * partial, lagged pass-through of the green-coffee price shock seen in AJCA imports (2024 -> 2025).
Eight hidden events are planted (list in data/_hidden_truth.csv, local only, never published).
Outputs: data/sim/store_frame.csv, shelf_audit.csv, interviews.csv, visit_plan.csv
Run from the repository root:  python src/simulate_fieldwork.py
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from common import DATA, PUBLIC, SIM

sys.stdout.reconfigure(encoding="utf-8")
rng = np.random.default_rng(42)
SIM.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------ 1. store sample (stratified by city x channel)
ALLOC = {"Tokyo": {"supermarket": 13, "convenience": 13, "drugstore": 9, "coffee_specialist": 5},
         "Osaka": {"supermarket": 8, "convenience": 7, "drugstore": 5, "coffee_specialist": 5},
         "Kyoto": {"supermarket": 5, "convenience": 5, "drugstore": 0, "coffee_specialist": 10},  # E4: specialist-heavy
         "Sapporo": {"supermarket": 7, "convenience": 6, "drugstore": 5, "coffee_specialist": 0},
         "Fukuoka": {"supermarket": 6, "convenience": 6, "drugstore": 5, "coffee_specialist": 0}}
frame = pd.read_csv(PUBLIC / "osm_points_anon.csv")
picked = []
for city, alloc in ALLOC.items():
    for ch, n in alloc.items():
        if n:
            pool = frame[(frame.city == city) & (frame.channel == ch)]
            picked.append(pool.sample(n=n, random_state=int(rng.integers(1e9))))
stores = pd.concat(picked).reset_index(drop=True)
stores["store_id"] = [f"S{i:03d}" for i in range(1, len(stores) + 1)]
stores["store_type"] = np.where(stores["is_chain"], "chain outlet", "independent")
AUD = {"Osaka": "AU3", "Kyoto": "AU2", "Sapporo": "AU4", "Fukuoka": "AU4"}
stores["auditor"] = [AUD.get(c, "AU1" if i % 2 else "AU2") for i, c in enumerate(stores.city)]
stores[["store_id", "point_id", "city", "channel", "store_type", "auditor"]].to_csv(SIM / "store_frame.csv", index=False)

# ------------------------------------------------------------------ 2. visit plan (weekdays, no public holiday)
hol = set(pd.read_csv(PUBLIC / "japan_holidays.csv")["date"])
plan = []
for wave, start in (("2025-10", "2025-10-01"), ("2026-10", "2026-10-01")):
    days = [d for d in pd.bdate_range(start, periods=23) if d.strftime("%Y-%m-%d") not in hol and d.month == 10]
    for aud, grp in stores.groupby("auditor"):
        for k, sid in enumerate(grp.store_id):
            plan.append({"wave": wave, "store_id": sid, "auditor": aud, "visit_date": days[k // 5].strftime("%Y-%m-%d")})
plan = pd.DataFrame(plan)
plan.to_csv(SIM / "visit_plan.csv", index=False)

# ------------------------------------------------------------------ 3. assortment and prices
LINES = {"supermarket": {"beans": 5, "ground": 16, "instant": 9, "stick_mix": 9, "capsule": 3, "rtd_can": 9, "rtd_pet": 9},
         "convenience": {"ground": 2, "instant": 2, "stick_mix": 3, "rtd_can": 8, "rtd_pet": 10},
         "drugstore": {"beans": 1, "ground": 7, "instant": 6, "stick_mix": 6, "capsule": 1, "rtd_can": 4, "rtd_pet": 5},
         "coffee_specialist": {"beans": 16, "ground": 6, "capsule": 1}}
BASE = {"beans": 4.0, "ground": 2.9, "instant": 9.0, "stick_mix": 1.25, "capsule": 7.0, "rtd_can": 0.62, "rtd_pet": 0.30}
FORMATS = {"beans": [200, 250, 500], "ground": [180, 200, 320, 400], "instant": [65, 80, 120], "stick_mix": [140, 280, 420],
           "capsule": [56, 90], "rtd_can": [185, 260], "rtd_pet": [500, 600]}
REF = {s: f[len(f) // 2] for s, f in FORMATS.items()}
BRANDS = {"A": (1.00, "ground instant stick_mix rtd_can"), "B": (1.10, "ground beans capsule"), "C": (0.95, "ground instant"),
          "D": (0.90, "instant stick_mix"), "E": (1.00, "rtd_can rtd_pet"), "F": (0.95, "rtd_pet rtd_can"),
          "G": (1.35, "beans ground"), "H": (0.80, "ground instant rtd_pet"), "I": (1.20, "capsule beans"),
          "J": (0.85, "stick_mix instant"), "K": (1.50, "beans"), "L": (1.40, "ground beans")}
SPECIALIST_BRANDS = {"B", "G", "I", "K", "L"}
CHANNEL_F = {"supermarket": 1.0, "convenience": 1.2, "drugstore": 0.93, "coffee_specialist": 1.7}
PASS = {"beans": 0.22, "ground": 0.22, "instant": 0.09, "stick_mix": 0.09, "capsule": 0.12, "rtd_can": 0.06, "rtd_pet": 0.06}  # E1
fies = pd.read_csv(PUBLIC / "fies_beverages_long.csv")
cof = fies[fies.item == "coffee"].pivot_table(index="city", columns="unit", values="value")
ppg = cof["JPY"] / cof["g"]
CITY_F = {c: 1 + 0.5 * (ppg[k] / ppg["Japan (national)"] - 1) for c, k in
          {"Tokyo": "Tokyo (23 wards)", "Osaka": "Osaka", "Kyoto": "Kyoto", "Sapporo": "Sapporo", "Fukuoka": "Fukuoka"}.items()}
CITY_F["Kyoto"] = min(CITY_F["Kyoto"], 0.92 * CITY_F["Tokyo"])  # keeps Kyoto cheaper than Tokyo in every channel (E4)


def charm(x: float) -> int:
    """Tax-exclusive list prices end in 8 (JPY 398, 598, 1,278...), as on Japanese shelf tags."""
    return int(max(round(x / 10) * 10 - 2, 58))


rows = []
for s in stores.itertuples():
    for seg, n in LINES[s.channel].items():
        brands = [b for b, (_, segs) in BRANDS.items() if seg in segs.split()
                  and (b in SPECIALIST_BRANDS if s.channel == "coffee_specialist" else b not in {"K", "L"})]
        combos = [(b, f) for b in brands for f in FORMATS[seg]]
        if seg == "ground" and s.channel in ("supermarket", "drugstore"):
            must = [("C", 200)]  # E5: Brand C 200 g pack is listed in every supermarket and drugstore
        else:
            must = []
        rest = [c for c in combos if c not in must]
        take = must + [rest[i] for i in rng.choice(len(rest), size=min(n, len(rest)) - len(must), replace=False)]
        for b, f in take:
            p = (BASE[seg] * CHANNEL_F[s.channel] * CITY_F[s.city] * BRANDS[b][0] * (f / REF[seg]) ** -0.15
                 * rng.lognormal(0, 0.07) * f)
            ex1 = charm(p / 1.08)
            ex2 = ex1 if (b == "C" and seg == "ground" and f == 200) else charm(ex1 * (1 + PASS[seg]) * rng.lognormal(0, 0.03))
            f2 = 180 if (b == "C" and seg == "ground" and f == 200) else f   # E5 shrinkflation
            sku = f"{s.store_id}-{b}-{seg}-{f}"
            for wave, ex, fmt in (("2025-10", ex1, f), ("2026-10", ex2, f2)):
                promo = rng.random() < 0.10
                oos = rng.random() < (0.05 if s.channel != "convenience" else 0.08)
                shelf = round(ex * 1.08)
                if promo:
                    shelf = round(charm(ex * 0.85) * 1.08)
                rows.append({"sku_id": sku, "store_id": s.store_id, "city": s.city, "channel": s.channel,
                             "wave": wave, "auditor": s.auditor, "brand": f"Brand {b}", "segment": seg,
                             "pack_size": fmt, "unit": "ml" if seg.startswith("rtd") else "g",
                             "shelf_price_jpy": None if oos else shelf, "regular_price_jpy": None if oos else round(ex * 1.08),
                             "promo": promo and not oos, "out_of_stock": oos, "facings": int(rng.integers(1, 7)),
                             "_ex": ex})
audit = pd.DataFrame(rows)

# E2: auditor AU3 types TAX-EXCLUSIVE prices in Osaka in wave 2 (shelf tags show both)
m2 = (audit.auditor == "AU3") & (audit.wave == "2026-10") & audit.shelf_price_jpy.notna()
audit.loc[m2, "regular_price_jpy"] = audit.loc[m2, "_ex"]
audit.loc[m2 & ~audit.promo, "shelf_price_jpy"] = audit.loc[m2 & ~audit.promo, "_ex"]
audit.loc[m2 & audit.promo, "shelf_price_jpy"] = (audit.loc[m2 & audit.promo, "shelf_price_jpy"] / 1.08).round()
# E3: RTD sizes typed with unit 'g' by AU4 in wave 1, and 6 RTD lines with a size typed x10
m3 = audit.segment.str.startswith("rtd") & (audit.auditor == "AU4") & (audit.wave == "2025-10")
audit.loc[m3, "unit"] = "g"
x10 = audit[audit.segment.str.startswith("rtd") & audit.shelf_price_jpy.notna()].sample(6, random_state=7).index
audit.loc[x10, "pack_size"] = audit.loc[x10, "pack_size"] * 10
audit = audit.drop(columns="_ex")
audit.insert(0, "line_id", [f"L{i:05d}" for i in range(1, len(audit) + 1)])
audit.to_csv(SIM / "shelf_audit.csv", index=False)

# ------------------------------------------------------------------ 4. trade interviews (14, fictional)
# value / volume growth 2026 vs 2025 (%), expected shelf price rise (%), share of coffee volume (green-bean equivalent)
# bought by households in retail for home use (%), online share of that retail (%)
IV = [("I01", "ORG01", "green coffee importer", "trading desk manager", 12, -3, 18, 34, 14, "high",
       "Green prices stayed high through 2025; roasters passed costs on in steps."),
      ("I02", "ORG02", "national coffee roaster", "sales manager, retail accounts", 10, -4, 20, 36, 15, "high",
       "Two list-price rises since 2025; some pack sizes reviewed."),
      ("I03", "ORG03", "supermarket chain", "category buyer, beverages", 9, -5, 17, 33, 12, "medium",
       "Shoppers trade down to private label and larger ground packs."),
      ("I04", "ORG05", "convenience-store chain", "category manager, drinks", 7, -2, 8, 32, 10, "medium",
       "Canned and PET coffee prices rose less than packaged coffee."),
      ("I05", "ORG04", "beverage manufacturer (RTD and instant)", "sales director", 15, 1, 12, 38, 16, "medium",
       "RTD bottles growing; instant stable."),
      ("I06", "ORG06", "drugstore chain", "buyer, food and drinks", 11, -3, 16, 35, 13, "medium",
       "Drugstores gain coffee share with low shelf prices."),
      ("I07", "ORG07", "specialty roaster", "owner-manager", 14, -6, 25, 30, 20, "low",
       "Single-origin beans hit hardest by green prices."),
      ("I08", "ORG08", "industry association", "statistics officer", 11, -3, 18, 35, 14, "high",
       "Import volumes flat; values up sharply in 2025."),
      ("I09", "ORG04", "beverage manufacturer (RTD and instant)", "product manager", 17, 0, 13, 37, 17, "medium",
       "Same company as another interviewee (different department)."),
      ("I10", "ORG09", "cafe chain", "purchasing manager", 13, -4, 19, 34, 12, "medium",
       "Menu prices raised twice; retail beans sold in shops."),
      ("I11", "ORG10", "food distributor (wholesaler)", "regional sales manager", -30, -32, 15, 31, 10, "low",
       "Lost a major retail contract in 2026; own volumes down sharply."),
      ("I12", "ORG11", "e-commerce marketplace", "category lead, food", 14, -1, 17, 36, 22, "medium",
       "Online coffee subscriptions growing."),
      ("I13", "ORG12", "office and vending coffee operator", "operations manager", 9, -4, 14, 33, 11, "medium",
       "Office demand still below 2019."),
      ("I14", "ORG13", "instant coffee packer", "key account manager", 12, -3, 10, 35, 15, "medium",
       "Instant prices rose less than roast and ground.")]
cols = ["interview_id", "org_id", "org_type", "role", "value_growth_pct", "volume_growth_pct", "shelf_price_rise_pct",
        "home_retail_share_pct", "online_share_pct", "confidence", "notes"]
iv = pd.DataFrame(IV, columns=cols)
d26 = [d for d in pd.bdate_range("2026-10-19", "2026-11-20") if d.strftime("%Y-%m-%d") not in hol]
iv.insert(4, "interview_date", [d26[i + i // 2].strftime("%Y-%m-%d") for i in range(len(iv))])
iv.insert(5, "mode", ["video call" if i % 3 else "phone (cold call)" for i in range(len(iv))])
iv.to_csv(SIM / "interviews.csv", index=False)

# ------------------------------------------------------------------ 5. hidden truth (local only, removed before push)
truth = pd.DataFrame([
    ("E1", "price per gram wave 2 vs wave 1: beans/ground +22%, instant and stick mix +9%, capsules +12%, RTD +6%"),
    ("E2", "AU3, Osaka, wave 2: tax-exclusive prices typed (shelf price / 1.08)"),
    ("E3", f"RTD unit typed 'g' by AU4 in wave 1 ({int(m3.sum())} lines); 6 RTD sizes x10: {', '.join(audit.loc[x10, 'line_id'])}"),
    ("E4", "Kyoto: higher average price per gram than Tokyo in total, lower in every channel (specialist-heavy sample)"),
    ("E5", "Brand C ground 200 g -> 180 g in wave 2 at the same price (+11.1% per gram)"),
    ("E6", "I05 and I09 are from the same organisation ORG04"),
    ("E7", "bottom-up model calibrated on FIES then validated on FIES = circular"),
    ("E8", "I11 (-30%) is an isolated value explained by a lost contract (F1: must not enter the consensus)")],
    columns=["event", "truth"])
truth.to_csv(DATA / "_hidden_truth.csv", index=False)
print("stores", len(stores), "| audit", audit.shape, "| interviews", len(iv), "| visits", len(plan),
      "| city factors", {k: round(v, 3) for k, v in CITY_F.items()})
