"""Build excel/japan_coffee_market_model.xlsx: the sizing tool, with real formulas.

Sheets: README, FIES (long format), Imports, Audit (cleaned, Excel table), Sizing (3 approaches, coloured input
cells), Sensitivity, Triangulation, Checks (formula checks that turn green). The workbook is recalculated with Excel
(or LibreOffice), read back, and compared with the SQL results -> data/output/workbook_check.csv (test X01).
Run from the repository root after src/run_sql.py:  python src/build_workbook.py
"""
from __future__ import annotations

import sys

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.formula import ArrayFormula
from openpyxl.worksheet.table import Table, TableStyleInfo

from common import COMPANY, DATA, FOOT, OUT, PUBLIC, ROOT
from xlsx_kit import BOLD, WRAP, header, recalc, scrub_metadata

sys.stdout.reconfigure(encoding="utf-8")
XLSX = ROOT / "excel" / "japan_coffee_market_model.xlsx"
INPUT = PatternFill("solid", fgColor="FFF2CC")   # input cells
LINK = PatternFill("solid", fgColor="E3EEFB")    # values pulled from data sheets
OUTF = PatternFill("solid", fgColor="E1F4EC")    # results
GREEN, RED = PatternFill("solid", fgColor="C6EFCE"), PatternFill("solid", fgColor="FFC7CE")
COLS = {"low": "B", "central": "C", "high": "D"}

fies = pd.read_csv(PUBLIC / "fies_beverages_long.csv")
green = pd.read_csv(PUBLIC / "ajca_green_by_country.csv")
notes = pd.read_json(PUBLIC / "ajca_notes.json", typ="series")
comtrade = pd.read_csv(OUT / "comtrade.csv")
audit = pd.read_csv(OUT / "audit_clean.csv")
inputs = pd.read_csv(OUT / "sizing_inputs.csv").set_index("param")
ai = pd.read_csv(OUT / "sizing_audit_inputs.csv").set_index("channel")
appr = pd.read_csv(OUT / "sizing_approaches.csv")
final = pd.read_csv(OUT / "sizing_final.csv").iloc[0]
assump = pd.read_csv(DATA / "assumptions.csv").set_index("param")

wb = Workbook()
# ------------------------------------------------------------------ README
ws = wb.active
ws.title = "README"
ws.column_dimensions["A"].width = 120
for line in [
    "Coffee in Japan - household coffee-for-home market model (2025)", "",
    "Purpose: size the market three independent ways and compare them (triangulation).",
    "Market = coffee bought by households for home (beans, ground, instant, stick mix, capsules), retail value incl. 8% tax.",
    "", "How to use:",
    "1. Change the yellow input cells on the Sizing sheet (low / central / high). Blue cells are pulled from the data sheets.",
    "2. Results (green) recalculate: Sizing (3 approaches), Sensitivity (one input at a time), Triangulation (final range).",
    "3. The Checks sheet must stay all PASS.", "",
    "Sources (read 2026-11-26): Statistics Bureau of Japan FIES 2023-2025 (households of 2+ persons); All Japan Coffee Association",
    "import statistics (from Ministry of Finance trade statistics); UN Comtrade; OpenStreetMap (ODbL). Details: docs/sources.md.",
    "SIMULATED: the Audit sheet (fictional brands A-L, anonymous stores) and the interview-based inputs. Not real company data.",
    f"No figure in this workbook comes from {COMPANY} or its databases.", "", FOOT]:
    ws.append([line])
ws["A1"].font = Font(bold=True, size=14)

# ------------------------------------------------------------------ FIES
ws = wb.create_sheet("FIES")
header(ws, ["item_jp", "item", "unit", "rank", "city_jp", "city", "value"], [16, 26, 6, 6, 12, 20, 10])
for r in fies[["item_jp", "item", "unit", "rank", "city_jp", "city", "value"]].itertuples(index=False):
    ws.append(list(r))
ws.add_table(Table(displayName="tFIES", ref=f"A1:G{len(fies) + 1}", tableStyleInfo=TableStyleInfo(name="TableStyleLight1")))

# ------------------------------------------------------------------ Imports
ws = wb.create_sheet("Imports")
header(ws, ["country", "year", "tonnes", "jpy_per_kg", "value_jpy_bn"], [20, 8, 12, 12, 14])
for i, r in enumerate(green.itertuples(index=False), start=2):
    ws.append([r.country, r.year, r.tonnes, r.jpy_per_kg, f"=C{i}*D{i}/1000000"])
