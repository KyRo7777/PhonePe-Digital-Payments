-- Share of transaction COUNT by payment type per year.
SELECT year,
       transaction_type,
       SUM(count) AS txn_count,
       100.0 * SUM(count) / SUM(SUM(count)) OVER (PARTITION BY year) AS share_pct
FROM aggregated_transaction
GROUP BY year, transaction_type
ORDER BY year, transaction_type;
