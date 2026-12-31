-- One row per state for the latest quarter: size, usage, merchant cover, growth.
WITH latest AS (SELECT MAX(quarter_id) AS qid FROM dim_quarter),
cur AS (SELECT f.* FROM fact_state_quarter f, latest WHERE quarter_id = qid),
prv AS (SELECT f.* FROM fact_state_quarter f, latest WHERE quarter_id = qid - 10)
SELECT s.state,
       ROUND(cur.txn_count / 1e6, 1)                              AS payments_mn,
       ROUND(cur.users / 1e6, 2)                                  AS users_mn,
       ROUND(1.0 * cur.txn_count / cur.users, 1)                  AS payments_per_user,
       ROUND(1000.0 * cur.merchants / cur.users, 1)               AS merchants_per_1000_users,
       ROUND(100.0 * cur.txn_count / prv.txn_count - 100, 1)      AS payments_yoy_pct,
       ROUND(100.0 * cur.users / prv.users - 100, 1)              AS users_yoy_pct,
       RANK() OVER (ORDER BY 1.0 * cur.txn_count / cur.users DESC) AS usage_rank,
       RANK() OVER (ORDER BY 1.0 * cur.merchants / cur.users DESC) AS merchant_cover_rank
FROM cur
JOIN prv USING (state_id)
JOIN dim_state s USING (state_id)
ORDER BY cur.txn_count DESC;