n = len(green) + 1
ws["H1"], ws["H2"], ws["H3"] = "AJCA notes: green-bean equivalent 2025 (t)", "roasted coffee", "instant coffee"
ws["I2"], ws["I3"] = float(notes["roasted_gbe_t_2025"]), float(notes["instant_gbe_t_2025"])
ws["H4"], ws["I4"] = "green coffee (total)", '=SUMIFS(C:C,A:A,"Total",B:B,2025)'
ws["H5"], ws["I5"] = "total supply, green-bean equivalent", "=SUM(I2:I4)"
ws["H7"], ws["I7"] = "green JPY/kg change 2024 -> 2025", '=SUMIFS(D:D,A:A,"Total",B:B,2025)/SUMIFS(D:D,A:A,"Total",B:B,2024)-1'
ws["H8"], ws["I8"] = "Brazil JPY/kg change 2024 -> 2025", '=SUMIFS(D:D,A:A,"Brazil",B:B,2025)/SUMIFS(D:D,A:A,"Brazil",B:B,2024)-1'
for c in ("I7", "I8"):
    ws[c].number_format = "0.0%"
ws.column_dimensions["H"].width = 42
ws["H10"] = "UN Comtrade, Japan imports (USD, kg)"
ws["H10"].font = BOLD
ws.append([])
r0 = 11
for j, h in enumerate(["year", "hs", "usd_m", "kt", "usd_per_kg"]):
    ws.cell(r0, 8 + j, h).font = BOLD
for k, r in enumerate(comtrade.itertuples(index=False), start=r0 + 1):
    ws.cell(k, 8, r.year), ws.cell(k, 9, str(r.hs).zfill(6)), ws.cell(k, 10, r.usd_m), ws.cell(k, 11, r.kt)
    ws.cell(k, 12, f"=J{k}/K{k}")

# ------------------------------------------------------------------ Audit (cleaned, SIMULATED)
ws = wb.create_sheet("Audit")
acols = ["line_id", "store_id", "city", "channel", "wave", "brand", "segment", "pack_size", "unit",
         "regular_price_jpy", "promo", "out_of_stock", "price_per_unit", "at_home"]
header(ws, acols, [9, 8, 10, 18, 9, 9, 11, 9, 5, 12, 7, 9, 11, 8])
for r in audit[acols].itertuples(index=False):
    ws.append([None if pd.isna(v) else (bool(v) if isinstance(v, bool) else v) for v in r])
NA = len(audit) + 1
ws.add_table(Table(displayName="tAudit", ref=f"A1:N{NA}", tableStyleInfo=TableStyleInfo(name="TableStyleLight1")))
rng = lambda col: f"Audit!${col}$2:${col}${NA}"  # noqa: E731

# ------------------------------------------------------------------ Sizing
ws = wb.create_sheet("Sizing")
for c, w in zip("ABCDEF", [52, 14, 14, 14, 22, 70]):
    ws.column_dimensions[c].width = w
ws.append(["Household coffee-for-home market, Japan 2025 (JPY bn, retail incl. tax)", "low", "central", "high", "unit", "source / note"])
for c in ws[1]:
    c.font = BOLD
row = {}


def put(key, label, vals, unit, note, fill):
    """vals: dict scenario -> value or formula (use {c} for the column letter of the same scenario)."""
    r = ws.max_row + 1
    ws.cell(r, 1, label)
    for s, col in COLS.items():
        v = vals[s] if isinstance(vals, dict) else vals
        cell = ws[f"{col}{r}"]
        cell.value = v.format(c=col, **{k: f"{col}{x}" for k, x in row.items()}) if isinstance(v, str) else v
        cell.fill = fill
    ws.cell(r, 5, unit), ws.cell(r, 6, note)
    row[key] = r


def section(t):
    ws.append([])
    ws.append([t])
    ws.cell(ws.max_row, 1).font = BOLD


def inp(key, label, unit, note):
    put(key, label, {s: float(inputs.loc[key, s]) for s in COLS}, unit, note, INPUT)


section("Public data (blue = pulled from data sheets)")
put("fies_jpy", "FIES coffee spend per 2+ person household", '=SUMIFS(FIES!G:G,FIES!B:B,"coffee",FIES!C:C,"JPY",FIES!F:F,"Japan (national)")',
    "JPY / household / yr", "FIES 2023-2025 average, households of 2+ persons", LINK)
put("fies_g", "FIES coffee quantity per 2+ person household", '=SUMIFS(FIES!G:G,FIES!B:B,"coffee",FIES!C:C,"g",FIES!F:F,"Japan (national)")',
    "g / household / yr", "idem", LINK)
