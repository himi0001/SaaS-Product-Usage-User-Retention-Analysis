-- Monthly churn: users active last month who were not active at all this month.
WITH monthly AS (
    SELECT user_id, date(event_date, 'start of month') AS month, COUNT(*) AS active_days
    FROM activity_days GROUP BY 1, 2
),
engagement AS (
    SELECT month, COUNT(*) AS mau, AVG(active_days) AS avg_active_days
    FROM monthly GROUP BY month
),
churn AS (
    SELECT date(p.month, '+1 month') AS month,
           COUNT(*) AS prior_active,
           SUM(c.user_id IS NULL) AS churned
    FROM monthly p
    LEFT JOIN monthly c
           ON c.user_id = p.user_id AND c.month = date(p.month, '+1 month')
    GROUP BY 1
)
SELECT e.month, e.mau, ROUND(e.avg_active_days, 2) AS avg_active_days,
       c.prior_active, c.churned,
       ROUND(100.0 * c.churned / c.prior_active, 1) AS churn_pct
FROM engagement e LEFT JOIN churn c USING (month)
ORDER BY e.month;
