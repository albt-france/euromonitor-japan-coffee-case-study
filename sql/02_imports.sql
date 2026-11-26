-- 02_imports.sql : supply side. AJCA (tonnes, JPY/kg, from Ministry of Finance trade statistics) and UN Comtrade (USD, kg).
-- Units differ: AJCA file 1 in tonnes, AJCA top-24 file in kg, Comtrade netWgt in kg. Prices in current yen / current USD.
CREATE OR REPLACE TABLE ajca_green AS
SELECT * FROM read_csv('data/public/ajca_green_by_country.csv', header = true, auto_detect = true);
CREATE OR REPLACE TABLE ajca_top24 AS
SELECT * FROM read_csv('data/public/ajca_green_top24_kg.csv', header = true, auto_detect = true);
CREATE OR REPLACE TABLE ajca_ri AS
SELECT * FROM read_csv('data/public/ajca_roasted_instant.csv', header = true, auto_detect = true);
CREATE OR REPLACE TABLE comtrade AS
SELECT year, LPAD(CAST(hs AS VARCHAR), 6, '0') AS hs, usd, kg, hs_label
FROM read_csv('data/public/comtrade_japan_coffee_imports.csv', header = true, auto_detect = true);

-- green coffee by origin: share of volume, price change 2024 -> 2025
CREATE OR REPLACE TABLE out_green_by_origin AS
WITH t AS (SELECT * FROM ajca_green WHERE country <> 'Total')
SELECT country, year, tonnes, jpy_per_kg,
       ROUND(tonnes / SUM(tonnes) FILTER (WHERE country <> 'Total') OVER (PARTITION BY year), 4) AS share_listed,
       ROUND(tonnes / (SELECT tonnes FROM ajca_green g WHERE g.country = 'Total' AND g.year = t.year), 4) AS share_total,
       ROUND(jpy_per_kg / LAG(jpy_per_kg) OVER (PARTITION BY country ORDER BY year) - 1, 4) AS price_change_vs_prev
FROM t ORDER BY year, tonnes DESC;

CREATE OR REPLACE TABLE out_green_total AS
SELECT year, tonnes, jpy_per_kg, ROUND(tonnes * jpy_per_kg / 1e6, 1) AS value_jpy_bn,
       ROUND(tonnes / LAG(tonnes) OVER (ORDER BY year) - 1, 4)         AS volume_change_vs_prev,
       ROUND(jpy_per_kg / LAG(jpy_per_kg) OVER (ORDER BY year) - 1, 4) AS price_change_vs_prev
FROM ajca_green WHERE country = 'Total' ORDER BY year;

-- top-3 origins share (AJCA note says 76.4% in 2025: recomputed here)
CREATE OR REPLACE TABLE out_green_top3 AS
SELECT year, ROUND(SUM(tonnes) / MAX(tot), 4) AS top3_share
FROM (SELECT g.*, (SELECT tonnes FROM ajca_green t WHERE t.country = 'Total' AND t.year = g.year) AS tot,
             ROW_NUMBER() OVER (PARTITION BY year ORDER BY tonnes DESC) AS rk
      FROM ajca_green g WHERE country <> 'Total')
WHERE rk <= 3 GROUP BY year ORDER BY year;

-- green-bean-equivalent supply 2025 (green + roasted and instant converted by AJCA)
CREATE OR REPLACE TABLE out_supply_gbe AS
WITH x AS (
  SELECT (SELECT tonnes FROM ajca_green WHERE country = 'Total' AND year = 2025) AS green_t,
         CAST(json_extract(content, '$.roasted_gbe_t_2025') AS DOUBLE) AS roasted_gbe_t,
         CAST(json_extract(content, '$.instant_gbe_t_2025') AS DOUBLE) AS instant_gbe_t
  FROM read_text('data/public/ajca_notes.json'))
SELECT 2025 AS year, green_t, roasted_gbe_t, instant_gbe_t, green_t + roasted_gbe_t + instant_gbe_t AS total_gbe_t FROM x;

-- Comtrade: volume down, value up; unit value USD/kg; index 2019 = 100
CREATE OR REPLACE TABLE out_comtrade AS
SELECT year, hs, hs_label, ROUND(usd / 1e6, 1) AS usd_m, ROUND(kg / 1e6, 2) AS kt, ROUND(usd / kg, 3) AS usd_per_kg,
       ROUND(100 * kg / MAX(kg) FILTER (WHERE year = 2019) OVER (PARTITION BY hs), 1)  AS volume_idx_2019,
       ROUND(100 * usd / MAX(usd) FILTER (WHERE year = 2019) OVER (PARTITION BY hs), 1) AS value_idx_2019
FROM comtrade ORDER BY hs, year;

-- cross-check AJCA vs Comtrade for green coffee (AJCA includes decaffeinated 0901.12, Comtrade 0901.11 does not)
CREATE OR REPLACE TABLE out_source_crosscheck AS
SELECT a.year, a.tonnes AS ajca_green_t, ROUND(c.kg / 1000, 0) AS comtrade_090111_t,
       ROUND(c.kg / 1000 / a.tonnes - 1, 4) AS gap,
       'AJCA includes decaffeinated green coffee (HS 0901.12); Comtrade line is 0901.11 only' AS explanation
FROM ajca_green a JOIN comtrade c ON c.year = a.year AND c.hs = '090111'
WHERE a.country = 'Total' ORDER BY a.year;
