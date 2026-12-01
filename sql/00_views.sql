DROP VIEW IF EXISTS activity_days;
CREATE VIEW activity_days AS
SELECT DISTINCT e.user_id, e.event_date,
       CAST(julianday(e.event_date) - julianday(u.signup_date) AS INT) AS day_number
FROM events e JOIN users u USING (user_id)
WHERE e.event_name = 'session';

-- One row per user. Retention flags are NULL until the whole window has passed.
DROP VIEW IF EXISTS user_metrics;
CREATE VIEW user_metrics AS
WITH flags AS (
    SELECT user_id,
           MAX(event_name = 'email_verified')    AS email_verified,
           MAX(event_name = 'workspace_created') AS workspace_created,
           MAX(event_name = 'project_created')   AS project_created,
           MAX(event_name = 'teammate_invited')  AS teammate_invited
    FROM events GROUP BY user_id
),
key_use AS (
    SELECT DISTINCT e.user_id
    FROM events e JOIN users u USING (user_id)
    WHERE e.feature = '{key_feature}'
      AND julianday(e.event_date) - julianday(u.signup_date) BETWEEN 0 AND 6
),
ret AS (
    SELECT user_id,
           MAX(day_number = 1)               AS d1,
           MAX(day_number BETWEEN 7 AND 13)  AS d7,
           MAX(day_number BETWEEN 14 AND 20) AS d14,
           MAX(day_number BETWEEN 30 AND 36) AS d30
    FROM activity_days GROUP BY user_id
),
base AS (
    SELECT u.*, CAST(julianday('{end_date}') - julianday(u.signup_date) AS INT) AS age_days
    FROM users u
)
SELECT b.user_id, b.signup_date, strftime('%Y-%m', b.signup_date) AS cohort_month,
       b.plan, b.company_size, b.channel,
       f.email_verified, f.workspace_created, f.project_created, f.teammate_invited,
       CASE WHEN k.user_id IS NULL THEN 0 ELSE 1 END AS adopted_key_feature,
       CASE WHEN b.age_days >= 1  THEN r.d1  END AS retained_d1,
       CASE WHEN b.age_days >= 13 THEN r.d7  END AS retained_d7,
       CASE WHEN b.age_days >= 20 THEN r.d14 END AS retained_d14,
       CASE WHEN b.age_days >= 36 THEN r.d30 END AS retained_d30
FROM base b
JOIN flags f USING (user_id)
JOIN ret r USING (user_id)
LEFT JOIN key_use k USING (user_id);
