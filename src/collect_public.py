"""Collect the public sources once (polite, cached in data/raw/) and write tidy tables to data/public/.

Sources (all read on 2026-11-26):
  * Statistics Bureau of Japan, Family Income and Expenditure Survey (FIES), city ranking 2023-2025 average,
    beverages file rank11.xlsx (households of two or more persons)
  * All Japan Coffee Association (AJCA), import statistics PDFs (compiled from Ministry of Finance trade statistics)
  * UN Comtrade public preview API (no key), Japan imports, HS 090111 / 090121 / 210111, one call per year
  * World Bank API, population of Japan
  * Nager.Date API, Japanese public holidays (fieldwork calendar)
Run from the repository root:  python src/collect_public.py
"""
from __future__ import annotations

import json
import re
import sys

import pandas as pd
from pypdf import PdfReader

from common import PUBLIC, RAW, polite_get

sys.stdout.reconfigure(encoding="utf-8")
PUBLIC.mkdir(parents=True, exist_ok=True)
RAW.mkdir(parents=True, exist_ok=True)

# Translations checked by hand once (see docs/glossary_jp_en.md). No machine translation at run time.
ITEMS = {"飲料": "beverages", "茶類": "tea", "緑茶": "green tea", "紅茶": "black tea", "他の茶葉": "other tea leaves",
         "茶飲料": "tea beverages", "コーヒー・ココア": "coffee and cocoa", "コーヒー": "coffee",
         "コーヒー飲料": "coffee beverages", "ココア・ココア飲料": "cocoa and cocoa drinks", "他の飲料": "other beverages",
         "果実・野菜ジュース": "fruit and vegetable juice", "炭酸飲料": "carbonated drinks",
         "乳酸菌飲料": "lactic acid drinks", "乳飲料": "milk drinks", "ミネラルウォーター": "mineral water",
         "スポーツドリンク": "sports drinks", "他の飲料のその他": "other beverages, n.e.c."}
CITIES = {"全国": "Japan (national)", "札幌市": "Sapporo", "青森市": "Aomori", "盛岡市": "Morioka", "仙台市": "Sendai",
          "秋田市": "Akita", "山形市": "Yamagata", "福島市": "Fukushima", "水戸市": "Mito", "宇都宮市": "Utsunomiya",
          "前橋市": "Maebashi", "さいたま市": "Saitama", "千葉市": "Chiba", "東京都区部": "Tokyo (23 wards)",
          "横浜市": "Yokohama", "川崎市": "Kawasaki", "相模原市": "Sagamihara", "新潟市": "Niigata", "富山市": "Toyama",
          "金沢市": "Kanazawa", "福井市": "Fukui", "甲府市": "Kofu", "長野市": "Nagano", "岐阜市": "Gifu",
          "静岡市": "Shizuoka", "浜松市": "Hamamatsu", "名古屋市": "Nagoya", "津市": "Tsu", "大津市": "Otsu",
          "京都市": "Kyoto", "大阪市": "Osaka", "堺市": "Sakai", "神戸市": "Kobe", "奈良市": "Nara",
          "和歌山市": "Wakayama", "鳥取市": "Tottori", "松江市": "Matsue", "岡山市": "Okayama", "広島市": "Hiroshima",
          "山口市": "Yamaguchi", "徳島市": "Tokushima", "高松市": "Takamatsu", "松山市": "Matsuyama", "高知市": "Kochi",
          "福岡市": "Fukuoka", "北九州市": "Kitakyushu", "佐賀市": "Saga", "長崎市": "Nagasaki", "熊本市": "Kumamoto",
          "大分市": "Oita", "宮崎市": "Miyazaki", "鹿児島市": "Kagoshima", "那覇市": "Naha"}
COUNTRIES = {"ブラジル": "Brazil", "ベトナム": "Vietnam", "コロンビア": "Colombia", "グアテマラ": "Guatemala",
             "エチオピア": "Ethiopia", "タンザニア": "Tanzania", "インドネシア": "Indonesia", "ホンジュラス": "Honduras",
             "ペルー": "Peru", "ウガンダ": "Uganda", "パプアニューギニア": "Papua New Guinea", "コスタリカ": "Costa Rica",
             "ケニア": "Kenya", "ラオス": "Laos", "メキシコ": "Mexico", "エルサルバドル": "El Salvador",
             "ニカラグア": "Nicaragua", "ドイツ": "Germany", "総合計": "Total", "合計": "Total",
             "アメリカ合衆国": "United States", "スイス": "Switzerland", "イタリア": "Italy", "カナダ": "Canada",
             "英国": "United Kingdom", "マレーシア": "Malaysia", "インド": "India"}

