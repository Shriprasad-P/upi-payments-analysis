-- What are people paying for? Share of payments by category.
SELECT q.label AS quarter,
       category,
       ROUND(SUM(txn_count) / 1e9, 2) AS payments_bn,
       ROUND(100.0 * SUM(txn_count)
             / SUM(SUM(txn_count)) OVER (PARTITION BY quarter_id), 1) AS share_pct
FROM fact_category JOIN dim_quarter q USING (quarter_id)
GROUP BY quarter_id, q.label, category
ORDER BY quarter_id, category;
