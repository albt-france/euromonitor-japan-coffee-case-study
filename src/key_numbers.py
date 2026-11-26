"""Compute every headline number ONCE and write data/output/key_numbers.json (read by the PDF, the dashboard and the
README check). Run from the repository root after src/run_sql.py:  python src/key_numbers.py
"""
from __future__ import annotations

import pandas as pd

from common import OUT, save_key_numbers

g = pd.read_csv(OUT / "green_total.csv").set_index("year")
o = pd.read_csv(OUT / "green_by_origin.csv")
f = pd.read_csv(OUT / "fies_summary.csv").iloc[0]
seg = pd.read_csv(OUT / "price_change_group.csv").set_index("segment_group")
fin = pd.read_csv(OUT / "sizing_final.csv").iloc[0]
ct = pd.read_csv(OUT / "comtrade.csv")
cons = pd.read_csv(OUT / "interview_consensus.csv").set_index("metric")

brazil = o[(o.country == "Brazil") & (o.year == 2025)].iloc[0]
green11 = ct[(ct.hs.astype(str).str.zfill(6) == "090111") & (ct.year == 2025)].iloc[0]
pct = lambda x: f"{x * 100:+.0f}%"  # noqa: E731

save_key_numbers({
    "kpi1_market_range": f"JPY {fin.range_low_bn:.0f}-{fin.range_high_bn:.0f} bn",
    "kpi2_green_price": pct(g.loc[2025, "price_change_vs_prev"]),
    "kpi3_shelf_beans_ground": pct(seg.loc["beans and ground", "median_change_per_unit"]),
    "kpi4_city_ratio": f"{f.top_bottom_ratio:.2f}x",
    "brazil_price": pct(brazil.price_change_vs_prev),
    "fies_price_per_g": f"JPY {f.national_jpy_per_g:.2f}/g",
    "green_volume_2025": f"{g.loc[2025, 'tonnes']:,.0f} t",
    "comtrade_volume_vs_2019": pct(green11.volume_idx_2019 / 100 - 1),
    "comtrade_value_vs_2019": pct(green11.value_idx_2019 / 100 - 1),
    "rtd_shelf": pct(seg.loc["ready-to-drink (RTD)", "median_change_per_unit"]),
    "interview_value_growth": f"{cons.loc['value_growth_pct', 'consensus_by_org']:+.1f}%",
    "market_central": f"JPY {fin.central_bn:.0f} bn",
})
print(open(OUT / "key_numbers.json", encoding="utf-8").read())
