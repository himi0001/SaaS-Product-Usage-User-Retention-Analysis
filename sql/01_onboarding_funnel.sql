WITH t AS (
    SELECT COUNT(*) s1, SUM(email_verified) s2, SUM(workspace_created) s3,
           SUM(project_created) s4, SUM(teammate_invited) s5
    FROM user_metrics
),
stages AS (
    SELECT 1 AS step, 'Signed up' AS stage, s1 AS users FROM t
    UNION ALL SELECT 2, 'Verified email', s2 FROM t
    UNION ALL SELECT 3, 'Created workspace', s3 FROM t
    UNION ALL SELECT 4, 'Created project', s4 FROM t
    UNION ALL SELECT 5, 'Invited teammate', s5 FROM t
)
SELECT step, stage, users,
       ROUND(100.0 - 100.0 * users / LAG(users) OVER (ORDER BY step), 1) AS drop_off_pct,
       ROUND(100.0 * users / FIRST_VALUE(users) OVER (ORDER BY step), 1) AS pct_of_signups
FROM stages ORDER BY step;
