-- 03_store_frame.sql : real sampling frame from OpenStreetMap (ODbL) and the stratified audit sample.
-- Public per-point file has no name, address, OSM id, coordinates or chain name (chain flag only);
-- chain brands appear only as aggregated outlet COUNTS (osm_chain_counts.csv).
CREATE OR REPLACE TABLE osm AS
SELECT * FROM read_csv('data/public/osm_points_anon.csv', header = true, auto_detect = true);
CREATE OR REPLACE TABLE osm_coverage AS
SELECT * FROM read_csv('data/public/osm_coverage.csv', header = true, auto_detect = true);
CREATE OR REPLACE TABLE sample_frame AS
SELECT * FROM read_csv('data/sim/store_frame.csv', header = true, auto_detect = true);

CREATE OR REPLACE TABLE out_osm_counts AS
SELECT city, channel, COUNT(*) AS n_points, COUNT(*) FILTER (WHERE is_chain) AS n_chain_outlets,
       ROUND(COUNT(*) FILTER (WHERE is_chain) / COUNT(*), 3) AS chain_share
FROM osm GROUP BY city, channel ORDER BY city, channel;

-- largest chains by channel (counts only, cafes and convenience stores mainly)
CREATE OR REPLACE TABLE out_chain_top AS
SELECT * FROM (
  SELECT channel, chain, SUM(outlets) AS outlets, COUNT(DISTINCT city) AS n_cities,
         ROUND(SUM(outlets) / SUM(SUM(outlets)) OVER (PARTITION BY channel), 3) AS share_of_chain_outlets,
         ROW_NUMBER() OVER (PARTITION BY channel ORDER BY SUM(outlets) DESC, chain) AS rk
  FROM read_csv('data/public/osm_chain_counts.csv', header = true, auto_detect = true)
  WHERE chain <> 'unnamed chain'
  GROUP BY channel, chain)
WHERE rk <= 5 ORDER BY channel, rk;

-- channel mix of the frame (used to read the audit sample against the real store landscape)
CREATE OR REPLACE TABLE out_channel_mix AS
SELECT channel, COUNT(*) AS n_points, ROUND(COUNT(*) / SUM(COUNT(*)) OVER (), 3) AS share_points
FROM osm WHERE channel <> 'cafe' GROUP BY channel ORDER BY n_points DESC;

-- stratified sample: allocation vs frame
CREATE OR REPLACE TABLE out_sample_allocation AS
SELECT f.city, f.channel, f.n_points AS frame_points, COALESCE(s.n, 0) AS sampled_stores,
       ROUND(COALESCE(s.n, 0) / f.n_points, 4) AS sampling_fraction
FROM out_osm_counts f
LEFT JOIN (SELECT city, channel, COUNT(*) AS n FROM sample_frame GROUP BY ALL) s USING (city, channel)
WHERE f.channel <> 'cafe' ORDER BY f.city, f.channel;
