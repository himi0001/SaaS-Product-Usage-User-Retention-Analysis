-- Share of each signup-month cohort active in each later calendar month.
WITH monthly AS (
    SELECT DISTINCT user_id, date(event_date, 'start of month') AS activity_month
    FROM activity_days
),
cohorts AS (
    SELECT user_id, date(signup_date, 'start of month') AS cohort_month FROM users
),
sizes AS (
    SELECT cohort_month, COUNT(*) AS cohort_size FROM cohorts GROUP BY cohort_month
)
SELECT c.cohort_month,
       (CAST(strftime('%Y', m.activity_month) AS INT) - CAST(strftime('%Y', c.cohort_month) AS INT)) * 12
      + CAST(strftime('%m', m.activity_month) AS INT) - CAST(strftime('%m', c.cohort_month) AS INT) AS month_index,
       COUNT(*) AS active_users,
       s.cohort_size,
       ROUND(100.0 * COUNT(*) / s.cohort_size, 1) AS retention_pct
FROM monthly m
JOIN cohorts c USING (user_id)
JOIN sizes s USING (cohort_month)
GROUP BY c.cohort_month, month_index
ORDER BY c.cohort_month, month_index;
