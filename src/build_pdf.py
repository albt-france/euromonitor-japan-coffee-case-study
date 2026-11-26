"""Build site/report/euromonitor_japan_coffee_case_study.pdf: 7 pages (0 to 6), reference style, via pdf_kit (Edge headless).
The build fails if a card overflows or if the page count is not 7.
Run from the repository root after src/run_sql.py, src/key_numbers.py and src/charts.py:  python src/build_pdf.py
Rules: title = conclusion; a PUBLIC DATA / SIMULATED / PUBLIC + SIMULATED tag on every chart card; numbers come from
data/output (headline numbers via key_numbers(), written identically in the README).
"""
from __future__ import annotations

import pandas as pd

from common import AI, COMPANY, OUT, TITLE, key_numbers
from pdf_kit import card, img, page, render, table, tile

K = key_numbers()
R = lambda n: pd.read_csv(OUT / f"{n}.csv")  # noqa: E731
READ_ON = "26 Nov 2026"
fin = R("sizing_final").iloc[0]
appr = R("sizing_approaches").set_index("k")
circ = R("sizing_circular").iloc[0]
cons = R("interview_consensus").set_index("metric")
gt = R("green_total").set_index("year")
f = R("fies_summary").iloc[0]
seg = R("price_change_group").set_index("segment_group")
e2 = R("city_change_e2").set_index("city")
e2a = R("e2_auditor_check")
shr = R("shrinkflation").iloc[0]
simp = R("simpson").set_index(["city", "channel"])
clean = R("cleaning_summary").set_index("rule")["lines_fixed"]
gbe = R("supply_gbe").iloc[0]
chains = R("chain_top")
tests = R("tests")
n_tests = len(tests)
c = lambda k: cons.loc[k, "consensus_by_org"]  # noqa: E731
S_PUBLIC = f"Sources: Statistics Bureau of Japan (FIES), All Japan Coffee Association (Ministry of Finance data), UN Comtrade, OpenStreetMap (ODbL) · read {READ_ON}"

pages = []
# ---------------------------------------------------------------- page 0: overview
qs = ["How big is the household coffee-for-home market in Japan, in value and in volume?",
      "How much of the green-coffee price shock has reached the shelf, and in which segments?",
      "Where is household demand highest, and do cities differ in price or only in mix?",
      "What do trade players expect for 2026, once double counts and isolated views are removed?",
      "How does a freelance analyst turn this into a client-ready deliverable?"]
