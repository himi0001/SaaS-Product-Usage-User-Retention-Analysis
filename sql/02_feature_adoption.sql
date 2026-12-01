WITH first_use AS (
    SELECT e.user_id, e.feature,
           MIN(julianday(e.event_date) - julianday(u.signup_date)) AS days_to_first_use
    FROM events e JOIN users u USING (user_id)
    WHERE e.event_name = 'feature_used'
    GROUP BY e.user_id, e.feature
)
SELECT feature,
       COUNT(*) AS users,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM users), 1) AS adoption_pct,
       ROUND(100.0 * SUM(days_to_first_use <= 6) / (SELECT COUNT(*) FROM users), 1) AS first_week_adoption_pct,
       ROUND(AVG(days_to_first_use), 1) AS avg_days_to_first_use
FROM first_use
GROUP BY feature
ORDER BY adoption_pct DESC;
