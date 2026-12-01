"""Create the views, run each SQL file and save the results."""
import sqlite3

import pandas as pd

from config import DB_PATH, END_DATE, KEY_FEATURE, OUTPUT_DIR, SQL_DIR

QUERIES = ["01_onboarding_funnel", "02_feature_adoption",
           "03_cohort_retention", "04_churn_engagement"]


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    views = (SQL_DIR / "00_views.sql").read_text()
    con.executescript(views.replace("{key_feature}", KEY_FEATURE).replace("{end_date}", END_DATE))
    for name in QUERIES:
        df = pd.read_sql((SQL_DIR / f"{name}.sql").read_text(), con)
        df.to_csv(OUTPUT_DIR / f"{name}.csv", index=False)
        if name != "03_cohort_retention":
            print(f"\n--- {name} ---\n{df.to_string(index=False)}")
    con.close()


if __name__ == "__main__":
    main()
