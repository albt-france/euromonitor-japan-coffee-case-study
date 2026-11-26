-- 13_market_sizing.sql : size of the household "coffee for home" market in Japan, 2025, three independent ways.
--   Market = coffee bought by households for home (beans, ground, instant, stick mix, capsules), retail value incl. tax.
--   1. top-down (demand) : FIES spend per household x number of households
--   2. supply            : imports in green-bean equivalent x share bought for home (interviews) x yield x shelf price
--   3. bottom-up (audit) : outlets x SKUs listed x weekly units per SKU x pack price x 52, plus online share (interviews)
-- Each approach has a low / central / high case from data/assumptions.csv and the interview quartiles.
-- E7: a "bottom-up" calibrated on FIES and then "validated" on FIES is circular -> kept only as a warning.
CREATE OR REPLACE TABLE assumptions AS
SELECT * FROM read_csv('data/assumptions.csv', header = true, auto_detect = true);

CREATE OR REPLACE TABLE p AS
SELECT s.scenario, a.param, CASE s.scenario WHEN 'low' THEN a.low WHEN 'central' THEN a.central ELSE a.high END AS v
FROM assumptions a CROSS JOIN (VALUES ('low'), ('central'), ('high')) s(scenario)
UNION ALL
SELECT s.scenario, CASE c.metric WHEN 'home_retail_share_pct' THEN 'home_retail_share' ELSE 'online_share' END,
       CASE s.scenario WHEN 'low' THEN c.p25_by_org WHEN 'central' THEN c.consensus_by_org ELSE c.p75_by_org END / 100
FROM out_interview_consensus c CROSS JOIN (VALUES ('low'), ('central'), ('high')) s(scenario)
WHERE c.metric IN ('home_retail_share_pct', 'online_share_pct');

CREATE OR REPLACE TABLE w AS PIVOT p ON param USING FIRST(v) GROUP BY scenario;

-- audit inputs, wave 1 (October 2025), at-home segments only
CREATE OR REPLACE TABLE audit_inputs AS
SELECT channel, COUNT(DISTINCT store_id) AS n_stores, COUNT(*) / COUNT(DISTINCT store_id) AS skus_per_store,
       AVG(regular_price_jpy) AS avg_pack_price, AVG(pack_size) AS avg_pack_g
FROM audit_clean WHERE wave = '2025-10' AND at_home GROUP BY channel;
CREATE OR REPLACE TABLE seg_price AS
SELECT segment, MEDIAN(price_per_unit) AS ppg FROM audit_clean
WHERE wave = '2025-10' AND at_home AND price_per_unit IS NOT NULL GROUP BY segment;
CREATE OR REPLACE TABLE basket AS
SELECT SUM(s.ppg * a.central) AS basket_jpy_per_g
FROM seg_price s JOIN assumptions a ON a.param = 'share_' || s.segment;

CREATE OR REPLACE TABLE out_sizing_audit_inputs AS
SELECT a.channel, a.n_stores, ROUND(a.skus_per_store, 2) AS skus_per_store, ROUND(a.avg_pack_price, 1) AS avg_pack_price_jpy,
       ROUND(a.avg_pack_g, 1) AS avg_pack_g, (SELECT ROUND(basket_jpy_per_g, 3) FROM basket) AS basket_jpy_per_g
FROM audit_inputs a ORDER BY a.channel;

CREATE OR REPLACE TABLE sizing AS
WITH ai AS (PIVOT (SELECT channel, skus_per_store * avg_pack_price AS shelf_value, skus_per_store * avg_pack_g AS shelf_g FROM audit_inputs)
            ON channel USING FIRST(shelf_value) AS v, FIRST(shelf_g) AS g),
f AS (SELECT national_coffee_jpy, national_coffee_g FROM out_fies_summary)
SELECT w.scenario,
  (w.hh_2plus_m + w.hh_single_m * w.single_spend_ratio) * f.national_coffee_jpy / 1e3 AS topdown_value_bn,
  (w.hh_2plus_m + w.hh_single_m * w.single_spend_ratio) * f.national_coffee_g / 1e3   AS topdown_volume_kt,
  s.total_gbe_t * (1 - w.reexport_share) * w.home_retail_share * w.product_yield / 1e3 AS supply_volume_kt,
  supply_volume_kt * b.basket_jpy_per_g                                                AS supply_value_bn,
  (w.outlets_supermarket * w.units_supermarket * ai.supermarket_v + w.outlets_convenience * w.units_convenience * ai.convenience_v
   + w.outlets_drugstore * w.units_drugstore * ai.drugstore_v
   + w.outlets_coffee_specialist * w.units_coffee_specialist * ai.coffee_specialist_v) * 52 / 1e9 / (1 - w.online_share) AS bottomup_value_bn,
  (w.outlets_supermarket * w.units_supermarket * ai.supermarket_g + w.outlets_convenience * w.units_convenience * ai.convenience_g
   + w.outlets_drugstore * w.units_drugstore * ai.drugstore_g
   + w.outlets_coffee_specialist * w.units_coffee_specialist * ai.coffee_specialist_g) * 52 / 1e9 / (1 - w.online_share) AS bottomup_volume_kt
