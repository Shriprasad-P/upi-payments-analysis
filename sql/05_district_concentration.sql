-- How many districts make up half of all payments?
WITH d AS (
    SELECT s.state, di.district, f.txn_count, f.users
    FROM fact_district_quarter f
    JOIN dim_district di USING (district_id)
    JOIN dim_state s USING (state_id)
    WHERE quarter_id = (SELECT MAX(quarter_id) FROM dim_quarter)
)
SELECT ROW_NUMBER() OVER (ORDER BY txn_count DESC) AS rank,
       state, district,
       ROUND(txn_count / 1e6, 1)                   AS payments_mn,
       ROUND(1.0 * txn_count / users, 1)           AS payments_per_user,
       ROUND(100.0 * SUM(txn_count) OVER (ORDER BY txn_count DESC, district)
             / SUM(txn_count) OVER (), 1)          AS cumulative_share_pct
FROM d
ORDER BY rank;