body = f"""<div class="grid4 p0">
  {tile("MARKET 2025, COFFEE AT HOME", K["kpi1_market_range"], f"three independent sizings within {fin.spread_between_approaches * 100:.0f}%; central {K['market_central']}, {fin.volume_low_kt:.0f}-{fin.volume_high_kt:.0f} kt of product", "PUBLIC + SIMULATED")}
  {tile("GREEN COFFEE IMPORT PRICE", K["kpi2_green_price"], f"2024 to 2025, all origins, JPY {gt.loc[2024, 'jpy_per_kg']:,.0f} to {gt.loc[2025, 'jpy_per_kg']:,.0f} per kg; Brazil {K['brazil_price']}", "PUBLIC DATA")}
  {tile("SHELF PRICE, BEANS AND GROUND", K["kpi3_shelf_beans_ground"], f"per gram, same SKU and store, Oct 2025 to Oct 2026; ready-to-drink only {K['rtd_shelf']}", "SIMULATED")}
  {tile("CITY GAP IN COFFEE SPEND", K["kpi4_city_ratio"], f"{f.top_city} JPY {f.top_city_jpy:,.0f} vs {f.bottom_city} JPY {f.bottom_city_jpy:,.0f} per household and year (2+ persons)", "PUBLIC DATA")}
</div>
<div class="grid3 p0">
  {card('<h2>Five questions</h2><ol class="qs">' + ''.join(f'<li>{q}</li>' for q in qs) + '</ol>')}
  {card(f'''<h2>Five recommendations for a coffee manufacturer (fictional client)</h2><ol class="reco">
    <li><b>Plan 2026 on value, not volume.</b> Trade interviews point to value {K["interview_value_growth"]} and volume {c("volume_growth_pct"):+.1f}%: fewer beans, higher prices.</li>
    <li><b>Keep passing costs on in steps.</b> Shelf prices of beans and ground rose {K["kpi3_shelf_beans_ground"]} against {K["kpi2_green_price"]} on imports; watch trade-down to private label and large packs.</li>
    <li><b>Be open about pack-size changes.</b> A 200 g to 180 g change at the same price is +11% per gram and shows up in any audit.</li>
    <li><b>Use channels by product.</b> Supermarkets and drugstores for at-home packs; convenience stores for ready-to-drink, where prices moved least.</li>
    <li><b>Firm up the model before a decision.</b> Replace three weak inputs (outlet counts, rate of sale, one-person households) and run a third audit wave.</li></ol>''', '', 'PUBLIC + SIMULATED')}
  {card(f'''<h2>Method in three lines</h2>
    <p>1. <b>Public data</b>: household spending in 52 cities (FIES 2023-2025), coffee imports by origin (AJCA, from Ministry of Finance data), UN Comtrade, OpenStreetMap stores, World Bank population.</p>
    <p>2. <b>Simulated fieldwork</b>: two shelf-audit waves in 120 real but anonymised stores of 5 cities, and 14 trade interviews, with 8 hidden data events to find.</p>
    <p>3. <b>Tools</b>: SQL (DuckDB, {n_tests} tests), an Excel sizing model with real formulas, Python, one notebook, an interactive dashboard.</p>
    <p class="note">Built as a sample of freelance market-research work for {COMPANY}'s freelance analyst role in Japan. Brands, stores and interviewees in the simulated part are fictional. No figure comes from {COMPANY} or its databases. Data read on {READ_ON}.</p>''')}
</div>"""
pages.append(page(0, TITLE, "Japan imports fewer coffee beans at much higher prices; the shock reaches the shelf partly, and three sizing methods agree on a JPY 380-410 bn market for home use.",
                  ["OVERVIEW"], body, f"FIES, AJCA, UN Comtrade, OpenStreetMap, World Bank, Nager.Date · read {READ_ON}"))

# ---------------------------------------------------------------- page 1: the company and the job
missions = [("M1 Desk research on sectors, companies, consumer trends", "Desk-research log (9 sources, reliability, limits); import, price and household data · page 2"),
            ("M2 Store visits and shelf audits", "Visit protocol, audit form; 2 waves in 120 stores, 7,938 SKU lines (simulated) · page 4"),
            ("M3 Cold calls and trade interviews", "Cold-call script, interview guide; 14 interviews coded by organisation (simulated) · page 5"),
            ("M4 Data analysis, calculations, market sizing", f"SQL with {n_tests} tests; Excel model, 3 sizing approaches, ranges, checks · page 3"),
            ("M5 Interpret results into messages and recommendations", "Conclusions as page titles; recommendations for a fictional client · pages 0 and 5"),
            ("M6 Client-ready deliverables", "This report, 2-page client note, dashboard, workbook, clean database (CSV + SQL)")]
