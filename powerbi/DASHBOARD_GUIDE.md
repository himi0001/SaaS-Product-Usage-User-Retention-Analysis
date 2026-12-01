# Building the Power BI dashboard (Power BI Desktop)

1. Run `python run_all.py`, then load the five CSVs in `outputs/powerbi/`.
2. Relationships (one-to-many, single direction):
   - dim_users[user_id] to fact_activity[user_id]
   - dim_users[user_id] to fact_feature_usage[user_id]
   - dim_date[date] to fact_activity[event_date]
   - dim_date[date] to fact_feature_usage[event_date]

   Leave dim_funnel_stage unrelated. Do not relate dim_date to signup_date.
3. Mark dim_date as a date table. Sort `month` by `month_sort` and `stage` by `step`.
4. Add the measures in `measures.dax`.

## Pages
- **Onboarding**: funnel chart (stage, Funnel Users); matrix of channel and plan
  against Funnel Users by stage.
- **Adoption**: bar chart of Feature Users by feature; card for Key Feature Adoption %.
- **Retention**: clustered columns of D1, D7, D30 Retention % by adopted_key_feature;
  matrix with cohort_month (rows), dim_date[month] (columns), Cohort Retention %.
- **Churn & Engagement**: line charts of Active Users, Churn % and
  Active Days per User by month.

Slicers: plan, company_size, channel.
