-- Each quarter's share of its year's value, 2021-2025.
WITH q AS (
    SELECT year, quarter, SUM(amount) AS amount
    FROM map_transaction
    WHERE year BETWEEN 2021 AND 2025
    GROUP BY year, quarter
)
SELECT year, quarter, 100.0 * amount / SUM(amount) OVER (PARTITION BY year) AS share_pct
FROM q
ORDER BY year, quarter;