put("gbe", "Coffee supply 2025, green-bean equivalent", "=Imports!$I$5", "tonnes", "AJCA: green + roasted and instant converted", LINK)
section("Top-down inputs (yellow = change me)")
inp("hh_2plus_m", "Households of 2+ persons", "million", assump.loc["hh_2plus_m", "basis"])
inp("hh_single_m", "One-person households", "million", assump.loc["hh_single_m", "basis"])
inp("single_spend_ratio", "Spend of a one-person household vs 2+ person", "ratio", assump.loc["single_spend_ratio", "basis"])
section("Supply inputs")
inp("reexport_share", "Re-exports and stock change", "share", assump.loc["reexport_share", "basis"])
inp("home_retail_share", "Share of coffee bought by households for home", "share", "Trade interviews (SIMULATED): consensus by organisation, quartiles")
inp("product_yield", "Product yield (kg product per kg green)", "ratio", assump.loc["product_yield", "basis"])
segs = ["ground", "beans", "instant", "stick_mix", "capsule"]
for sgm in segs:
    put(f"med_{sgm}", f"Audit median price, {sgm} (Oct 2025)",
        f'=MEDIAN(IF(({rng("G")}="{sgm}")*({rng("E")}="2025-10")*({rng("M")}<>""),{rng("M")}))', "JPY / g", "Audit sheet (SIMULATED)", LINK)
    put(f"share_{sgm}", f"Gram mix at home, {sgm}", float(assump.loc[f"share_{sgm}", "central"]), "share", "analyst assumption", INPUT)
put("basket", "At-home basket price", "=" + "+".join(f"{{med_{s}}}*{{share_{s}}}" for s in segs), "JPY / g", "mix x audit medians", OUTF)
section("Bottom-up inputs")
CH = ["supermarket", "convenience", "drugstore", "coffee_specialist"]
for ch in CH:
    inp(f"outlets_{ch}", f"National outlets, {ch}", "stores", assump.loc[f"outlets_{ch}", "basis"])
    inp(f"units_{ch}", f"Weekly units per listed SKU, {ch}", "units / SKU / week", assump.loc[f"units_{ch}", "basis"])
    put(f"stores_{ch}", f"Audited stores, {ch}", int(ai.loc[ch, "n_stores"]), "stores", "SQL count of distinct stores (SIMULATED)", LINK)
    cond = f'{rng("D")},"{ch}",{rng("E")},"2025-10",{rng("N")},TRUE'
    put(f"skus_{ch}", f"At-home SKUs per store, {ch}", f"=COUNTIFS({cond})/{{stores_{ch}}}", "SKUs", "Audit sheet", LINK)
    put(f"price_{ch}", f"Average pack price, {ch}", f"=AVERAGEIFS({rng('J')},{cond})", "JPY", "Audit sheet, regular price", LINK)
    put(f"g_{ch}", f"Average pack size, {ch}", f"=AVERAGEIFS({rng('H')},{cond})", "g", "Audit sheet", LINK)
inp("online_share", "Online share of retail for home", "share", "Trade interviews (SIMULATED): consensus by organisation, quartiles")
section("Results (green)")
put("td_value", "1. Top-down value", "=({hh_2plus_m}+{hh_single_m}*{single_spend_ratio})*{fies_jpy}/1000", "JPY bn", "FIES x households", OUTF)
put("td_volume", "1. Top-down volume", "=({hh_2plus_m}+{hh_single_m}*{single_spend_ratio})*{fies_g}/1000", "kt", "", OUTF)
put("sp_volume", "2. Supply volume", "={gbe}*(1-{reexport_share})*{home_retail_share}*{product_yield}/1000", "kt", "imports -> home use", OUTF)
put("sp_value", "2. Supply value", "={sp_volume}*{basket}", "JPY bn", "", OUTF)
bu = "+".join(f"{{outlets_{c}}}*{{units_{c}}}*{{skus_{c}}}*{{price_{c}}}" for c in CH)
bg = "+".join(f"{{outlets_{c}}}*{{units_{c}}}*{{skus_{c}}}*{{g_{c}}}" for c in CH)
put("bu_value", "3. Bottom-up value", f"=({bu})*52/1E9/(1-{{online_share}})", "JPY bn", "audit x outlets, plus online", OUTF)
put("bu_volume", "3. Bottom-up volume", f"=({bg})*52/1E9/(1-{{online_share}})", "kt", "", OUTF)
for c in "BCD":
    for k in ("td_value", "td_volume", "sp_volume", "sp_value", "bu_value", "bu_volume", "basket"):
        ws[f"{c}{row[k]}"].number_format = "0.0" if k != "basket" else "0.000"