body = f"""<div class="grid-1-1-1 tall">
  {card(f'''<h2>{COMPANY} in published facts</h2><ul class="facts">
    <li><b>Founded in 1972</b>, present in <b>16 countries and regions</b>, more than <b>1,000 local analysts</b>, research in <b>over 100 countries</b> (as stated by {COMPANY} in the job posting).</li>
    <li>UK Companies House: EUROMONITOR INTERNATIONAL LIMITED, company number 01040587, incorporated 31 January 1972.</li>
    <li>Official applicant-tracking page: 69 open roles on 26 Nov 2026, six of them in Japan (sales, insights, freelance writing and interviewing).</li>
    <li>This posting: published 8 June 2026; freelance, project-based, part-time, remote from Japan with field work; same text for 11 Asian countries.</li></ul>
    <p class="note">Sources: apply.workable.com/euromonitor (posting 3D98715A81) and find-and-update.company-information.service.gov.uk, read {READ_ON}. Pay is not published.</p>''', 'roomy', 'PUBLIC DATA')}
  {card('<h2>What the job asks, and where this study answers it</h2>' + table(["Mission in the posting", "Deliverable in this study"], missions), 'roomy')}
  {card(f'''<h2>The project, run like a freelance assignment</h2><ol class="facts">
    <li><b>Brief</b>: size coffee for home in Japan and track prices through the 2025 green-coffee shock.</li>
    <li><b>Desk research</b>: official and industry statistics, cross-checked (AJCA vs Comtrade within 5%).</li>
    <li><b>Fieldwork plan</b>: real store frame from OpenStreetMap, stratified sample, visits on working days only.</li>
    <li><b>Audit and interviews</b>: two waves, 14 calls, cleaned with written rules.</li>
    <li><b>Model</b>: three sizing approaches, ranges, one independent cross-check.</li>
    <li><b>Delivery</b>: messages, recommendations, files the client can reuse.</li></ol>''', 'roomy')}
</div>
<div class="grid3 auto">
  {card('''<h2>Profile asked</h2><ul><li>Professional English; Japanese an added advantage.</li><li>At ease with numbers; cross-check data from many sources.</li><li>Microsoft Office: Excel, Word, PowerPoint; autonomy and deadlines, remotely.</li></ul>''')}
  {card('''<h2>Why part of the study is simulated</h2><ul><li>Real store visits and calls cannot be shown in a public sample: they are simulated, labelled SIMULATED, and calibrated on public data.</li><li>Brands are "Brand A" to "Brand L": no real brand gets an invented price.</li></ul>''', '', 'SIMULATED')}
  {card('''<h2>Files in the repository</h2><ul><li>Excel model (8 sheets, formulas, checks); dashboard (5 tabs); notebook.</li><li>Field documents: protocol, audit form, interview guide, cold-call script; Japanese-English glossary.</li></ul>''')}
</div>"""
pages.append(page(1, f"{COMPANY} and the job: a freelance role that mixes desk research, shelf audits, trade calls and sizing; this study runs one project through all six missions",
                  f"Facts as stated by {COMPANY} (posting read {READ_ON}) and from the UK company register; the six missions mapped to deliverables.",
                  ["PUBLIC DATA"], body, f"Euromonitor job posting (official applicant-tracking page), UK Companies House · read {READ_ON}"))

