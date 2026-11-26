"""Build site/dashboard/index.html (5 tabs, self-contained, Plotly embedded) with dash_kit.
Run from the repository root after src/run_sql.py and src/key_numbers.py:  python src/build_dashboard.py
Every chart card carries a PUBLIC DATA / SIMULATED / PUBLIC + SIMULATED tag.
"""
from __future__ import annotations

import json

import pandas as pd

from common import COMPANY, OUT, TITLE, key_numbers
from dash_kit import build


def rec(name: str, **kw) -> list[dict]:
    return json.loads(pd.read_csv(OUT / f"{name}.csv", **kw).to_json(orient="records"))


K = key_numbers()
TAG = {"pub": '<span class="tag pub">PUBLIC DATA</span>', "sim": '<span class="tag sim">SIMULATED</span>',
       "mix": '<span class="tag mix">PUBLIC + SIMULATED</span>'}


def chart(pid: str, title: str, tag: str, note: str) -> str:
    return f'<div class="card"><h2>{title} {TAG[tag]}</h2><div id="{pid}" class="plot"></div><p>{note}</p></div>'


def table(title: str, tag: str, df: pd.DataFrame, note: str = "") -> str:
    head = "".join(f"<th>{c}</th>" for c in df.columns)
    rows = "".join("<tr>" + "".join(f"<td>{v}</td>" for v in r) + "</tr>" for r in df.astype(str).values)
    return f'<div class="card"><h2>{title} {TAG[tag] if tag else ""}</h2><div class="scroll"><table><tr>{head}</tr>{rows}</table></div><p>{note}</p></div>'


fin = pd.read_csv(OUT / "sizing_final.csv").iloc[0]
cons = pd.read_csv(OUT / "interview_consensus.csv")
tri = pd.read_csv(OUT / "sizing_triangulation.csv")
circ = pd.read_csv(OUT / "sizing_circular.csv").iloc[0]

kpis = "".join(f'<div class="card"><h2>{t} {TAG[g]}</h2><div class="big">{K[k]}</div><p>{p}</p></div>' for t, g, k, p in [
    ("Market 2025, coffee at home", "mix", "kpi1_market_range", f"three independent sizings; central {K['market_central']}"),
    ("Green coffee import price", "pub", "kpi2_green_price", f"2024 to 2025, all origins (AJCA); Brazil {K['brazil_price']}"),
    ("Shelf price, beans and ground", "sim", "kpi3_shelf_beans_ground", f"per gram, same SKU, Oct 2025 to Oct 2026; RTD {K['rtd_shelf']}"),
    ("City gap in coffee spend", "pub", "kpi4_city_ratio", "highest vs lowest of 52 cities, per household (FIES)")])
reco = """<ol><li><b>Plan 2026 on value, not volume</b>: interviews point to value {v} and slightly lower volume.</li>
<li><b>Pass costs on in steps</b>: beans and ground {s} on the shelf vs {g} on imports; watch private label.</li>
<li><b>Be open about pack-size changes</b>: 200 g to 180 g at the same price is +11% per gram.</li>
<li><b>Use channels by product</b>: supermarkets and drugstores for packs, convenience stores for ready-to-drink.</li>
<li><b>Firm up the model</b>: sourced outlet counts and household tables, a third audit wave.</li></ol>""".format(
    v=K["interview_value_growth"], s=K["kpi3_shelf_beans_ground"], g=K["kpi2_green_price"])

