-- 10_audit_clean.sql : SIMULATED shelf audit, cleaning rules written in docs/data_issues_log.md.
--   E2  tax-exclusive prices typed by one auditor in one city and wave -> detected, multiplied by 1.08
--   E3  RTD sizes typed with unit 'g' (normalised to ml) and sizes typed x10 (divided by 10)
CREATE OR REPLACE TABLE audit_raw AS
SELECT * FROM read_csv('data/sim/shelf_audit.csv', header = true, auto_detect = true);
CREATE OR REPLACE TABLE store_frame AS
SELECT * FROM read_csv('data/sim/store_frame.csv', header = true, auto_detect = true);
CREATE OR REPLACE TABLE visit_plan AS
SELECT * FROM read_csv('data/sim/visit_plan.csv', header = true, auto_detect = true);

-- E2 rule: Japanese tax-exclusive list prices end in 8 (JPY 398, 598...). Once 8% tax is added the last digit is
-- spread out (about 10% end in 8). A group (auditor x city x wave) where most prices end in 8 typed the wrong price.
CREATE OR REPLACE TABLE out_e2_auditor_check AS
SELECT auditor, city, wave, COUNT(*) AS n_lines, COUNT(DISTINCT store_id) AS n_stores,
       ROUND(AVG(CASE WHEN regular_price_jpy % 10 = 8 THEN 1 ELSE 0 END), 3) AS share_ending_8,
       share_ending_8 > 0.5 AS flagged_tax_exclusive
FROM audit_raw WHERE regular_price_jpy IS NOT NULL
GROUP BY auditor, city, wave ORDER BY auditor, city, wave;

CREATE OR REPLACE TABLE audit_clean AS
WITH med AS (SELECT segment, MEDIAN(pack_size) AS median_size FROM audit_raw GROUP BY segment),
fixed AS (
  SELECT a.line_id, a.sku_id, a.store_id, a.city, a.channel, a.wave, a.auditor, a.brand, a.segment,
         a.promo, a.out_of_stock, a.facings,
         COALESCE(e.flagged_tax_exclusive, FALSE) AND a.regular_price_jpy IS NOT NULL    AS fix_e2,
         CASE WHEN e.flagged_tax_exclusive THEN ROUND(a.regular_price_jpy * 1.08) ELSE a.regular_price_jpy END AS regular_price_jpy,
         CASE WHEN e.flagged_tax_exclusive THEN ROUND(a.shelf_price_jpy * 1.08) ELSE a.shelf_price_jpy END     AS shelf_price_jpy,
         a.segment LIKE 'rtd%' AND a.unit <> 'ml'                                       AS fix_e3_unit,
         CASE WHEN a.segment LIKE 'rtd%' THEN 'ml' ELSE 'g' END                         AS unit,
         a.pack_size > 3 * m.median_size                                                AS fix_e3_size,
         CASE WHEN a.pack_size > 3 * m.median_size THEN a.pack_size / 10 ELSE a.pack_size END AS pack_size,
         a.segment IN ('beans', 'ground', 'instant', 'stick_mix', 'capsule')            AS at_home
  FROM audit_raw a
  LEFT JOIN out_e2_auditor_check e USING (auditor, city, wave)
  JOIN med m USING (segment))
SELECT *, ROUND(regular_price_jpy / pack_size, 4) AS price_per_unit,   -- JPY per g (packaged) or per ml (RTD)
          ROUND(shelf_price_jpy / pack_size, 4)   AS shelf_price_per_unit
FROM fixed;

CREATE OR REPLACE TABLE out_cleaning_summary AS
SELECT 'E2 tax-exclusive prices x1.08' AS rule, COUNT(*) FILTER (WHERE fix_e2) AS lines_fixed FROM audit_clean
UNION ALL SELECT 'E3 RTD unit g -> ml', COUNT(*) FILTER (WHERE fix_e3_unit) FROM audit_clean
UNION ALL SELECT 'E3 RTD size typed x10 -> /10', COUNT(*) FILTER (WHERE fix_e3_size) FROM audit_clean
UNION ALL SELECT 'lines out of stock (no price)', COUNT(*) FILTER (WHERE out_of_stock) FROM audit_clean
UNION ALL SELECT 'lines on promotion (regular price kept)', COUNT(*) FILTER (WHERE promo) FROM audit_clean
UNION ALL SELECT 'lines in total', COUNT(*) FROM audit_clean;

-- cleaned audit for the workbook (no store attributes beyond city and channel)
CREATE OR REPLACE TABLE out_audit_clean AS
SELECT line_id, sku_id, store_id, city, channel, wave, auditor, brand, segment, pack_size, unit, regular_price_jpy,
       shelf_price_jpy, promo, out_of_stock, facings, price_per_unit, at_home, fix_e2, fix_e3_unit, fix_e3_size
FROM audit_clean ORDER BY line_id;
