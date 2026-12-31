-- Where would raising usage to the national average add the most payments?
-- Large states only (10 million+ registered users).
WITH cur AS (
    SELECT * FROM fact_state_quarter
    WHERE quarter_id = (SELECT MAX(quarter_id) FROM dim_quarter)
),
nat AS (SELECT 1.0 * SUM(txn_count) / SUM(users) AS avg_usage FROM cur)
SELECT s.state,
       ROUND(cur.users / 1e6, 1)                              AS users_mn,
       ROUND(1.0 * cur.txn_count / cur.users, 1)              AS payments_per_user,
       ROUND(nat.avg_usage, 1)                                AS national_avg,
       ROUND(1000.0 * cur.merchants / cur.users, 1)           AS merchants_per_1000_users,
       ROUND((nat.avg_usage * cur.users - cur.txn_count) / 1e6, 0) AS extra_payments_mn
FROM cur, nat
JOIN dim_state s USING (state_id)
WHERE cur.users >= 10e6
  AND 1.0 * cur.txn_count / cur.users < nat.avg_usage
ORDER BY extra_payments_mn DESC;