# ---------------------------------------------------------------- page 2: desk research, supply and prices
top3 = R("green_top3").set_index("year").loc[2025, "top3_share"]
body = f"""<div class="grid3">
  {img("imports_origin", "PUBLIC DATA", f"AJCA, green coffee imports 2025 ({K['green_volume_2025']}); top 3 origins {top3 * 100:.1f}% of volume.")}
  {img("green_price", "PUBLIC DATA", "AJCA from Ministry of Finance trade statistics; current yen, no inflation or exchange-rate correction.")}
  {img("comtrade_index", "PUBLIC DATA", "UN Comtrade public API, one call per year; USD. HS 0901.11 excludes decaffeinated beans.")}
</div>
<div class="grid3 auto">
  {card(f'''<h2>Fewer beans</h2><ul><li>Green imports: {gt.loc[2010, 'tonnes']:,.0f} t in 2010, {K['green_volume_2025']} in 2025; Comtrade volume {K['comtrade_volume_vs_2019']} vs 2019.</li>
    <li>With roasted and instant converted, supply is {gbe.total_gbe_t:,.0f} t green-bean equivalent, about {gbe.total_gbe_t * 1000 / 123366734:.1f} kg per person.</li></ul>''', '', 'PUBLIC DATA')}
  {card(f'''<h2>Much higher prices</h2><ul><li>All origins: JPY {gt.loc[2024, 'jpy_per_kg']:,.0f} to {gt.loc[2025, 'jpy_per_kg']:,.0f} per kg in 2025 ({K['kpi2_green_price']}); Brazil {K['brazil_price']}. The import bill rose to JPY {gt.loc[2025, 'value_jpy_bn']:,.0f} bn.</li>
    <li>Comtrade value {K['comtrade_value_vs_2019']} vs 2019 in USD. The sources give no cause; none is assumed here.</li></ul>''', '', 'PUBLIC DATA')}
  {card(f'''<h2>Cross-checks before use</h2><ul><li>AJCA and Comtrade green volumes differ by at most 1.4% a year (decaffeinated beans are only in AJCA).</li>
    <li>AJCA tonnes file = AJCA kg file (359,382 t both); Brazil, Vietnam, Colombia checked by hand.</li></ul>''')}
</div>"""
pages.append(page(2, f"Desk research (M1): Japan buys fewer coffee beans than in 2019, but paid {K['kpi2_green_price']} more per kg in 2025, a shock that retailers and roasters must absorb or pass on",
                  "Supply side from two independent official sources, read in yen and in dollars; units checked (tonnes vs kg).",
                  ["PUBLIC DATA"], body, "All Japan Coffee Association (from Ministry of Finance Trade Statistics), UN Comtrade · read " + READ_ON))

# ---------------------------------------------------------------- page 3: demand and market size
rows = [(appr.loc[k, "approach"], f"{appr.loc[k, 'value_low_bn']:.0f}", f"<b>{appr.loc[k, 'value_central_bn']:.0f}</b>", f"{appr.loc[k, 'value_high_bn']:.0f}",
         f"{appr.loc[k, 'volume_central_kt']:.0f}") for k in (1, 2, 3)]
body = f"""<div class="grid3">
  {img("fies_city", "PUBLIC DATA", f"FIES 2023-2025 average, households of 2+ persons, 52 cities. National {K['fies_price_per_g']} paid on average.")}
  {img("sizing", "PUBLIC + SIMULATED", "Ranges from data/assumptions.csv and interview quartiles. Excel model reproduces every figure.")}
  {card('<h2>Three ways to size it (JPY bn, 2025)</h2>' + table(["Approach", "low", "central", "high", "kt"], rows) + f'''
    <p class="small"><b>Top-down</b>: FIES spend per household x 34.6 M households of 2+ persons, plus 21.2 M one-person households at 55% of that spend.</p>
    <p class="small"><b>Supply</b>: {gbe.total_gbe_t:,.0f} t green equivalent x {c("home_retail_share_pct"):.1f}% bought for home (interviews) x 0.72 yield x audit basket price.</p>
    <p class="small"><b>Bottom-up</b>: outlets x SKUs listed x weekly units x pack price x 52, plus {c("online_share_pct"):.1f}% online.</p>
    <p class="note">Household numbers are census headlines not downloaded here: to verify. Market = coffee for home, retail value incl. 8% tax.</p>''', '', 'PUBLIC + SIMULATED')}
</div>
<div class="grid3 auto">
  {card(f'''<h2>Read-across</h2><ul><li>The three central values lie within {fin.spread_between_approaches * 100:.0f}% of each other: final range <b>{K["kpi1_market_range"]}</b>, central {K["market_central"]}.</li><li>Volume {fin.volume_low_kt:.0f}-{fin.volume_high_kt:.0f} kt of product. Top-down is at 2023-2025 prices, so it reads low for 2025.</li></ul>''')}
  {card(f'''<h2>E7 · A perfect match that proves nothing</h2><ul><li>Scaling the bottom-up rate of sale by {circ.calibration_factor:.3f} hits FIES exactly (gap {circ.gap_vs_fies_topdown:.1%}). Validated on the same figure, it is circular.</li><li>Kept out of the range; the honest check is against supply ({circ.gap_vs_supply:+.1%}).</li></ul>''', '', 'SIMULATED')}
  {card(f'''<h2>What would tighten the range</h2><ul><li>Bottom-up is the widest (JPY {appr.loc[3, "value_low_bn"]:.0f}-{appr.loc[3, "value_high_bn"]:.0f} bn): rate of sale and outlet counts drive it.</li><li>Next: census household tables, association store counts, a sell-out sample from two retailers.</li></ul>''')}
</div>"""
pages.append(page(3, f"Household demand and market size (M4): three independent methods put coffee for home at {K['kpi1_market_range']} in 2025, with Otsu and Kyoto spending most per household",
                  "Top-down from household spending, supply from imports, bottom-up from the shelf audit; each with a low-high range and one independent cross-check.",
                  ["PUBLIC DATA", "SIMULATED"], body, S_PUBLIC))

