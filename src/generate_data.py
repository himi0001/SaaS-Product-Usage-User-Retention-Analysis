"""SIMULATE users and product events for a SaaS app, and load them into SQLite.

Onboarding rates and the retention gap are assumptions set here. The analysis
recovers them; they are not findings about real users.
"""
import sqlite3

import numpy as np
import pandas as pd

from config import (DATA_DIR, DB_PATH, END_DATE, KEY_FEATURE, LAST_SIGNUP,
                    N_USERS, SEED, START_DATE)

# onboarding step -> probability of completing it, given the previous step
ONBOARDING = [("email_verified", 0.88), ("workspace_created", 0.82),
              ("project_created", 0.74), ("teammate_invited", 0.52)]
OTHER_FEATURES = {"reports": 0.55, "integrations": 0.30, "export": 0.25}
WEIBULL_SHAPE = 0.6  # below 1: churn risk is highest early on

# probability of still being a user at day 30, by early behaviour
SURVIVAL_D30 = {"adopter": 0.481, "activated": 0.388, "not_activated": 0.253}


def draw_lifetime(rng, survival_d30):
    scale = 30 / (-np.log(survival_d30)) ** (1 / WEIBULL_SHAPE)
    return int(scale * rng.weibull(WEIBULL_SHAPE))


def simulate(rng):
    start, end = pd.Timestamp(START_DATE), pd.Timestamp(END_DATE)
    signup_days = (pd.Timestamp(LAST_SIGNUP) - start).days + 1

    users = pd.DataFrame({
        "user_id": np.arange(1, N_USERS + 1),
        "signup_date": start + pd.to_timedelta(
            np.sort(rng.integers(0, signup_days, N_USERS)), unit="D"),
        "plan": rng.choice(["Free", "Pro", "Business"], N_USERS, p=[.65, .25, .10]),
        "company_size": rng.choice(["1-10", "11-50", "51+"], N_USERS, p=[.55, .30, .15]),
        "channel": rng.choice(["Organic", "Paid", "Referral"], N_USERS, p=[.48, .34, .18]),
    })

    events = []  # (user_id, date, event_name, feature)
    for u in users.itertuples():
        add = lambda day, name, feature=None: events.append(
            (u.user_id, u.signup_date + pd.Timedelta(days=int(day)), name, feature))
        add(0, "signup")

        done = []
        boost = {"Free": -0.03, "Pro": 0.04, "Business": 0.07}[u.plan]
        for step, p in ONBOARDING:
            if rng.random() >= p + boost - (0.04 if u.channel == "Paid" else 0):
                break
            done.append(step)
        activated = "project_created" in done

        p_key = {"Free": 0.34, "Pro": 0.52, "Business": 0.62}[u.plan]
        adopter = activated and rng.random() < p_key
        group = "adopter" if adopter else "activated" if activated else "not_activated"
        survival = SURVIVAL_D30[group] + {"Free": -0.015, "Pro": 0.02, "Business": 0.04}[u.plan]
        lifetime = draw_lifetime(rng, survival)

        # onboarding happens on day 0 (a simplification)
        for step in done:
            add(0, step)

        horizon = min(lifetime, (end - u.signup_date).days)
        active = {0} | {d for d in range(1, horizon + 1) if rng.random() < 0.38}

        features = [f for f, p in OTHER_FEATURES.items() if activated and rng.random() < p]
        first_use = {f: rng.integers(0, 15) for f in features}
        if adopter:  # first use of the key feature falls inside days 0-6
            first_use[KEY_FEATURE] = rng.integers(0, min(6, horizon) + 1)
        elif activated and rng.random() < 0.08:  # some discover it late
            first_use[KEY_FEATURE] = rng.integers(7, 40)
        first_use = {f: d for f, d in first_use.items() if d <= horizon}
        active |= set(first_use.values())

        for day in sorted(active):
            add(day, "session")
            add(day, "feature_used", "dashboard")
            for feature, first in first_use.items():
                if day == first or (day > first and rng.random() < 0.3):
                    add(day, "feature_used", feature)

    events = pd.DataFrame(events, columns=["user_id", "event_date", "event_name", "feature"])
    return users, events


def main():
    DATA_DIR.mkdir(exist_ok=True)
    users, events = simulate(np.random.default_rng(SEED))
    users["signup_date"] = users["signup_date"].dt.strftime("%Y-%m-%d")
    events["event_date"] = events["event_date"].dt.strftime("%Y-%m-%d")

    DB_PATH.unlink(missing_ok=True)
    con = sqlite3.connect(DB_PATH)
    for name, df in {"users": users, "events": events}.items():
        df.to_sql(name, con, index=False)
        df.to_csv(DATA_DIR / f"{name}.csv", index=False)
        print(f"{name:<7} {len(df):>9,} rows")
    con.execute("CREATE INDEX ix_events ON events(user_id, event_name, event_date)")
    con.commit()
    con.close()


if __name__ == "__main__":
    main()
