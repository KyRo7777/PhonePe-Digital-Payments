-- National value (rupees), transaction count and average ticket size (ATV) per year.
-- Value comes from the district table: it is the only one with amounts.
SELECT year,
       SUM(amount) / 1e12            AS value_lakh_crore,
       SUM(count)                    AS txn_count,
       SUM(amount) * 1.0 / SUM(count) AS atv
FROM map_transaction
GROUP BY year
ORDER BY year;