# ---------------------------------------------------------------- page 4: store visits
k_all, t_all = simp.loc[("Kyoto", "all channels"), "mean_jpy_per_g"], simp.loc[("Tokyo", "all channels"), "mean_jpy_per_g"]
osaka_share = e2a[(e2a.auditor == "AU3") & (e2a.wave == "2026-10")].share_ending_8.iloc[0]
body = f"""<div class="grid3">
  {img("passthrough", "PUBLIC + SIMULATED", "Median change per g or ml of the same SKU in the same store, regular price; green price line from AJCA (public).")}
  {img("simpson", "SIMULATED", "Beans and ground, wave 1. Kyoto's sample has 10 coffee specialists out of 20 stores; Tokyo 5 out of 40.")}
  {img("e2_osaka", "SIMULATED", "Same SKUs, same pack size. Before the fix, Osaka looked 9 points cheaper than the other cities.")}
</div>
<div class="grid3 auto">
  {card(f'''<h2>E1 and E5 · Pass-through and a smaller pack</h2><ul><li>Beans and ground {K["kpi3_shelf_beans_ground"]} per gram, instant and stick mix +{seg.loc["instant and stick mix", "median_change_per_unit"] * 100:.0f}%, ready-to-drink {K["rtd_shelf"]}: the smaller coffee's share of the product cost, the smaller the rise.</li>
    <li><b>{shr.brand}</b> ground: {shr.size1:.0f} g to {shr.size2:.0f} g at the same price in {shr.n_skus} SKUs: pack price 0%, per gram +{shr.median_change_per_gram * 100:.1f}%. Found by comparing sizes, not prices.</li></ul>''', '', 'SIMULATED')}
  {card(f'''<h2>E2, E3 and E4 · Check before concluding</h2><ul><li><b>E2</b>: in Osaka, wave 2, {osaka_share:.0%} of prices typed by auditor AU3 end in 8 (pre-tax shelf tags) vs about 9% elsewhere; {clean["E2 tax-exclusive prices x1.08"]} lines multiplied by 1.08.</li>
    <li><b>E3</b>: {clean["E3 RTD unit g -> ml"]} drink sizes typed in g set to ml; {clean["E3 RTD size typed x10 -> /10"]} sizes typed x10 divided by 10.</li>
    <li><b>E4</b>: Kyoto JPY {k_all:.2f}/g vs Tokyo {t_all:.2f} in total, yet cheaper in each channel: a mix effect.</li></ul>''', '', 'SIMULATED')}
  {card('''<h2>What it means on the shelf</h2><ul><li>Compare prices per gram, same SKU, same store: averages across stores mix channels and cities.</li><li>Fix data errors with written rules (logged in docs/data_issues_log.md) before any city comparison.</li><li>Report groups of 5 stores or more only.</li></ul>''')}
</div>"""
pages.append(page(4, f"Store visits (M2): shelf prices of beans and ground rose {K['kpi3_shelf_beans_ground']} per gram in a year, ready-to-drink only {K['rtd_shelf']}, once tax, unit and pack-size traps are cleared",
                  "Two audit waves (Oct 2025, Oct 2026) in 120 real but anonymised stores of Tokyo, Osaka, Kyoto, Sapporo and Fukuoka; fictional brands A to L.",
                  ["SIMULATED"], body, "Simulated audit (src/simulate_fieldwork.py, seed 42), store frame from OpenStreetMap (ODbL); green price: AJCA · read " + READ_ON))

