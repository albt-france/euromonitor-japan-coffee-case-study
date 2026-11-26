# Japanese - English glossary (statistical labels used in the study)

Translated once, by hand, and checked against the context of each table. The study calls no translation service at run time: `src/collect_public.py` uses the dictionaries below.

## FIES beverage table (`rank11.xlsx`, sheet 飲料)

| Japanese | English | Note |
|---|---|---|
| 家計調査 | Family Income and Expenditure Survey (FIES) | Statistics Bureau of Japan |
| 都道府県庁所在市及び政令指定都市ランキング | ranking of prefectural capitals and designated cities | 52 cities + national |
| 二人以上の世帯 | households of two or more persons | one-person households are **not** in this table |
| 2023年（令和５年）～2025年（令和７年）平均 | average 2023-2025 | Reiwa 5 to Reiwa 7 |
| 金額 | amount (JPY per household per year) | |
| 数量：ｇ | quantity (grams per household per year) | |
| 全国 | Japan (national average) | |
| 東京都区部 | Tokyo (23 wards) | |
| 飲料 | beverages | |
| 茶類 | tea | |
| 緑茶 / 紅茶 / 他の茶葉 | green tea / black tea / other tea leaves | |
| 茶飲料 | tea beverages (ready to drink) | |
| コーヒー・ココア | coffee and cocoa | sum of the three lines below |
| コーヒー | coffee | beans, ground, instant (packaged coffee) |
| コーヒー飲料 | coffee beverages | ready-to-drink coffee (cans, bottles) |
| ココア・ココア飲料 | cocoa and cocoa drinks | |
| 他の飲料 | other beverages | |
| 果実・野菜ジュース | fruit and vegetable juice | |
| 炭酸飲料 | carbonated drinks | |
| 乳酸菌飲料 | lactic acid (probiotic) drinks | |
| 乳飲料 | milk drinks | |
| ミネラルウォーター | mineral water | |
| スポーツドリンク | sports drinks | |
| 他の飲料のその他 | other beverages, not elsewhere classified | |
| 喫茶代 | café spending (eating-out table, not used here) | |

City names follow the official romanisation (札幌市 Sapporo, 大津市 Otsu, 京都市 Kyoto, 静岡市 Shizuoka, etc.): the full list is in `src/collect_public.py`.

## AJCA import tables

| Japanese | English |
|---|---|
| 全日本コーヒー協会 | All Japan Coffee Association (AJCA) |
| コーヒー生豆 | green coffee (unroasted beans) |
| 国別輸入量・単価 | imports by country: volume and unit price |
| 単位：トン、円/kg | unit: tonnes, JPY per kg |
| 数量 / 単価 | quantity / unit price |
| レギュラーコーヒー | "regular" coffee = roasted coffee (beans or ground) |
| インスタントコーヒー | instant coffee |
| 生豆換算量 | green-bean equivalent |
| 脱カフェイン | decaffeinated |
| 総合計 / 合計 | grand total / total |
| 資料：財務省「貿易統計」 | source: Ministry of Finance, Trade Statistics |
| 確々報 | final-final release (second revision) |

## Shelf and trade vocabulary (store visits, interviews)

| Japanese | English |
|---|---|
| 税込 / 税抜 | tax included / tax excluded (8% reduced rate on food and non-alcoholic drinks) |
| 本体価格 | price before tax (often the large figure on a shelf tag) |
| 内容量 | net content (g or ml) |
| 特売 | promotion |
| 品切れ | out of stock |
| フェイス | facings |
| プライベートブランド (PB) | private label |
| ドリップバッグ | drip bag |
| スティック | stick (single-serve instant mix) |
| 缶コーヒー / ペットボトルコーヒー | canned coffee / PET-bottle coffee |
| コンビニ | convenience store (konbini) |
| ドラッグストア | drugstore |
| 卸 / 問屋 | wholesaler / distributor |
| 商社 | trading house |
| 焙煎業者 | roaster |
