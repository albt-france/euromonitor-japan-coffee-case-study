"""Matplotlib charts for the PDF (site/report/img/*.png, 200 dpi), same style as the reference case study:
white background, light grid, direct labels, one accent colour (blue) and grey for the rest.
Each image carries its data label (PUBLIC DATA, SIMULATED or PUBLIC + SIMULATED) in the top-right corner.
Every number is read from data/output (SQL results). Run from the repository root:  python src/charts.py
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from common import OUT, SITE  # noqa: E402

IMG = SITE / "report" / "img"
BLUE, GREY, RED, INK, MUTED, GRID, ORANGE, LIGHT = "#2A78D6", "#A3A19A", "#D03B3B", "#0B0B0B", "#52514E", "#E1E0D9", "#EB6834", "#C9DDF5"
plt.rcParams.update({
    "font.family": "Segoe UI", "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "figure.facecolor": "white", "axes.facecolor": "white", "legend.frameon": False,
    "axes.titlesize": 11, "axes.titleweight": "semibold", "axes.titlecolor": INK, "axes.titlelocation": "left",
})
LABEL_COLOR = {"PUBLIC DATA": "#1C5CAB", "SIMULATED": "#9A3B12", "PUBLIC + SIMULATED": "#5B3A9A"}
SIZE = (5.4, 5.3)


def save(fig, name: str, label: str) -> str:
    IMG.mkdir(parents=True, exist_ok=True)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.text(0.995, 0.995, label, ha="right", va="top", fontsize=7.5, fontweight="bold", color=LABEL_COLOR[label])
    fig.savefig(IMG / f"{name}.png", dpi=200)
    plt.close(fig)
    return name


def r(name: str) -> pd.DataFrame:
    return pd.read_csv(OUT / f"{name}.csv")


# ---------------------------------------------------------------- page 2: supply and prices (PUBLIC DATA)
def imports_origin():
    o = r("green_by_origin")
    o = o[o.year == 2025].sort_values("tonnes", ascending=False)
    top = o.head(7)
    rest = pd.DataFrame([{"country": "other origins", "tonnes": o.tonnes.iloc[7:].sum(), "share_total": o.share_total.iloc[7:].sum()}])
    total = r("green_total").set_index("year").loc[2025, "tonnes"]
    rest.loc[0, "tonnes"] += total - o.tonnes.sum()       # origins not listed by AJCA
    rest.loc[0, "share_total"] = rest.loc[0, "tonnes"] / total
    d = pd.concat([top, rest]).iloc[::-1]
    fig, ax = plt.subplots(figsize=SIZE)
    colors = [BLUE if c in ("Brazil", "Vietnam", "Colombia") else GREY for c in d.country]
    ax.barh(d.country, d.tonnes / 1000, color=colors, height=0.65)
    for y, (t, s) in enumerate(zip(d.tonnes, d.share_total)):
        ax.text(t / 1000 + 2, y, f"{t / 1000:,.0f} kt · {s * 100:.0f}%", va="center", fontsize=8.5, color=INK)
    ax.set_xlim(0, d.tonnes.max() / 1000 * 1.35)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("thousand tonnes")
    ax.set_title(f"Green coffee imports by origin, 2025 (total {total / 1000:,.0f} kt)")
    return save(fig, "imports_origin", "PUBLIC DATA")


def green_price():
    o = r("green_by_origin")
    t = r("green_total")
    years = [2010, 2020, 2023, 2024, 2025]          # the years AJCA publishes (uneven spacing)
    x = {y: i for i, y in enumerate(years)}
    fig, ax = plt.subplots(figsize=SIZE)
    for c in ("Brazil", "Vietnam", "Colombia"):
        d = o[o.country == c]
        ax.plot(d.year.map(x), d.jpy_per_kg, color=GREY, lw=1.4, marker="o", ms=3)
        ax.annotate(f"{c} ¥{d.jpy_per_kg.iloc[-1]:,.0f}", (4, d.jpy_per_kg.iloc[-1]), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=8.5, color=MUTED)
    ax.plot(t.year.map(x), t.jpy_per_kg, color=BLUE, lw=2.6, marker="o", ms=4)
    ax.annotate(f"All origins ¥{t.jpy_per_kg.iloc[-1]:,.0f}", (4, t.jpy_per_kg.iloc[-1]), xytext=(6, 9),
                textcoords="offset points", va="center", fontsize=9, color=BLUE, fontweight="bold")
    for y in (2010, 2020, 2023, 2024):
        v = t.set_index("year").loc[y, "jpy_per_kg"]
        ax.annotate(f"¥{v:,.0f}", (x[y], v), xytext=(-4, 9), textcoords="offset points", ha="right", fontsize=8.5, color=BLUE)
    ax.set_xticks(range(5), [str(y) for y in years])
    ax.set_xlim(-0.3, 5.6)
    ax.set_ylabel("JPY per kg (current yen)")
    ax.set_title("Import price of green coffee, JPY/kg (years published)")
    return save(fig, "green_price", "PUBLIC DATA")


def comtrade_index():
    c = r("comtrade")
    c = c[c.hs.astype(str).str.zfill(6) == "090111"]
    fig, ax = plt.subplots(figsize=SIZE)
    ax.axhline(100, color=GRID, lw=1)
    ax.plot(c.year, c.value_idx_2019, color=BLUE, lw=2.6, marker="o", ms=3.5)
    ax.plot(c.year, c.volume_idx_2019, color=GREY, lw=2, marker="o", ms=3.5)
    last = c.iloc[-1]
    ax.annotate(f"value (USD) {last.value_idx_2019:.0f}", (last.year, last.value_idx_2019), xytext=(6, 0), textcoords="offset points",
                va="center", color=BLUE, fontweight="bold", fontsize=9)
    ax.annotate(f"volume (kg) {last.volume_idx_2019:.0f}", (last.year, last.volume_idx_2019), xytext=(6, 0), textcoords="offset points",
                va="center", color=MUTED, fontsize=9)
    ax.set_xlim(2014.5, 2028.8)
    ax.set_ylabel("index, 2019 = 100")
    ax.set_title("Japan green coffee imports (HS 0901.11), UN Comtrade")
    return save(fig, "comtrade_index", "PUBLIC DATA")


# ---------------------------------------------------------------- page 3: demand and size
def fies_city():
    f = r("fies_coffee_city")
    cities = f[~f.is_national].sort_values("coffee_jpy", ascending=False)
    nat = f[f.is_national].iloc[0]
    d = pd.concat([cities.head(6), f[f.is_national], cities.tail(4)]).iloc[::-1]
    names = [("Japan (all cities)" if n else c) for c, n in zip(d.city, d.is_national)]
    fig, ax = plt.subplots(figsize=SIZE)
    colors = [INK if n else (BLUE if v > nat.coffee_jpy else GREY) for v, n in zip(d.coffee_jpy, d.is_national)]
    ax.barh(names, d.coffee_jpy, color=colors, height=0.65)
    for y, (v, p) in enumerate(zip(d.coffee_jpy, d.implied_jpy_per_g)):
        ax.text(v + 120, y, f"¥{v:,.0f} · ¥{p:.2f}/g", va="center", fontsize=8.5, color=INK)
    ax.set_xlim(0, d.coffee_jpy.max() * 1.38)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("JPY per household per year (2+ persons, 2023-2025 average)")
    ax.set_title("Coffee spend by city: top 6, national, bottom 4")
    return save(fig, "fies_city", "PUBLIC DATA")


def sizing():
    a = r("sizing_approaches")
    c = r("sizing_circular").iloc[0]
    fin = r("sizing_final").iloc[0]
    fig, ax = plt.subplots(figsize=SIZE)
    ax.axvspan(fin.range_low_bn, fin.range_high_bn, color=LIGHT, alpha=0.7, lw=0)
    ax.text((fin.range_low_bn + fin.range_high_bn) / 2, 3.62, f"final range ¥{fin.range_low_bn:.0f}-{fin.range_high_bn:.0f} bn",
            ha="center", fontsize=8.5, color=BLUE, fontweight="bold")
    labels = ["1. Top-down\n(FIES x households)", "2. Supply\n(imports -> home use)", "3. Bottom-up\n(audit x outlets)"]
    for i, row in enumerate(a.itertuples()):
        y = 3 - i
        ax.plot([row.value_low_bn, row.value_high_bn], [y, y], color=GREY, lw=3, solid_capstyle="round")
        ax.plot(row.value_central_bn, y, "o", color=BLUE, ms=9)
        ax.text(row.value_central_bn, y + 0.22, f"{row.value_central_bn:.0f}", ha="center", fontsize=9, fontweight="bold", color=INK)
        ax.text(row.value_low_bn, y - 0.3, f"{row.value_low_bn:.0f}", ha="center", fontsize=8, color=MUTED)
        ax.text(row.value_high_bn, y - 0.3, f"{row.value_high_bn:.0f}", ha="center", fontsize=8, color=MUTED)
    ax.plot(c.circular_value_bn, 0, "x", color=RED, ms=10, mew=2.5)
    ax.text(c.circular_value_bn + 12, 0, f"E7 circular {c.circular_value_bn:.0f}: do not use\n(= FIES by construction)",
            va="center", fontsize=8.5, color=RED)
    ax.set_yticks([3, 2, 1, 0], labels + ["E7 bottom-up\ncalibrated on FIES"])
    ax.set_ylim(-0.6, 3.9)
    ax.set_xlim(min(a.value_low_bn) - 30, max(a.value_high_bn) + 30)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("JPY bn, 2025, retail value incl. tax (dot = central, line = low-high)")
    ax.set_title("Coffee for home: three sizings and their overlap")
    return save(fig, "sizing", "PUBLIC + SIMULATED")


# ---------------------------------------------------------------- page 4: shelf audit (SIMULATED)
def passthrough():
    s = r("price_change_group").iloc[::-1]
    g = r("green_total").set_index("year").loc[2025, "price_change_vs_prev"]
    fig, ax = plt.subplots(figsize=SIZE)
    colors = [BLUE if x == "beans and ground" else GREY for x in s.segment_group]
    ax.barh(s.segment_group, s.median_change_per_unit * 100, color=colors, height=0.6)
    for y, v in enumerate(s.median_change_per_unit):
        ax.text(v * 100 + 1, y, f"+{v * 100:.0f}%", va="center", fontsize=9.5, fontweight="bold", color=INK)
    ax.axvline(g * 100, color=ORANGE, lw=1.6, ls="--")
    ax.text(g * 100 - 1, -0.55, f"green coffee import price\n2024->2025: +{g * 100:.0f}% (AJCA)", ha="right", fontsize=8.5, color=ORANGE)
    ax.set_xlim(0, g * 100 * 1.12)
    ax.set_ylim(-0.9, len(s) - 0.4)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("median change per g or ml, same SKU, Oct 2025 -> Oct 2026")
    ax.set_title("E1 · Pass-through is largest for beans and ground")
    return save(fig, "passthrough", "PUBLIC + SIMULATED")


def simpson():
    d = r("simpson")
    order = ["supermarket", "convenience", "coffee_specialist", "all channels"]
    d = d[d.channel.isin(order)]
    fig, ax = plt.subplots(figsize=SIZE)
    for j, city in enumerate(["Tokyo", "Kyoto"]):
        x = [order.index(c) + (j - 0.5) * 0.36 for c in d[d.city == city].channel]
        v = d[d.city == city].mean_jpy_per_g
        ax.bar(x, v, width=0.34, color=GREY if city == "Tokyo" else BLUE, label=city)
        for xi, vi in zip(x, v):
            ax.text(xi, vi + 0.1, f"{vi:.2f}", ha="center", fontsize=8.5, color=INK)
    ax.set_xticks(range(len(order)), ["supermarket", "convenience", "coffee\nspecialist", "ALL\nCHANNELS"])
    ax.axvline(2.5, color=GRID, lw=1)
    ax.legend(loc="upper left")
    ax.set_ylabel("mean JPY per g, beans and ground, Oct 2025")
    ax.set_title("E4 · Kyoto cheaper in each channel, dearer in total")
    return save(fig, "simpson", "SIMULATED")


def e2_osaka():
    d = r("city_change_e2")
    fig, ax = plt.subplots(figsize=SIZE)
    x = range(len(d))
    ax.bar([i - 0.18 for i in x], d.change_before_fix * 100, width=0.34, color=[RED if c == "Osaka" else GREY for c in d.city], label="as typed")
    ax.bar([i + 0.18 for i in x], d.change_after_fix * 100, width=0.34, color=BLUE, label="after the x1.08 fix")
    for i, (b, a) in enumerate(zip(d.change_before_fix, d.change_after_fix)):
        ax.text(i - 0.18, b * 100 + 0.4, f"{b * 100:.0f}%", ha="center", fontsize=8.5, color=RED if d.city.iloc[i] == "Osaka" else MUTED)
        ax.text(i + 0.18, a * 100 + 0.4, f"{a * 100:.0f}%", ha="center", fontsize=8.5, color=BLUE)
    ax.set_xticks(list(x), d.city)
    ax.set_ylim(0, 28)
    ax.legend(loc="upper left", ncol=2)
    ax.set_ylabel("median pack price change, beans and ground (%)")
    ax.set_title("E2 · Osaka looked cheaper: one auditor typed pre-tax prices")
    return save(fig, "e2_osaka", "SIMULATED")


# ---------------------------------------------------------------- page 5: interviews (SIMULATED)
def interviews():
    f = r("interview_flags").sort_values("value_growth_pct")
    cons = r("interview_consensus").set_index("metric").loc["value_growth_pct", "consensus_by_org"]
    fig, ax = plt.subplots(figsize=SIZE)
    ax.axvline(cons, color=BLUE, lw=1.5)
    ax.text(cons + 1, len(f) + 0.05, f"consensus +{cons:.1f}% (12 organisations)", ha="left", color=BLUE, fontsize=8.5, fontweight="bold")
    ax.set_ylim(-0.7, len(f) + 0.7)
    for y, row in enumerate(f.itertuples()):
        col = RED if row.isolated_value else (ORANGE if "+" in row.interviews else GREY)
        ax.plot(row.value_growth_pct, y, "o", color=col, ms=8)
        lab = f"{row.interviews} · {row.org_type.split(' (')[0]}"
        if row.isolated_value:
            lab += " · ISOLATED: lost a contract, not used"
        elif "+" in row.interviews:
            lab += " · same company, counted once"
        ax.text(row.value_growth_pct + 2.2, y, lab, va="center", ha="left", fontsize=7.6, color=col if col != GREY else MUTED)
    ax.set_yticks([])
    ax.set_xlim(-34, 62)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("expected market value growth, 2026 vs 2025 (%)")
    ax.set_title("Trade interviews: one isolated value, one double count")
    return save(fig, "interviews", "SIMULATED")


def build_all() -> list[str]:
    return [f() for f in (imports_origin, green_price, comtrade_index, fies_city, sizing, passthrough, simpson, e2_osaka, interviews)]


if __name__ == "__main__":
    print("charts:", ", ".join(build_all()))
