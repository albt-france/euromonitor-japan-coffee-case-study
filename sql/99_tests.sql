-- 99_tests.sql : automated checks. src/run_sql.py fails if any test returns passed = false.
-- K = public data and keys, Q = data quality, P = privacy, E1..E8 = the 8 simulated events (each FOUND by a rule),
-- F1 = the false signal is NOT used, X = the workbook reproduces the SQL.
CREATE OR REPLACE TABLE tests AS
SELECT 'K01 FIES long format: 53 rows (national + 52 cities) for every item and unit' AS test,
       MIN(n) = 53 AND MAX(n) = 53 AS passed, COUNT(*) || ' item/unit pairs' AS detail
FROM (SELECT item, unit, COUNT(*) AS n FROM fies GROUP BY item, unit)
UNION ALL
SELECT 'K02 FIES national coffee = JPY 8,389 and 2,544 g (JPY 3.30/g)',
       national_coffee_jpy = 8389 AND national_coffee_g = 2544 AND ROUND(national_jpy_per_g, 2) = 3.30,
       national_coffee_jpy || ' JPY, ' || national_coffee_g || ' g' FROM out_fies_summary
UNION ALL
SELECT 'K03 AJCA: 2025 green total 359,382 t, equal to the top-24 file total in kg (two units)',
       g.tonnes = 359382 AND ABS(t.kg / 1000 - g.tonnes) < 1, g.tonnes || ' t vs ' || ROUND(t.kg / 1000, 1) || ' t'
FROM ajca_green g JOIN ajca_top24 t ON t.year = g.year AND t.rank = 0 WHERE g.country = 'Total' AND g.year = 2025
UNION ALL
SELECT 'K04 Comtrade: 11 years x 3 HS codes, one call per year', COUNT(*) = 33, COUNT(*) || ' rows' FROM comtrade
UNION ALL
SELECT 'K05 AJCA and Comtrade green volumes within 5% every common year (definitions differ: decaf)',
       MAX(ABS(gap)) < 0.05, 'max gap ' || ROUND(100 * MAX(ABS(gap)), 1) || '%' FROM out_source_crosscheck
UNION ALL
SELECT 'Q01 audit line ids unique, every SKU in both waves', COUNT(DISTINCT line_id) = COUNT(*)
       AND (SELECT COUNT(*) FROM (SELECT sku_id FROM audit_raw GROUP BY sku_id HAVING COUNT(*) <> 2)) = 0,
       COUNT(*) || ' lines' FROM audit_raw
UNION ALL
SELECT 'Q02 price per unit plausible after cleaning (packaged 0.5-30 JPY/g, RTD 0.1-2 JPY/ml)',
       COUNT(*) FILTER (WHERE (unit = 'g' AND price_per_unit NOT BETWEEN 0.5 AND 30)
                          OR (unit = 'ml' AND price_per_unit NOT BETWEEN 0.1 AND 2)) = 0,
       'range ' || ROUND(MIN(price_per_unit), 2) || ' to ' || ROUND(MAX(price_per_unit), 2) FROM audit_clean WHERE price_per_unit IS NOT NULL
UNION ALL
SELECT 'Q03 visits on working days only (no weekend, no Japanese public holiday)',
       COUNT(*) FILTER (WHERE DAYOFWEEK(CAST(visit_date AS DATE)) IN (0, 6)
                          OR CAST(visit_date AS DATE) IN (SELECT CAST(date AS DATE) FROM read_csv('data/public/japan_holidays.csv', header = true))) = 0,
       COUNT(*) || ' visits' FROM visit_plan
UNION ALL
SELECT 'Q04 sample = 120 real OSM points, all in the frame', COUNT(*) = 120 AND COUNT(*) FILTER (WHERE point_id NOT IN (SELECT point_id FROM osm)) = 0,
       COUNT(*) || ' stores' FROM sample_frame
UNION ALL
SELECT 'P01 published store files carry no name, address or coordinate column',
       COUNT(*) FILTER (WHERE regexp_matches(lower(column_name), 'name|addr|^lat|^lon|osm')) = 0,
       STRING_AGG(table_name || '.' || column_name, ', ') FILTER (WHERE regexp_matches(lower(column_name), 'name|addr|^lat|^lon|osm'))