# ---------------------------------------------------------------- page 5: interviews and recommendations
crow = [("Market value 2026", f"{cons.loc['value_growth_pct', 'naive_mean_14_interviews']:+.1f}%", f"<b>{K['interview_value_growth']}</b>", f"{cons.loc['value_growth_pct', 'p25_by_org']:+.1f} to {cons.loc['value_growth_pct', 'p75_by_org']:+.1f}%"),
        ("Volume 2026", f"{cons.loc['volume_growth_pct', 'naive_mean_14_interviews']:+.1f}%", f"<b>{c('volume_growth_pct'):+.1f}%</b>", f"{cons.loc['volume_growth_pct', 'p25_by_org']:+.1f} to {cons.loc['volume_growth_pct', 'p75_by_org']:+.1f}%"),
        ("Shelf price rise", f"{cons.loc['shelf_price_rise_pct', 'naive_mean_14_interviews']:+.1f}%", f"<b>{c('shelf_price_rise_pct'):+.1f}%</b>", "audit: +22% beans and ground"),
        ("Share bought for home", f"{cons.loc['home_retail_share_pct', 'naive_mean_14_interviews']:.1f}%", f"<b>{c('home_retail_share_pct'):.1f}%</b>", "used in the supply sizing"),
        ("Online share of retail", f"{cons.loc['online_share_pct', 'naive_mean_14_interviews']:.1f}%", f"<b>{c('online_share_pct'):.1f}%</b>", "used in the bottom-up")]
body = f"""<div class="grid3">
  {img("interviews", "SIMULATED", "13 organisations, 14 interviews (codes and generic roles only). Robust z-score on the median absolute deviation.")}
  {card('<h2>Consensus by organisation</h2>' + table(["Indicator", "naive mean, 14", "consensus, 12 orgs", "range / cross-check"], crow) + '''
    <p class="small"><b>E6</b>: I05 and I09 work for the same company (ORG04): averaged first, then counted once.</p>
    <p class="small"><b>F1</b>: I11 (food distributor) says the market fell 30%; the notes say it lost a large retail contract. z = -13.8: reported as an isolated value, not used. With it, the mean would be +8.9%.</p>''', 'roomy', 'SIMULATED')}
  {card('''<h2>From answers to numbers</h2><ol><li>Same 11 questions, ranges first, then a best guess.</li><li>Notes written the same day, with the reason for any outlier.</li><li>One organisation = one vote; isolated values reported, not averaged.</li><li>Interview figures cross-checked with the audit (price) and imports (volume).</li><li>No company or person named; no confidential data asked.</li></ol>
    <p class="note">Guide and script: docs/trade_interview_guide.md, docs/cold_call_script.md. In Japan these calls would be made in Japanese.</p>''', 'roomy')}
</div>
<div class="grid3 auto">
  {card(f'''<h2>Recommendations for the client (fictional)</h2><ul><li>Budget 2026 on value ({K["interview_value_growth"]}), volume slightly down; price beans and ground in steps.</li><li>Defend shelf space in drugstores and supermarkets, where at-home packs sell; watch private label.</li></ul>''', '', 'SIMULATED')}
  {card('''<h2>Client deliverables</h2><ul><li>2-page client note (docs/client_report.md), this report, the dashboard.</li><li>Excel model: change a yellow cell, every approach and check recalculates.</li><li>Clean database: audit and interviews as CSV, rebuilt by SQL.</li></ul>''')}
  {card('''<h2>Before it goes to a real client</h2><ul><li>Real visits and calls (in Japanese), a third audit wave, sourced outlet counts and household tables.</li><li>Agree the market definition with the client (home use vs ready-to-drink).</li></ul>''')}
</div>"""
pages.append(page(5, f"Trade interviews and recommendations (M3, M5, M6): counted by organisation and without the isolated -30% view, the trade expects value {K['interview_value_growth']} in 2026 on slightly lower volume",
                  "14 simulated interviews with importers, roasters, retailers, distributors and the industry association; consensus checked against the audit and the imports.",
                  ["SIMULATED"], body, "Simulated interviews (src/simulate_fieldwork.py, seed 42) · guide and script in docs/ · read " + READ_ON))