FIES_URL = "https://www.stat.go.jp/data/kakei/zuhyou/rank11.xlsx"
AJCA_GC = "https://coffee.ajca.or.jp/wordpress/wp-content/uploads/2026/11/data-gc-yunyuryo-tanka202511.pdf"
AJCA_RCIC = "https://coffee.ajca.or.jp/wordpress/wp-content/uploads/2026/11/data-rcic-yunyuryo-tanka202511.pdf"
AJCA_TOP24 = "https://coffee.ajca.or.jp/wordpress/wp-content/uploads/2026/03/data-24-2025-2.pdf"
NUM = r"-|[\d,]+"


def num(s: str) -> float | None:
    return None if s == "-" else float(s.replace(",", ""))


def fies() -> None:
    """Each pair of columns is an independent ranking (city, value) sorted by value: a row is NOT a city."""
    (RAW / "fies_rank11.xlsx").write_bytes(polite_get(FIES_URL))
    df = pd.read_excel(RAW / "fies_rank11.xlsx", header=None)
    rows = []
    for c in range(1, df.shape[1] - 1, 2):
        item, unit = str(df.iat[2, c]).strip(), ("g" if "数量" in str(df.iat[3, c]) else "JPY")
        for r in range(4, df.shape[0]):
            city, val = df.iat[r, c], df.iat[r + 0, c + 1]
            if pd.isna(city):
                continue
            rows.append({"item_jp": item, "item": ITEMS[item], "unit": unit, "rank": int(df.iat[r, 0]),
                         "city_jp": str(city).strip(), "city": CITIES[str(city).strip()], "value": float(val)})
    out = pd.DataFrame(rows)
    out.to_csv(PUBLIC / "fies_beverages_long.csv", index=False, encoding="utf-8")
    print("FIES:", out.shape, "items", out[["item", "unit"]].drop_duplicates().shape[0])