FROM information_schema.columns WHERE table_name IN ('osm', 'sample_frame', 'audit_raw', 'iv')
UNION ALL
SELECT 'P02 no published store group under 5 stores', MIN(n) >= 5, 'min ' || MIN(n) || ' stores'
FROM (SELECT n_stores AS n FROM out_price_city_channel UNION ALL SELECT n_stores FROM out_price_segment_channel
      UNION ALL SELECT n_stores FROM out_simpson UNION ALL SELECT n_stores FROM out_e2_auditor_check
      UNION ALL SELECT n_stores FROM out_city_change_e2 UNION ALL SELECT n_stores FROM out_availability
      UNION ALL SELECT n_stores FROM out_sizing_audit_inputs UNION ALL SELECT n_stores FROM out_shrinkflation)
UNION ALL
SELECT 'P03 interviewees are codes with generic roles (I01..I14), no person column',
       COUNT(*) = 14 AND COUNT(*) FILTER (WHERE NOT regexp_matches(interview_id, '^I[0-9]{2}$')) = 0, COUNT(*) || ' interviews' FROM iv
UNION ALL
SELECT 'E1 pass-through found: beans/ground about +22%, instant +9%, RTD +6% per unit (median, matched SKUs)',
       MAX(median_change_per_unit) FILTER (WHERE segment IN ('beans', 'ground')) BETWEEN 0.19 AND 0.26
       AND MIN(median_change_per_unit) FILTER (WHERE segment IN ('beans', 'ground')) BETWEEN 0.19 AND 0.26
       AND MAX(median_change_per_unit) FILTER (WHERE segment = 'instant') BETWEEN 0.06 AND 0.12
       AND MAX(median_change_per_unit) FILTER (WHERE segment LIKE 'rtd%') BETWEEN 0.03 AND 0.09
       AND MIN(median_change_per_unit) FILTER (WHERE segment LIKE 'rtd%') BETWEEN 0.03 AND 0.09,
       STRING_AGG(segment || ' ' || ROUND(100 * median_change_per_unit, 1) || '%', ', ') FROM out_price_change_segment
UNION ALL
SELECT 'E2 tax-exclusive prices found: only AU3 / Osaka / 2026-10 flagged, Osaka in line after x1.08',
       (SELECT COUNT(*) FROM out_e2_auditor_check WHERE flagged_tax_exclusive) = 1
       AND (SELECT auditor || '/' || city || '/' || wave FROM out_e2_auditor_check WHERE flagged_tax_exclusive) = 'AU3/Osaka/2026-10'
       AND ABS(MAX(change_after_fix) FILTER (WHERE city = 'Osaka') - MEDIAN(change_after_fix) FILTER (WHERE city <> 'Osaka')) < 0.03
       AND MAX(change_before_fix) FILTER (WHERE city = 'Osaka') < MEDIAN(change_after_fix) FILTER (WHERE city <> 'Osaka') - 0.05,
       'Osaka before ' || ROUND(100 * MAX(change_before_fix) FILTER (WHERE city = 'Osaka'), 1) || '%, after '
       || ROUND(100 * MAX(change_after_fix) FILTER (WHERE city = 'Osaka'), 1) || '%' FROM out_city_change_e2
UNION ALL
SELECT 'E3 unit errors found: RTD sizes x10 divided by 10 (6 lines), RTD g -> ml, max RTD size 600 ml',
       COUNT(*) FILTER (WHERE fix_e3_size) = 6 AND COUNT(*) FILTER (WHERE fix_e3_unit) > 0
       AND MAX(pack_size) FILTER (WHERE segment LIKE 'rtd%') <= 600 AND COUNT(*) FILTER (WHERE segment LIKE 'rtd%' AND unit <> 'ml') = 0,
       COUNT(*) FILTER (WHERE fix_e3_size) || ' size fixes, ' || COUNT(*) FILTER (WHERE fix_e3_unit) || ' unit fixes' FROM audit_clean
