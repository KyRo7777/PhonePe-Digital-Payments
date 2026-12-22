-- Top 10 districts by 2025 value, with their share and the cumulative share of all districts.
WITH d AS (
    SELECT state, district, SUM(amount) AS amount
    FROM map_transaction
    WHERE year = 2025
    GROUP BY state, district
), r AS (
    SELECT state, district, amount,
           RANK() OVER (ORDER BY amount DESC)        AS rnk,
           100.0 * amount / SUM(amount) OVER ()      AS share_pct,
           COUNT(*) OVER ()                          AS n_districts
    FROM d
)
SELECT rnk, state, district, amount, share_pct,
       SUM(share_pct) OVER (ORDER BY rnk) AS cumulative_share_pct,
       n_districts
FROM r
WHERE rnk <= 10
ORDER BY rnk;