def ajca() -> None:
    # 1) green coffee by country: tonnes and JPY/kg, 2010, 2020, 2023, 2024, 2025
    years = [2010, 2020, 2023, 2024, 2025]
    t = PdfReader(_pdf(AJCA_GC, "ajca_gc.pdf")).pages[0].extract_text()
    rows = []
    for ln in t.splitlines():
        m = re.match(rf"^\s*(\S+)\s+((?:(?:{NUM})\s+){{9}}(?:{NUM}))\s*$", ln)
        if m and m.group(1) in COUNTRIES:
            v = re.findall(NUM, m.group(2))
            for i, y in enumerate(years):
                rows.append({"country": COUNTRIES[m.group(1)], "year": y, "tonnes": num(v[2 * i]), "jpy_per_kg": num(v[2 * i + 1])})
    g = pd.DataFrame(rows)
    g.to_csv(PUBLIC / "ajca_green_by_country.csv", index=False)
    # 2) roasted ("regular") and instant coffee imports, kg and JPY/kg, plus green-bean equivalents stated in the notes
    t = PdfReader(_pdf(AJCA_RCIC, "ajca_rcic.pdf")).pages[0].extract_text()
    rows, part = [], None
    for ln in t.splitlines():
        if "レギュラーコーヒー" in ln:
            part = "roasted"
        elif "インスタントコーヒー" in ln:
            part = "instant"
        m = re.match(rf"^\s*(\S+)\s+((?:(?:{NUM})\s+){{7}}(?:{NUM}))\s*$", ln)
        if m and part and m.group(1) in COUNTRIES:
            v = re.findall(NUM, m.group(2))
            for i, y in enumerate([2010, 2020, 2024, 2025]):
                rows.append({"product": part, "country": COUNTRIES[m.group(1)], "year": y, "kg": num(v[2 * i]), "jpy_per_kg": num(v[2 * i + 1])})
    gbe = [float(x.replace(",", "")) for x in re.findall(r"生豆換算量で\s*([\d,]+)\s*トン", t)]
    r = pd.DataFrame(rows)
    r.to_csv(PUBLIC / "ajca_roasted_instant.csv", index=False)
    # 3) green imports, top 24 origins in kg, 2021-2025 (different unit from file 1: kg, not tonnes)
    t = PdfReader(_pdf(AJCA_TOP24, "ajca_top24.pdf")).pages[0].extract_text()
    rows = []
    for ln in t.splitlines():
        m = re.match(r"^\s*(\d+)\s+(.*)$", ln)
        if m and int(m.group(1)) <= 24:
            for i, (c, v) in enumerate(re.findall(r"(\S+)\s+([\d,]{5,})", m.group(2))):
                rows.append({"year": 2021 + i, "rank": int(m.group(1)), "country_jp": c, "kg": num(v)})
        if ln.startswith("総 合 計"):
            for i, v in enumerate(re.findall(r"[\d,]{9,}", ln)):
                rows.append({"year": 2021 + i, "rank": 0, "country_jp": "総合計", "kg": num(v)})
    top = pd.DataFrame(rows)
    top["country"] = top["country_jp"].map(COUNTRIES).fillna("other origin (top 24)")
    top.to_csv(PUBLIC / "ajca_green_top24_kg.csv", index=False)
    meta = {"roasted_gbe_t_2025": gbe[0], "instant_gbe_t_2025": gbe[1]}
    (PUBLIC / "ajca_notes.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    # hand check of 3 countries (rule: verify totals by hand against the PDF)
    chk = g.set_index(["country", "year"])
    assert chk.loc[("Brazil", 2025), "tonnes"] == 146619 and chk.loc[("Brazil", 2025), "jpy_per_kg"] == 981
    assert chk.loc[("Vietnam", 2024), "tonnes"] == 97331 and chk.loc[("Colombia", 2025), "jpy_per_kg"] == 1206
    assert chk.loc[("Total", 2025), "tonnes"] == 359382
    tb = top.set_index(["year", "rank"])
    assert tb.loc[(2025, 1), "kg"] == 146619058 and tb.loc[(2025, 0), "kg"] == 359381973
    print("AJCA:", g.shape, r.shape, top.shape, meta)


def _pdf(url: str, name: str):
    p = RAW / name
    p.write_bytes(polite_get(url))
    return str(p)


def comtrade() -> None:
    """Public preview, no key. Several years in one call returns 400: one call per year, 1 per second."""
    rows = []
    for y in range(2015, 2026):
        u = (f"https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=392&period={y}"
             "&partnerCode=0&cmdCode=090111,090121,210111&flowCode=M")
        try:
            j = json.loads(polite_get(u, delay=3.0))
        except RuntimeError as exc:
            print("Comtrade", y, "skipped:", str(exc)[:60])
            continue
        for d in j.get("data", []):
            if d.get("partner2Code") == 0 and d.get("customsCode") == "C00" and d.get("motCode") == 0:
                rows.append({"year": d["refYear"], "hs": d["cmdCode"], "usd": d["primaryValue"], "kg": d["netWgt"]})
    out = pd.DataFrame(rows).drop_duplicates(["year", "hs"]).sort_values(["hs", "year"])
    out["hs_label"] = out["hs"].map({"090111": "green coffee, not decaffeinated", "090121": "roasted coffee, not decaffeinated",
                                     "210111": "coffee extracts, essences and concentrates (incl. instant)"})
    out.to_csv(PUBLIC / "comtrade_japan_coffee_imports.csv", index=False)
    print("Comtrade:", out.shape, "years", out.year.min(), "-", out.year.max())


def worldbank() -> None:
    j = json.loads(polite_get("https://api.worldbank.org/v2/country/JPN/indicator/SP.POP.TOTL?format=json&date=2010:2025"))
    out = pd.DataFrame([{"year": int(d["date"]), "population": d["value"]} for d in j[1] if d["value"]]).sort_values("year")
    out.to_csv(PUBLIC / "worldbank_population.csv", index=False)
    print("World Bank:", out.shape, out.iloc[-1].to_dict())


def holidays() -> None:
    rows = []
    for y in (2025, 2026):
        for d in json.loads(polite_get(f"https://date.nager.at/api/v3/PublicHolidays/{y}/JP")):
            rows.append({"date": d["date"], "name": d["name"]})
    pd.DataFrame(rows).to_csv(PUBLIC / "japan_holidays.csv", index=False)
    print("Holidays:", len(rows))


if __name__ == "__main__":
    fies()
    ajca()
    comtrade()
    worldbank()
    holidays()
