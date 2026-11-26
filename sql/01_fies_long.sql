-- 01_fies_long.sql : household demand from the FIES city ranking (2023-2025 average, households of 2+ persons).
-- Input is already in long format (src/collect_public.py: each pair of columns was an independent ranking).
CREATE OR REPLACE TABLE fies AS
SELECT * FROM read_csv('data/public/fies_beverages_long.csv', header = true, auto_detect = true);

-- one row per city, coffee indicators side by side
CREATE OR REPLACE TABLE fies_city AS
SELECT city, city_jp,
       MAX(value) FILTER (WHERE item = 'coffee' AND unit = 'JPY')            AS coffee_jpy,
       MAX(value) FILTER (WHERE item = 'coffee' AND unit = 'g')              AS coffee_g,
       MAX(value) FILTER (WHERE item = 'coffee beverages')                   AS coffee_bev_jpy,
       MAX(value) FILTER (WHERE item = 'coffee and cocoa')                   AS coffee_cocoa_jpy,
       MAX(value) FILTER (WHERE item = 'tea beverages')                      AS tea_bev_jpy,
       MAX(value) FILTER (WHERE item = 'beverages')                          AS beverages_jpy
FROM fies GROUP BY city, city_jp;

CREATE OR REPLACE TABLE out_fies_coffee_city AS
WITH nat AS (SELECT * FROM fies_city WHERE city = 'Japan (national)')
SELECT c.city, c.city = 'Japan (national)' AS is_national,
       c.coffee_jpy, c.coffee_g, ROUND(c.coffee_jpy / c.coffee_g, 3) AS implied_jpy_per_g,
       c.coffee_bev_jpy, c.tea_bev_jpy, c.coffee_cocoa_jpy,
       ROUND(c.coffee_jpy / n.coffee_jpy - 1, 4)                         AS coffee_gap_vs_national,
       ROUND((c.coffee_jpy / c.coffee_g) / (n.coffee_jpy / n.coffee_g) - 1, 4) AS price_gap_vs_national,
       CASE WHEN c.city <> 'Japan (national)'
            THEN RANK() OVER (PARTITION BY c.city = 'Japan (national)' ORDER BY c.coffee_jpy DESC) END AS coffee_rank,
       ROUND(c.coffee_bev_jpy / (c.coffee_jpy + c.coffee_bev_jpy), 4)    AS rtd_share_of_coffee_spend
FROM fies_city c CROSS JOIN nat n
ORDER BY is_national DESC, c.coffee_jpy DESC;

-- top and bottom cities, and the spread used as a KPI (highest vs lowest city spend on coffee)
CREATE OR REPLACE TABLE out_fies_summary AS
SELECT (SELECT coffee_jpy FROM out_fies_coffee_city WHERE is_national)                    AS national_coffee_jpy,
       (SELECT coffee_g FROM out_fies_coffee_city WHERE is_national)                      AS national_coffee_g,
       (SELECT implied_jpy_per_g FROM out_fies_coffee_city WHERE is_national)             AS national_jpy_per_g,
       (SELECT coffee_bev_jpy FROM out_fies_coffee_city WHERE is_national)                AS national_coffee_bev_jpy,
       (SELECT city FROM out_fies_coffee_city WHERE coffee_rank = 1)                      AS top_city,
       (SELECT coffee_jpy FROM out_fies_coffee_city WHERE coffee_rank = 1)                AS top_city_jpy,
       (SELECT city FROM out_fies_coffee_city WHERE NOT is_national ORDER BY coffee_jpy LIMIT 1) AS bottom_city,
       (SELECT MIN(coffee_jpy) FROM out_fies_coffee_city WHERE NOT is_national)           AS bottom_city_jpy,
       ROUND((SELECT MAX(coffee_jpy) / MIN(coffee_jpy) FROM out_fies_coffee_city WHERE NOT is_national), 3) AS top_bottom_ratio,
       (SELECT COUNT(*) FROM out_fies_coffee_city WHERE NOT is_national)                  AS n_cities;