SZ = dict(row)

# ------------------------------------------------------------------ Sensitivity (one input at a time, others central)
ws = wb.create_sheet("Sensitivity")
for c, w in zip("ABCDE", [58, 14, 14, 14, 30]):
    ws.column_dimensions[c].width = w
ws.append(["One input at a time (others at central), JPY bn", "input low", "central", "input high", "swing (high - low)"])
for c in ws[1]:
    c.font = BOLD
S = lambda k, col="C": f"Sizing!${col}${SZ[k]}"  # noqa: E731
td = lambda r: f"=({S('hh_2plus_m')}+{S('hh_single_m')}*{r})*{S('fies_jpy')}/1000"  # noqa: E731
sp = lambda r: f"={S('gbe')}*(1-{S('reexport_share')})*{r}*{S('product_yield')}/1000*{S('basket')}"  # noqa: E731
bu_c = "+".join(f"{S('outlets_' + c)}*{S('units_' + c)}*{S('skus_' + c)}*{S('price_' + c)}" for c in CH)
bum = lambda m: f"=({bu_c})*{m}*52/1E9/(1-{S('online_share')})"  # noqa: E731
rows = [("Top-down: spend ratio of one-person households", td(S("single_spend_ratio", "B")), td(S("single_spend_ratio")), td(S("single_spend_ratio", "D"))),
        ("Supply: share bought for home (interview quartiles)", sp(S("home_retail_share", "B")), sp(S("home_retail_share")), sp(S("home_retail_share", "D"))),
        ("Bottom-up: weekly units per SKU, all channels x0.7 / x1.3", bum(0.7), bum(1), bum(1.3))]
for i, (lab, lo, ce, hi) in enumerate(rows, start=2):
    ws.append([lab, lo, ce, hi, f"=D{i}-B{i}"])
    for c in "BCDE":
        ws[f"{c}{i}"].number_format = "0.0"

# ------------------------------------------------------------------ Triangulation
ws = wb.create_sheet("Triangulation")
for c, w in zip("ABCDEF", [44, 14, 14, 14, 18, 60]):
    ws.column_dimensions[c].width = w
ws.append(["Approach (JPY bn, 2025)", "low", "central", "high", "gap vs supply", "status"])
for c in ws[1]:
    c.font = BOLD
for i, (lab, k) in enumerate([("1. Top-down (FIES x households)", "td_value"), ("2. Supply (imports -> home use)", "sp_value"),
                              ("3. Bottom-up (audit x outlets)", "bu_value")], start=2):
    ws.append([lab, f"=Sizing!B{SZ[k]}", f"=Sizing!C{SZ[k]}", f"=Sizing!D{SZ[k]}", f"=C{i}/$C$3-1", "use"])
ws.append(["E7 circular: bottom-up calibrated on FIES", "", "=C4*(C2/C4)", "", "=C5/C2-1",
           "DO NOT USE: calibrated and validated on the same FIES figure (gap vs FIES is 0 by construction)"])
ws["E5"].value = "=C5/C2-1"
ws["F5"].font = Font(bold=True, color="A32626")
ws.append([])
ws.append(["Final range, low (rounded down to 10)", "", "=FLOOR(MIN(C2:C4),10)"])
ws.append(["Final range, high (rounded up to 10)", "", "=CEILING(MAX(C2:C4),10)"])
ws.append(["Central (mean of the three)", "", "=ROUND(AVERAGE(C2:C4),0)"])
ws.append(["Spread between approaches (max / min - 1)", "", "=MAX(C2:C4)/MIN(C2:C4)-1"])
for c in ("B2", "C2", "D2", "B3", "C3", "D3", "B4", "C4", "D4", "C5", "C7", "C8", "C9"):
    ws[c].number_format = "0.0"
for c in ("E2", "E3", "E4", "E5", "C10"):
    ws[c].number_format = "0.0%"

# ------------------------------------------------------------------ Checks
ws = wb.create_sheet("Checks")
for c, w in zip("ABC", [70, 16, 10]):
    ws.column_dimensions[c].width = w
ws.append(["Check", "value", "status"])
for c in ws[1]:
    c.font = BOLD
