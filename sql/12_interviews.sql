-- 12_interviews.sql : SIMULATED trade interviews. Consensus by ORGANISATION (E6: two interviewees from one company
-- count once) and isolated values flagged with a robust z-score on the median absolute deviation (F1: not used).
CREATE OR REPLACE TABLE iv AS
SELECT * FROM read_csv('data/sim/interviews.csv', header = true, auto_detect = true);

CREATE OR REPLACE TABLE out_interview_orgs AS
SELECT org_id, MIN(org_type) AS org_type, COUNT(*) AS n_interviews, STRING_AGG(interview_id, '+' ORDER BY interview_id) AS interviews,
       AVG(value_growth_pct) AS value_growth_pct, AVG(volume_growth_pct) AS volume_growth_pct,
       AVG(shelf_price_rise_pct) AS shelf_price_rise_pct, AVG(home_retail_share_pct) AS home_retail_share_pct,
       AVG(online_share_pct) AS online_share_pct
FROM iv GROUP BY org_id ORDER BY org_id;

-- robust z = 0.6745 * (x - median) / MAD, flag |z| > 3.5 on value or volume growth
CREATE OR REPLACE TABLE out_interview_flags AS
WITH s AS (SELECT MEDIAN(value_growth_pct) AS mv, MEDIAN(volume_growth_pct) AS mq FROM out_interview_orgs),
d AS (SELECT MEDIAN(ABS(o.value_growth_pct - s.mv)) AS dv, MEDIAN(ABS(o.volume_growth_pct - s.mq)) AS dq
      FROM out_interview_orgs o, s)
SELECT o.org_id, o.interviews, o.org_type, o.value_growth_pct, o.volume_growth_pct,
       ROUND(0.6745 * (o.value_growth_pct - s.mv) / d.dv, 2)  AS z_value,
       ROUND(0.6745 * (o.volume_growth_pct - s.mq) / d.dq, 2) AS z_volume,
       ABS(z_value) > 3.5 OR ABS(z_volume) > 3.5               AS isolated_value
FROM out_interview_orgs o, s, d ORDER BY o.org_id;

CREATE OR REPLACE TABLE consensus_base AS
SELECT o.* FROM out_interview_orgs o JOIN out_interview_flags f USING (org_id) WHERE NOT f.isolated_value;

CREATE OR REPLACE TABLE out_interview_consensus AS
WITH m AS (
  SELECT 'value_growth_pct' AS metric, 1 AS k UNION ALL SELECT 'volume_growth_pct', 2 UNION ALL SELECT 'shelf_price_rise_pct', 3
  UNION ALL SELECT 'home_retail_share_pct', 4 UNION ALL SELECT 'online_share_pct', 5),
v AS (
  SELECT metric, k,
    CASE metric WHEN 'value_growth_pct' THEN value_growth_pct WHEN 'volume_growth_pct' THEN volume_growth_pct
      WHEN 'shelf_price_rise_pct' THEN shelf_price_rise_pct WHEN 'home_retail_share_pct' THEN home_retail_share_pct
      ELSE online_share_pct END AS x, 'interview' AS lvl, interview_id AS id
  FROM iv, m
  UNION ALL
  SELECT metric, k,
    CASE metric WHEN 'value_growth_pct' THEN value_growth_pct WHEN 'volume_growth_pct' THEN volume_growth_pct
      WHEN 'shelf_price_rise_pct' THEN shelf_price_rise_pct WHEN 'home_retail_share_pct' THEN home_retail_share_pct
      ELSE online_share_pct END, 'org', org_id
  FROM out_interview_orgs, m)
SELECT metric,
  ROUND(AVG(x) FILTER (WHERE lvl = 'interview'), 2)                                           AS naive_mean_14_interviews,
  ROUND(AVG(x) FILTER (WHERE lvl = 'interview' AND id <> 'I11'), 2)                           AS mean_13_interviews_no_isolated,
  ROUND(AVG(x) FILTER (WHERE lvl = 'org' AND id IN (SELECT org_id FROM consensus_base)), 2)   AS consensus_by_org,
  ROUND(QUANTILE_CONT(x, 0.25) FILTER (WHERE lvl = 'org' AND id IN (SELECT org_id FROM consensus_base)), 2) AS p25_by_org,
  ROUND(QUANTILE_CONT(x, 0.75) FILTER (WHERE lvl = 'org' AND id IN (SELECT org_id FROM consensus_base)), 2) AS p75_by_org,
  COUNT(*) FILTER (WHERE lvl = 'org' AND id IN (SELECT org_id FROM consensus_base))           AS n_orgs_used
FROM v GROUP BY metric, k ORDER BY k;

-- interview list for the report (codes and generic roles only)
CREATE OR REPLACE TABLE out_interviews AS
SELECT i.interview_id, i.org_id, i.org_type, i.role, i.interview_date, i.mode, i.value_growth_pct, i.volume_growth_pct,
       i.shelf_price_rise_pct, i.home_retail_share_pct, i.online_share_pct, i.confidence, i.notes,
       f.isolated_value, (SELECT COUNT(*) FROM iv j WHERE j.org_id = i.org_id) > 1 AS shared_organisation
FROM iv i JOIN out_interview_flags f USING (org_id) ORDER BY i.interview_id;
