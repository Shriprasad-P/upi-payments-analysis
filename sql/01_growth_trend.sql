-- How fast are payments growing, and is growth slowing?
WITH national AS (
    SELECT quarter_id,
           SUM(txn_count)  AS payments,
           SUM(txn_amount) AS rupees,
           SUM(users)      AS users,
           SUM(merchants)  AS merchants
    FROM fact_state_quarter
    GROUP BY quarter_id
)
SELECT q.label                                                            AS quarter,
       ROUND(payments / 1e9, 2)                                           AS payments_bn,
       ROUND(100.0 * payments / LAG(payments, 4) OVER w - 100, 1)         AS payments_yoy_pct,
       ROUND(users / 1e6, 1)                                              AS users_mn,
       ROUND(100.0 * users / LAG(users, 4) OVER w - 100, 1)               AS users_yoy_pct,
       ROUND(1.0 * payments / users, 1)                                   AS payments_per_user,
       ROUND(rupees / payments, 0)                                        AS avg_payment_inr
FROM national JOIN dim_quarter q USING (quarter_id)
WINDOW w AS (ORDER BY quarter_id)
ORDER BY quarter_id;
