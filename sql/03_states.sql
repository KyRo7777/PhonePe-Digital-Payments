-- 2025 value by state: share of the national total and growth over 2024.
WITH s AS (
    SELECT state, year, SUM(amount) AS amount
    FROM map_transaction
    WHERE year IN (2024, 2025)
    GROUP BY state, year
)
SELECT a.state,
       a.amount                                   AS amount_2025,
       100.0 * a.amount / SUM(a.amount) OVER ()   AS share_2025_pct,
       100.0 * (a.amount / b.amount - 1)          AS yoy_2025_pct
FROM s a
JOIN s b ON a.state = b.state AND a.year = 2025 AND b.year = 2024
ORDER BY a.amount DESC;
