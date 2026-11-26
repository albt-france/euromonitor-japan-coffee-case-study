-- 11_price_tracking.sql : what changed on the shelf between Oct 2025 and Oct 2026 (SIMULATED audit, cleaned).
-- Regular (non-promotional) prices of the SAME SKU in the same store, in both waves.
CREATE OR REPLACE TABLE matched AS
SELECT w1.sku_id, w1.store_id, w1.city, w1.channel, w1.brand, w1.segment, w1.auditor,
       w1.pack_size AS size1, w2.pack_size AS size2, w1.regular_price_jpy AS p1, w2.regular_price_jpy AS p2,
       w1.price_per_unit AS ppu1, w2.price_per_unit AS ppu2,
       w2.regular_price_jpy / w1.regular_price_jpy - 1 AS pack_change,
       w2.price_per_unit / w1.price_per_unit - 1       AS ppu_change
FROM audit_clean w1 JOIN audit_clean w2
  ON w1.sku_id = w2.sku_id AND w1.wave = '2025-10' AND w2.wave = '2026-10'
WHERE w1.regular_price_jpy IS NOT NULL AND w2.regular_price_jpy IS NOT NULL;

-- E1: pass-through by segment (median of matched SKU changes)
CREATE OR REPLACE TABLE out_price_change_segment AS
SELECT segment, COUNT(*) AS n_skus, COUNT(DISTINCT store_id) AS n_stores,
       ROUND(MEDIAN(ppu_change), 4) AS median_change_per_unit, ROUND(MEDIAN(pack_change), 4) AS median_change_pack,
       ROUND(QUANTILE_CONT(ppu_change, 0.25), 4) AS p25, ROUND(QUANTILE_CONT(ppu_change, 0.75), 4) AS p75
FROM matched GROUP BY segment
ORDER BY CASE segment WHEN 'beans' THEN 1 WHEN 'ground' THEN 2 WHEN 'capsule' THEN 3 WHEN 'instant' THEN 4
                      WHEN 'stick_mix' THEN 5 WHEN 'rtd_can' THEN 6 ELSE 7 END;

CREATE OR REPLACE TABLE out_price_change_group AS
SELECT CASE WHEN segment IN ('beans', 'ground') THEN 'beans and ground'
            WHEN segment IN ('instant', 'stick_mix') THEN 'instant and stick mix'
            WHEN segment = 'capsule' THEN 'capsules' ELSE 'ready-to-drink (RTD)' END AS segment_group,
       COUNT(*) AS n_skus, ROUND(MEDIAN(ppu_change), 4) AS median_change_per_unit
FROM matched GROUP BY 1 ORDER BY median_change_per_unit DESC;

-- E2 effect: city price change before and after the tax correction (beans and ground)
CREATE OR REPLACE TABLE out_city_change_e2 AS
WITH raw AS (
  SELECT w1.city, MEDIAN(w2.regular_price_jpy / w1.regular_price_jpy - 1) AS raw_change
  FROM audit_raw w1 JOIN audit_raw w2 ON w1.sku_id = w2.sku_id AND w1.wave = '2025-10' AND w2.wave = '2026-10'
  WHERE w1.segment IN ('beans', 'ground') AND w1.pack_size = w2.pack_size
    AND w1.regular_price_jpy IS NOT NULL AND w2.regular_price_jpy IS NOT NULL GROUP BY w1.city)
SELECT m.city, COUNT(DISTINCT m.store_id) AS n_stores, ROUND(MAX(r.raw_change), 4) AS change_before_fix,
       ROUND(MEDIAN(m.pack_change), 4) AS change_after_fix
FROM matched m JOIN raw r USING (city)
WHERE m.segment IN ('beans', 'ground') AND m.size1 = m.size2 GROUP BY m.city ORDER BY m.city;

-- E5: shrinkflation = smaller pack, same pack price (|change| < 1%)
CREATE OR REPLACE TABLE shrink AS
SELECT *, size2 < size1 AND ABS(pack_change) < 0.01 AS is_shrink FROM matched;
CREATE OR REPLACE TABLE out_shrinkflation AS
SELECT brand, segment, size1, size2, COUNT(*) AS n_skus, COUNT(DISTINCT store_id) AS n_stores,
       ROUND(MEDIAN(pack_change), 4) AS median_pack_change, ROUND(MEDIAN(ppu_change), 4) AS median_change_per_gram
FROM shrink WHERE is_shrink GROUP BY ALL ORDER BY n_skus DESC;

-- E4: Simpson's paradox, Kyoto vs Tokyo, beans and ground, wave 1 (mean price per gram over audited lines)
CREATE OR REPLACE TABLE out_simpson AS
WITH b AS (SELECT * FROM audit_clean WHERE segment IN ('beans', 'ground') AND wave = '2025-10'
           AND price_per_unit IS NOT NULL AND city IN ('Tokyo', 'Kyoto'))
SELECT city, channel, COUNT(DISTINCT store_id) AS n_stores, COUNT(*) AS n_lines, ROUND(AVG(price_per_unit), 3) AS mean_jpy_per_g
FROM b GROUP BY city, channel
UNION ALL
SELECT city, 'all channels', COUNT(DISTINCT store_id), COUNT(*), ROUND(AVG(price_per_unit), 3) FROM b GROUP BY city
ORDER BY channel, city;

-- price per unit by segment x channel x wave (median), for charts
CREATE OR REPLACE TABLE out_price_segment_channel AS
SELECT segment, channel, wave, COUNT(DISTINCT store_id) AS n_stores, COUNT(*) AS n_lines,
       ROUND(MEDIAN(price_per_unit), 3) AS median_price_per_unit
FROM audit_clean WHERE price_per_unit IS NOT NULL
GROUP BY ALL HAVING COUNT(DISTINCT store_id) >= 5 ORDER BY segment, channel, wave;

-- city x channel, beans and ground (published groups have at least 5 stores)
CREATE OR REPLACE TABLE out_price_city_channel AS
SELECT city, channel, wave, COUNT(DISTINCT store_id) AS n_stores, ROUND(MEDIAN(price_per_unit), 3) AS median_jpy_per_g
FROM audit_clean WHERE segment IN ('beans', 'ground') AND price_per_unit IS NOT NULL
GROUP BY ALL HAVING COUNT(DISTINCT store_id) >= 5 ORDER BY city, channel, wave;

-- availability: out-of-stock rate and promotion rate by channel and wave
CREATE OR REPLACE TABLE out_availability AS
SELECT channel, wave, COUNT(DISTINCT store_id) AS n_stores, ROUND(AVG(out_of_stock::INT), 4) AS oos_rate,
       ROUND(AVG(promo::INT), 4) AS promo_rate
FROM audit_clean GROUP BY ALL ORDER BY channel, wave;