checks = [
    ("FIES: 1,166 rows (22 items x 53 areas)", "=COUNTA(FIES!A:A)-1", "=IF(B{r}=1166,\"PASS\",\"FAIL\")"),
    ("FIES: national coffee spend = JPY 8,389", f"=Sizing!C{SZ['fies_jpy']}", "=IF(B{r}=8389,\"PASS\",\"FAIL\")"),
    ("AJCA: 2025 green total = 359,382 t", "=Imports!I4", "=IF(B{r}=359382,\"PASS\",\"FAIL\")"),
    ("AJCA: listed countries <= total (2025)", '=SUMIFS(Imports!C:C,Imports!B:B,2025)-2*Imports!I4', "=IF(B{r}<=0,\"PASS\",\"FAIL\")"),
    ("Audit: cleaned lines", "=COUNTA(Audit!A:A)-1", f"=IF(B{{r}}={len(audit)},\"PASS\",\"FAIL\")"),
    ("Audit: min price per unit > 0.1", f"=MIN({rng('M')})", "=IF(B{r}>0.1,\"PASS\",\"FAIL\")"),
    ("Audit: max price per unit < 30", f"=MAX({rng('M')})", "=IF(B{r}<30,\"PASS\",\"FAIL\")"),
    ("Inputs: low <= central <= high on every row of Sizing", "=SUMPRODUCT((Sizing!B2:B200>Sizing!C2:C200)+(Sizing!C2:C200>Sizing!D2:D200))",
     "=IF(B{r}=0,\"PASS\",\"FAIL\")"),
    ("Approaches: spread between central estimates < 30%", "=Triangulation!C10", "=IF(B{r}<0.3,\"PASS\",\"FAIL\")"),
    ("Final range: low < central < high", "=Triangulation!C9", "=IF(AND(Triangulation!C7<B{r},B{r}<Triangulation!C8),\"PASS\",\"FAIL\")"),
    ("E7: circular version not in the final range (gap vs FIES = 0)", "=Triangulation!E5", "=IF(ABS(B{r})<0.0005,\"PASS\",\"FAIL\")")]
for i, (lab, val, st) in enumerate(checks, start=2):
    ws.append([lab, val, st.format(r=i)])
ws.append([])
ws.append(["All checks", "", f'=IF(COUNTIF(C2:C{len(checks) + 1},"PASS")={len(checks)},"ALL PASS","FAIL")'])
ws.conditional_formatting.add(f"C2:C{len(checks) + 3}", CellIsRule(operator="equal", formula=['"PASS"'], fill=GREEN))
ws.conditional_formatting.add(f"C2:C{len(checks) + 3}", CellIsRule(operator="equal", formula=['"ALL PASS"'], fill=GREEN))
ws.conditional_formatting.add(f"C2:C{len(checks) + 3}", CellIsRule(operator="equal", formula=['"FAIL"'], fill=RED))

# array formulas for the audit medians (Excel needs them entered as arrays)
ws = wb["Sizing"]
for sgm in segs:
    for col in COLS.values():
        cell = f"{col}{SZ['med_' + sgm]}"
        ws[cell] = ArrayFormula(cell, ws[cell].value)
for name in wb.sheetnames:
    for r in wb[name].iter_rows(min_row=1, max_row=1):
        for c in r:
            c.alignment = WRAP

XLSX.parent.mkdir(parents=True, exist_ok=True)
wb.save(XLSX)
how = recalc(XLSX)
scrub_metadata(XLSX)
print("workbook saved, recalculated with:", how)

# ------------------------------------------------------------------ compare with SQL (test X01)
v = load_workbook(XLSX, data_only=True)
sz, tri, chk = v["Sizing"], v["Triangulation"], v["Checks"]
cmp = []
for key, name in (("td_value", "top-down (FIES x households)"), ("sp_value", "supply (imports -> home use)"),
                  ("bu_value", "bottom-up (audit x outlets)")):
    sql = appr.set_index("approach").loc[name]
    for s, col in COLS.items():
        cmp.append((f"{key} {s}", float(sql[f"value_{s}_bn"]), sz[f"{col}{SZ[key]}"].value))
cmp.append(("final range low", float(final.range_low_bn), tri["C7"].value))
cmp.append(("final range high", float(final.range_high_bn), tri["C8"].value))
cmp.append(("basket JPY/g", float(ai["basket_jpy_per_g"].iloc[0]), sz[f"C{SZ['basket']}"].value))
res = pd.DataFrame(cmp, columns=["item", "sql", "workbook"])
res["ok"] = [(w is not None) and abs(w - s) <= max(0.001 * abs(s), 0.06) for s, w in zip(res.sql, res.workbook)]
allpass = chk[f"C{len(checks) + 3}"].value
res.loc[len(res)] = ["Checks sheet", 1, 1 if allpass == "ALL PASS" else 0, allpass == "ALL PASS"]
res.to_csv(OUT / "workbook_check.csv", index=False)
print("workbook vs SQL:", int(res.ok.sum()), "/", len(res), "ok | Checks sheet:", allpass)