# ---------------------------------------------------------------- page 6: methods, limits, AI note
src_rows = [("Statistics Bureau of Japan, FIES city ranking 2023-2025 (rank11.xlsx)", "household spend · Government of Japan Standard Terms of Use (CC BY 4.0 compatible)"),
            ("All Japan Coffee Association, import statistics (from Ministry of Finance)", "imports, prices · public statistics, credited"),
            ("UN Comtrade public preview API", "imports in USD · UN Comtrade terms, attribution"),
            ("OpenStreetMap via Geofabrik extracts (24 Nov 2026)", "store frame, chain counts · ODbL 1.0, © OpenStreetMap contributors"),
            ("World Bank WDI API; Nager.Date", "population; holidays · CC BY 4.0; MIT"),
            ("Euromonitor posting (official applicant-tracking page); UK Companies House", "job facts as stated; registration · quoted; Open Government Licence")]
body = f"""<div class="grid3">
  {card('<h2>Sources and licences</h2>' + table(["Source", "Use · terms"], src_rows) + f'''<p class="note">All read on {READ_ON}. Overpass returned 502 on small Tokyo tiles, so the planned Geofabrik extracts were used. METI pages (403) and the e-Stat API (account needed) were not used.</p>''', 'roomy', 'PUBLIC DATA')}
  {card(f'''<h2>Method</h2><ul class="small"><li>FIES ranking turned into long format (each pair of columns is its own ranking); Japanese labels translated by hand (docs/glossary_jp_en.md).</li>
    <li>OpenStreetMap stores: no name, address, id or coordinate published; chains as counts only.</li>
    <li>Simulation (seed 42): 120 stores, 2 waves, 14 interviews, 8 hidden events, all found by rules and tested (E1-E8, F1).</li>
    <li>SQL (DuckDB): {n_tests} tests pass; Excel model recalculated and compared with SQL.</li></ul>
    <h2 style="margin-top:8px">How to re-run (repository root)</h2><ol class="small" style="font-family: Consolas, monospace;"><li>pip install -r requirements.txt</li><li>python run_all.py</li><li>python run_all.py --collect (downloads again; about 1.4 GB of OpenStreetMap extracts)</li></ol>''', 'roomy')}
  <div class="stack">
  {card('''<h2>Limits</h2><ul class="small"><li>FIES covers households of 2+ persons and averages 2023-2025; one-person households are an assumption.</li>
    <li>Census household counts, outlet counts and rates of sale are assumptions with ranges, to verify.</li>
    <li>Imports in current yen or USD, not deflated; imports are not consumption.</li>
    <li>OpenStreetMap coverage is uneven; store visits and interviews are simulated and show the method, not the market.</li>
    <li>No investment advice and no health claim.</li></ul>''', 'roomy')}
  {card(f'<h2>AI note</h2><p>{AI}</p>', 'roomy')}
  </div>
</div>"""
pages.append(page(6, "Methods, limits and AI note: every number is reproducible from public sources or a seeded simulation, and every simulated item is labelled",
                  "Sources and licences, how the data was processed, what the study cannot say.", ["PUBLIC DATA"], body,
                  f"docs/sources.md, docs/desk_research_log.md, docs/assumptions.md · read {READ_ON}"))

render(pages, TITLE)