tabs = [
    ("Overview", f'<div class="kpis">{kpis}</div><div class="grid">'
     + chart("p_size", "Market size 2025: three approaches (JPY bn)", "mix", f"Dot = central, bar = low-high. Final range {K['kpi1_market_range']}. The circular version (E7) is not used.")
     + f'<div class="card"><h2>Recommendations for a coffee manufacturer (fictional client)</h2>{reco}</div>'
     + '<div class="card"><h2>Five questions</h2><ol><li>How big is coffee for home in Japan, in value and volume?</li><li>How much of the green-coffee shock reached the shelf?</li>'
       '<li>Where is household demand highest?</li><li>What does the trade expect for 2026?</li><li>How is it delivered to a client?</li></ol>'
       f'<p>Real public data (FIES, AJCA, UN Comtrade, OpenStreetMap) and simulated fieldwork (audit, interviews), labelled on every chart. No figure comes from {COMPANY}.</p></div></div>'),
    ("Supply & prices", '<div class="grid">'
     + chart("p_origin", "Green coffee imports by origin, 2025 (tonnes)", "pub", f"AJCA (from Ministry of Finance trade statistics). Total {K['green_volume_2025']}.")
     + chart("p_jpykg", "Import price, JPY per kg (years published)", "pub", "AJCA; current yen, no inflation or exchange-rate correction.")
     + chart("p_comtrade", "UN Comtrade: value and volume, index 2019 = 100", "pub", f"HS 0901.11 green coffee, USD. Volume {K['comtrade_volume_vs_2019']}, value {K['comtrade_value_vs_2019']} in 2025 vs 2019.")
     + table("AJCA vs Comtrade, green coffee (tonnes)", "pub", pd.read_csv(OUT / "source_crosscheck.csv")[["year", "ajca_green_t", "comtrade_090111_t", "gap"]],
             "AJCA includes decaffeinated beans (HS 0901.12).") + "</div>"),
    ("Household demand", '<div class="grid">'
     + chart("p_fies", "Coffee spend per household, 52 cities (JPY per year)", "pub", "FIES 2023-2025 average, households of 2+ persons. Black = national.")
     + chart("p_fiesxy", "Quantity vs implied price per gram, by city", "pub", f"National {K['fies_price_per_g']}. Each dot is a city; size = spend.")
     + chart("p_bev", "Coffee vs coffee beverages (ready to drink), top 15 cities", "pub", "Two separate FIES items; RTD bought for home only.") + "</div>"),
    ("Retail audit", '<div class="grid">'
     + chart("p_e1", "E1 · Price change per g or ml, same SKU (median)", "sim", "Oct 2025 to Oct 2026, regular prices, cleaned data.")
     + chart("p_e4", "E4 · Simpson: Kyoto vs Tokyo, beans and ground (JPY/g)", "sim", "Kyoto is cheaper in each channel but dearer in total: its sample has more coffee specialists.")
     + chart("p_e2", "E2 · Pack price change by city, before and after the tax fix", "sim", "Auditor AU3 typed pre-tax prices in Osaka, wave 2 (prices ending in 8).")
     + chart("p_seg", "Median price per unit by segment and channel", "sim", "JPY per g (packaged) or per ml (RTD); groups of 5 stores or more.")
     + table("E5 · Shrinkflation found", "sim", pd.read_csv(OUT / "shrinkflation.csv"), "Smaller pack, same pack price: found by comparing sizes, not prices.")
     + table("Cleaning rules applied (E2, E3)", "sim", pd.read_csv(OUT / "cleaning_summary.csv"), "Rules in docs/data_issues_log.md.") + "</div>"),
    ("Market model & interviews", '<div class="grid">'
     + chart("p_iv", "Trade interviews: expected value growth 2026 (%)", "sim", "Red: I11, isolated value (lost a contract), not used. Orange: ORG04 (I05 + I09), counted once.")
     + table("Consensus by organisation (12 organisations)", "sim", cons[["metric", "naive_mean_14_interviews", "consensus_by_org", "p25_by_org", "p75_by_org"]])
     + table("Triangulation (JPY bn, kt)", "mix", tri[["approach", "value_central_bn", "volume_central_kt", "value_gap_vs_supply"]],
             f"E7: a bottom-up calibrated on FIES matches FIES exactly (gap {circ.gap_vs_fies_topdown:.1%}): circular, not used. Against supply: {circ.gap_vs_supply:+.1%}.")
     + table("Sizing inputs (low / central / high)", "mix", pd.read_csv(OUT / "sizing_inputs.csv"), "data/assumptions.csv and interview quartiles; same values in the Excel model.") + "</div>"),
]

