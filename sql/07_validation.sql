-- District totals must equal state totals (transaction counts) in every state-quarter.
WITH a AS (
    SELECT state, year, quarter, SUM(count) AS c FROM aggregated_transaction GROUP BY state, year, quarter
), m AS (
    SELECT state, year, quarter, SUM(count) AS c FROM map_transaction GROUP BY state, year, quarter
)
SELECT COUNT(*)                                          AS state_quarters,
       SUM(CASE WHEN a.c = m.c THEN 1 ELSE 0 END)        AS exact_matches,
       SUM(CASE WHEN m.c IS NULL THEN 1 ELSE 0 END)      AS missing_in_district_table
FROM a LEFT JOIN m ON a.state = m.state AND a.year = m.year AND a.quarter = m.quarter;
