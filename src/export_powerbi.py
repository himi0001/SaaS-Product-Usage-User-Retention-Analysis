"""Export a small star schema (CSV) for Power BI."""
import sqlite3

import pandas as pd

from config import DB_PATH, END_DATE, OUTPUT_DIR, PBI_DIR, START_DATE


def main():
    PBI_DIR.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    tables = {
        "dim_users": pd.read_sql("SELECT * FROM user_metrics", con),
        "fact_activity": pd.read_sql("SELECT * FROM activity_days", con),
        "fact_feature_usage": pd.read_sql(
            "SELECT user_id, event_date, feature FROM events "
            "WHERE event_name = 'feature_used'", con),
    }
    con.close()

    days = pd.date_range(START_DATE, END_DATE)
    tables["dim_date"] = pd.DataFrame({
        "date": days.strftime("%Y-%m-%d"),
        "month": days.strftime("%b %Y"),
        "month_sort": days.year * 100 + days.month,
    })
    tables["dim_funnel_stage"] = pd.read_csv(
        OUTPUT_DIR / "01_onboarding_funnel.csv")[["step", "stage"]]

    for name, df in tables.items():
        # nullable integers so flags stay 0/1 (blank = not yet measurable)
        for col in [c for c in df.columns if c.startswith("retained_")]:
            df[col] = df[col].astype("Int64")
        df.to_csv(PBI_DIR / f"{name}.csv", index=False)
    print(f"\nPower BI files written to {PBI_DIR}")


if __name__ == "__main__":
    main()