FROM w, f, ai, basket b, out_supply_gbe s;

-- one row per approach, low / central / high
CREATE OR REPLACE TABLE out_sizing_approaches AS
WITH long AS (
  SELECT scenario, 'top-down (FIES x households)' AS approach, 1 AS k, topdown_value_bn AS value_bn, topdown_volume_kt AS volume_kt FROM sizing
  UNION ALL SELECT scenario, 'supply (imports -> home use)', 2, supply_value_bn, supply_volume_kt FROM sizing
  UNION ALL SELECT scenario, 'bottom-up (audit x outlets)', 3, bottomup_value_bn, bottomup_volume_kt FROM sizing)
SELECT approach, k,
  ROUND(MAX(value_bn) FILTER (WHERE scenario = 'low'), 1)      AS value_low_bn,
  ROUND(MAX(value_bn) FILTER (WHERE scenario = 'central'), 1)  AS value_central_bn,
  ROUND(MAX(value_bn) FILTER (WHERE scenario = 'high'), 1)     AS value_high_bn,
  ROUND(MAX(volume_kt) FILTER (WHERE scenario = 'low'), 1)     AS volume_low_kt,
  ROUND(MAX(volume_kt) FILTER (WHERE scenario = 'central'), 1) AS volume_central_kt,
  ROUND(MAX(volume_kt) FILTER (WHERE scenario = 'high'), 1)    AS volume_high_kt,
  'use' AS status
FROM long GROUP BY approach, k ORDER BY k;

-- E7: the circular version. Scale the bottom-up rate of sale so that it hits the FIES top-down figure, then
-- "validate" it against the same FIES figure: a perfect match that proves nothing. Validation must use supply.
CREATE OR REPLACE TABLE out_sizing_circular AS
SELECT ROUND(t.value_central_bn / b.value_central_bn, 4)                   AS calibration_factor,
       ROUND(b.value_central_bn * (t.value_central_bn / b.value_central_bn), 1) AS circular_value_bn,
       ROUND(b.value_central_bn * (t.value_central_bn / b.value_central_bn) / t.value_central_bn - 1, 4) AS gap_vs_fies_topdown,
       ROUND(b.value_central_bn * (t.value_central_bn / b.value_central_bn) / s.value_central_bn - 1, 4) AS gap_vs_supply,
       'do not use: calibrated and validated on the same FIES figure (circular)' AS status
FROM out_sizing_approaches t, out_sizing_approaches b, out_sizing_approaches s
WHERE t.k = 1 AND b.k = 3 AND s.k = 2;

-- triangulation: each valid approach vs the supply approach (independent of FIES and of the audit rate of sale)
CREATE OR REPLACE TABLE out_sizing_triangulation AS
SELECT a.approach, a.value_central_bn, a.volume_central_kt,
       ROUND(a.value_central_bn / s.value_central_bn - 1, 4)  AS value_gap_vs_supply,
       ROUND(a.volume_central_kt / s.volume_central_kt - 1, 4) AS volume_gap_vs_supply,
       ROUND(a.value_central_bn / AVG(a.value_central_bn) OVER () - 1, 4) AS value_gap_vs_mean
FROM out_sizing_approaches a, (SELECT * FROM out_sizing_approaches WHERE k = 2) s ORDER BY a.k;

CREATE OR REPLACE TABLE out_sizing_final AS
SELECT FLOOR(MIN(value_central_bn) / 10) * 10                        AS range_low_bn,
       CEIL(MAX(value_central_bn) / 10) * 10                         AS range_high_bn,
       ROUND(AVG(value_central_bn), 0)                               AS central_bn,
       ROUND(MIN(volume_central_kt), 0)                              AS volume_low_kt,
       ROUND(MAX(volume_central_kt), 0)                              AS volume_high_kt,
       ROUND(MAX(value_central_bn) / MIN(value_central_bn) - 1, 4)   AS spread_between_approaches,
       MAX(c.consensus_by_org)                                       AS interview_value_growth_2026_pct,
       ROUND(AVG(value_central_bn) * (1 + MAX(c.consensus_by_org) / 100), 0) AS indicative_2026_bn
FROM out_sizing_approaches, (SELECT consensus_by_org FROM out_interview_consensus WHERE metric = 'value_growth_pct') c
WHERE status = 'use';

-- every input in one table (the workbook Sizing sheet must reproduce these)
CREATE OR REPLACE TABLE out_sizing_inputs AS
SELECT param, ROUND(MAX(v) FILTER (WHERE scenario = 'low'), 6) AS low, ROUND(MAX(v) FILTER (WHERE scenario = 'central'), 6) AS central,
       ROUND(MAX(v) FILTER (WHERE scenario = 'high'), 6) AS high
FROM p GROUP BY param ORDER BY param;
