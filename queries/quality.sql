-- Connect to data/audit.duckdb after running cyber_audit.catalog.build_catalog().
SELECT source_id,
       COUNT(*) AS rows,
       SUM(binary_target) AS attack_rows,
       COUNT(*) - SUM(binary_target) AS benign_rows
FROM traffic
GROUP BY source_id
ORDER BY source_id;