origin = pd.read_csv(OUT / "green_by_origin.csv")
data = {
    "size": rec("sizing_approaches"), "circ": rec("sizing_circular"),
    "origin": json.loads(origin[origin.year == 2025].sort_values("tonnes").to_json(orient="records")),
    "price": json.loads(origin[origin.country.isin(["Brazil", "Vietnam", "Colombia"])].to_json(orient="records")),
    "total": rec("green_total"), "ct": rec("comtrade", dtype={"hs": str}),
    "fies": rec("fies_coffee_city"), "e1": rec("price_change_segment"), "simp": rec("simpson"), "e2": rec("city_change_e2"),
    "seg": rec("price_segment_channel"), "iv": rec("interview_flags"),
    "cons": float(cons.set_index("metric").loc["value_growth_pct", "consensus_by_org"]),
    "fin": [float(fin.range_low_bn), float(fin.range_high_bn)],
}
js = r"""
P('p_size', [
  {type:'scatter', mode:'lines', x:[D.fin[0],D.fin[1],D.fin[1],D.fin[0],D.fin[0]], y:[-0.5,-0.5,2.5,2.5,-0.5], fill:'toself', fillcolor:'rgba(42,120,214,0.12)', line:{width:0}, name:'final range', hoverinfo:'skip'},
  ...D.size.map((r,i)=>({type:'scatter', mode:'lines+markers', x:[r.value_low_bn, r.value_central_bn, r.value_high_bn], y:[2-i,2-i,2-i], marker:{size:[6,13,6], color:[C.grey,C.a,C.grey]}, line:{color:C.grey, width:3}, name:r.approach, text:[r.value_low_bn, r.value_central_bn, r.value_high_bn], hovertemplate:'%{text} bn<extra>'+r.approach+'</extra>'})),
  {type:'scatter', mode:'markers+text', x:[D.circ[0].circular_value_bn], y:[-1], marker:{symbol:'x', size:13, color:C.bad}, text:['E7 circular: not used'], textposition:'middle right', name:'E7 circular'}],
  {showlegend:false, yaxis:{tickvals:[2,1,0,-1], ticktext:['top-down','supply','bottom-up','E7 circular'], gridcolor:'rgba(0,0,0,0)'}, xaxis:{title:'JPY bn, 2025'}, margin:{l:90,r:15,t:10,b:45}});
P('p_origin', [{type:'bar', orientation:'h', y:D.origin.map(r=>r.country), x:D.origin.map(r=>r.tonnes), marker:{color:D.origin.map(r=>['Brazil','Vietnam','Colombia'].includes(r.country)?C.a:C.grey)},
  text:D.origin.map(r=>fmt(r.tonnes)+' t'), textposition:'outside', cliponaxis:false}], {margin:{l:120,r:60,t:10,b:40}});
P('p_jpykg', [...['Brazil','Vietnam','Colombia'].map(c=>({type:'scatter', mode:'lines+markers', name:c, x:D.price.filter(r=>r.country==c).map(r=>String(r.year)), y:D.price.filter(r=>r.country==c).map(r=>r.jpy_per_kg), line:{color:C.grey, width:1.5}})),
  {type:'scatter', mode:'lines+markers+text', name:'all origins', x:D.total.map(r=>String(r.year)), y:D.total.map(r=>r.jpy_per_kg), line:{color:C.a, width:3}, text:D.total.map(r=>'¥'+fmt(r.jpy_per_kg)), textposition:'top left'}],
  {xaxis:{type:'category'}, yaxis:{title:'JPY per kg'}});
const g = D.ct.filter(r=>r.hs==='090111');
P('p_comtrade', [{type:'scatter', mode:'lines+markers', name:'value (USD)', x:g.map(r=>r.year), y:g.map(r=>r.value_idx_2019), line:{color:C.a, width:3}},
  {type:'scatter', mode:'lines+markers', name:'volume (kg)', x:g.map(r=>r.year), y:g.map(r=>r.volume_idx_2019), line:{color:C.grey, width:2}}], {yaxis:{title:'index 2019 = 100'}});
const f = D.fies.slice().sort((a,b)=>b.coffee_jpy-a.coffee_jpy);
P('p_fies', [{type:'bar', x:f.map(r=>r.city), y:f.map(r=>r.coffee_jpy), marker:{color:f.map(r=>r.is_national?'#0B0B0B':(r.coffee_jpy>f.find(x=>x.is_national).coffee_jpy?C.a:C.grey))}}],
  {xaxis:{tickangle:-60, tickfont:{size:9}}, yaxis:{title:'JPY per household'}, margin:{l:55,r:10,t:10,b:95}});
const fc = D.fies.filter(r=>!r.is_national);
P('p_fiesxy', [{type:'scatter', mode:'markers', x:fc.map(r=>r.coffee_g), y:fc.map(r=>r.implied_jpy_per_g), text:fc.map(r=>r.city), marker:{size:fc.map(r=>r.coffee_jpy/700), color:C.a, opacity:0.6},
  hovertemplate:'%{text}<br>%{x} g, ¥%{y:.2f}/g<extra></extra>'}], {xaxis:{title:'grams per household per year'}, yaxis:{title:'implied JPY per g'}});
const t15 = f.filter(r=>!r.is_national).slice(0,15);
P('p_bev', [{type:'bar', name:'coffee (beans, ground, instant)', x:t15.map(r=>r.city), y:t15.map(r=>r.coffee_jpy), marker:{color:C.a}},
  {type:'bar', name:'coffee beverages (RTD)', x:t15.map(r=>r.city), y:t15.map(r=>r.coffee_bev_jpy), marker:{color:C.grey}}], {xaxis:{tickangle:-45}, margin:{l:55,r:10,t:10,b:80}});
P('p_e1', [{type:'bar', x:D.e1.map(r=>r.segment), y:D.e1.map(r=>r.median_change_per_unit*100), marker:{color:D.e1.map(r=>['beans','ground'].includes(r.segment)?C.a:C.grey)},
  text:D.e1.map(r=>'+'+fmt(r.median_change_per_unit*100,1)+'%'), textposition:'outside', cliponaxis:false}], {yaxis:{title:'% per g or ml'}});
const ch = ['supermarket','convenience','coffee_specialist','all channels'];
P('p_e4', ['Tokyo','Kyoto'].map(c=>({type:'bar', name:c, x:ch, y:ch.map(k=>(D.simp.find(r=>r.city===c&&r.channel===k)||{}).mean_jpy_per_g), marker:{color:c==='Kyoto'?C.a:C.grey},
  text:ch.map(k=>fmt((D.simp.find(r=>r.city===c&&r.channel===k)||{}).mean_jpy_per_g,2)), textposition:'outside', cliponaxis:false})), {yaxis:{title:'JPY per g'}});
P('p_e2', [{type:'bar', name:'as typed', x:D.e2.map(r=>r.city), y:D.e2.map(r=>r.change_before_fix*100), marker:{color:D.e2.map(r=>r.city==='Osaka'?C.bad:C.grey)}},
  {type:'bar', name:'after x1.08 fix', x:D.e2.map(r=>r.city), y:D.e2.map(r=>r.change_after_fix*100), marker:{color:C.a}}], {yaxis:{title:'median pack price change, %'}});
const segs = [...new Set(D.seg.map(r=>r.segment))], chans = [...new Set(D.seg.map(r=>r.channel))];
P('p_seg', chans.map((c,i)=>({type:'bar', name:c, x:segs, y:segs.map(s=>(D.seg.find(r=>r.segment===s&&r.channel===c&&r.wave==='2026-10')||{}).median_price_per_unit),
  marker:{color:[C.a, C.grey, C.org, C.vio][i%4]}})), {yaxis:{title:'JPY per unit, Oct 2026', type:'log'}});
const iv = D.iv.slice().sort((a,b)=>a.value_growth_pct-b.value_growth_pct);
P('p_iv', [{type:'scatter', mode:'markers', x:iv.map(r=>r.value_growth_pct), y:iv.map(r=>r.interviews+' · '+r.org_type), marker:{size:11, color:iv.map(r=>r.isolated_value?C.bad:(r.interviews.includes('+')?C.org:C.grey))}},
  {type:'scatter', mode:'lines', x:[D.cons,D.cons], y:[iv[0].interviews+' · '+iv[0].org_type, iv[iv.length-1].interviews+' · '+iv[iv.length-1].org_type], line:{color:C.a, width:2}, name:'consensus'}],
  {showlegend:false, xaxis:{title:'%'}, margin:{l:250,r:10,t:10,b:40}});
"""
build(TITLE, f"Interactive companion to the case study. Real public data (FIES, AJCA, UN Comtrade, OpenStreetMap) and simulated fieldwork, labelled on every chart. Not affiliated with {COMPANY}.",
      tabs, data, js, "© OpenStreetMap contributors (ODbL)")