UNION ALL
SELECT 'E4 Simpson found: Kyoto dearer than Tokyo in total, cheaper in every shared channel (beans and ground)',
       MAX(mean_jpy_per_g) FILTER (WHERE city = 'Kyoto' AND channel = 'all channels') > MAX(mean_jpy_per_g) FILTER (WHERE city = 'Tokyo' AND channel = 'all channels')
       AND (SELECT COUNT(*) FROM out_simpson k JOIN out_simpson t ON k.channel = t.channel AND k.city = 'Kyoto' AND t.city = 'Tokyo'
            WHERE k.channel <> 'all channels' AND k.mean_jpy_per_g >= t.mean_jpy_per_g) = 0
       AND (SELECT COUNT(*) FROM out_simpson k JOIN out_simpson t ON k.channel = t.channel AND k.city = 'Kyoto' AND t.city = 'Tokyo'
            WHERE k.channel <> 'all channels') >= 3,
       'all channels: Kyoto ' || MAX(mean_jpy_per_g) FILTER (WHERE city = 'Kyoto' AND channel = 'all channels') || ' vs Tokyo '
       || MAX(mean_jpy_per_g) FILTER (WHERE city = 'Tokyo' AND channel = 'all channels') FROM out_simpson
UNION ALL
SELECT 'E5 shrinkflation found: only Brand C ground 200 g -> 180 g at the same price, +11% per gram',
       COUNT(*) = 1 AND MAX(brand) = 'Brand C' AND MAX(segment) = 'ground' AND MAX(size1) = 200 AND MAX(size2) = 180
       AND MAX(median_change_per_gram) BETWEEN 0.10 AND 0.12 AND MAX(n_skus) >= 40,
       MAX(n_skus) || ' SKUs, ' || ROUND(100 * MAX(median_change_per_gram), 1) || '% per gram' FROM out_shrinkflation
UNION ALL
SELECT 'E6 double counting found: I05 and I09 share ORG04 and count once (12 organisations used)',
       (SELECT interviews FROM out_interview_orgs WHERE org_id = 'ORG04') = 'I05+I09'
       AND (SELECT n_orgs_used FROM out_interview_consensus WHERE metric = 'value_growth_pct') = 12
       AND (SELECT COUNT(*) FROM out_interview_orgs) = 13,
       (SELECT 'naive ' || mean_13_interviews_no_isolated || '% vs by org ' || consensus_by_org || '%' FROM out_interview_consensus WHERE metric = 'value_growth_pct')
UNION ALL
SELECT 'E7 circular validation found: calibrated bottom-up matches FIES exactly and is excluded from the range',
       ABS(c.gap_vs_fies_topdown) < 0.0005 AND c.status LIKE 'do not use%'
       AND (SELECT COUNT(*) FROM out_sizing_approaches WHERE status = 'use') = 3 AND ABS(c.gap_vs_supply) > 0.001,
       'gap vs FIES ' || c.gap_vs_fies_topdown || ', vs supply ' || ROUND(100 * c.gap_vs_supply, 1) || '%' FROM out_sizing_circular c
UNION ALL
SELECT 'E8 isolated value found: I11 (-30%) flagged by robust z-score, explained by a lost contract',
       f.isolated_value AND ABS(f.z_value) > 3.5 AND i.notes ILIKE '%lost%contract%'
       AND (SELECT COUNT(*) FROM out_interview_flags WHERE isolated_value) = 1,
       'z = ' || f.z_value FROM out_interview_flags f JOIN iv i ON i.org_id = f.org_id WHERE i.interview_id = 'I11'
UNION ALL
SELECT 'F1 false signal not used: I11 absent from the consensus, which stays positive',
       (SELECT org_id FROM iv WHERE interview_id = 'I11') NOT IN (SELECT org_id FROM consensus_base)
       AND consensus_by_org > 0 AND naive_mean_14_interviews < consensus_by_org - 2,
       'consensus ' || consensus_by_org || '% vs naive mean with I11 ' || naive_mean_14_interviews || '%'
FROM out_interview_consensus WHERE metric = 'value_growth_pct'
UNION ALL
SELECT 'X01 workbook (recalculated) reproduces the SQL sizing within 0.1%', BOOL_AND(ok), COUNT(*) || ' values compared'
FROM read_csv('data/output/workbook_check.csv', header = true, auto_detect = true)
UNION ALL
SELECT 'X02 final range built from the three valid approaches only, low < high', range_low_bn < range_high_bn
       AND range_low_bn <= central_bn AND central_bn <= range_high_bn, range_low_bn || ' to ' || range_high_bn || ' JPY bn'
FROM out_sizing_final;
