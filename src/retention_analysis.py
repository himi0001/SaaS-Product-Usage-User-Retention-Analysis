"""Compare retention across segments and test the key-feature gap."""
import json
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.proportion import confint_proportions_2indep, proportions_ztest

from config import DB_PATH, OUTPUT_DIR


def compare(df):
    """Day-30 retention of key-feature adopters vs everyone else in df."""
    g = df.groupby("adopted_key_feature")["retained_d30"].agg(["sum", "count"])
    (x0, n0), (x1, n1) = g.loc[0], g.loc[1]
    _, p_value = proportions_ztest([x1, x0], [n1, n0])
    low, high = confint_proportions_2indep(x1, n1, x0, n0, method="wald")
    return {
        "adopters_n": int(n1), "others_n": int(n0),
        "adopters_d30": float(x1 / n1), "others_d30": float(x0 / n0),
        "difference": float(x1 / n1 - x0 / n0),
        "ci_low": float(low), "ci_high": float(high), "p_value": float(p_value),
    }


def adjusted_odds_ratio(df):
    """Logistic regression: adoption effect holding other known traits fixed."""
    model = smf.logit(
        "retained_d30 ~ adopted_key_feature + project_created + teammate_invited"
        " + C(plan) + C(company_size) + C(channel)", data=df).fit(disp=False)
    low, high = np.exp(model.conf_int().loc["adopted_key_feature"])
    return {"odds_ratio": float(np.exp(model.params["adopted_key_feature"])),
            "ci_low": float(low), "ci_high": float(high),
            "p_value": float(model.pvalues["adopted_key_feature"])}


def plot_curve(df):
    cols = ["retained_d1", "retained_d7", "retained_d14", "retained_d30"]
    mature = df.dropna(subset=["retained_d30"])  # same users at every point
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for flag, label, color in [(1, "Adopted key feature", "#2a6fbb"),
                               (0, "Did not adopt", "#d9772b")]:
        values = mature.loc[mature["adopted_key_feature"] == flag, cols].mean() * 100
        ax.plot(["Day 1", "Day 7-13", "Day 14-20", "Day 30-36"], values,
                marker="o", label=label, color=color)
        for i, v in enumerate(values):
            ax.annotate(f"{v:.0f}%", (i, v), xytext=(0, 7),
                        textcoords="offset points", ha="center", fontsize=9)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Users active (%)")
    ax.set_title("Retention by key-feature adoption (simulated data)")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "retention_curve.png", dpi=150)
    plt.close(fig)


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    users = pd.read_sql("SELECT * FROM user_metrics", con)
    con.close()

    mature = users.dropna(subset=["retained_d30"]).copy()
    mature["retained_d30"] = mature["retained_d30"].astype(int)

    result = {
        "all_users": compare(mature),
        # fairer comparison: only users who could have used the feature
        "activated_users_only": compare(mature[mature["project_created"] == 1]),
        "adjusted": adjusted_odds_ratio(mature),
    }
    (OUTPUT_DIR / "retention_test.json").write_text(json.dumps(result, indent=2))

    rows = []
    for dim in ["plan", "company_size", "channel"]:
        for value, group in mature.groupby(dim):
            rows.append({"dimension": dim, "segment": value, **compare(group)})
    segments = pd.DataFrame(rows)
    segments.to_csv(OUTPUT_DIR / "segment_retention.csv", index=False)
    plot_curve(users)

    print(f"\n--- Day-30 retention ({len(mature):,} users with full follow-up) ---")
    for label in ["all_users", "activated_users_only"]:
        r = result[label]
        print(f"{label}: adopters {r['adopters_d30']:.1%} vs others {r['others_d30']:.1%} | "
              f"gap {r['difference'] * 100:.1f} pts (95% CI {r['ci_low'] * 100:.1f} "
              f"to {r['ci_high'] * 100:.1f}), p={r['p_value']:.2g}")
    a = result["adjusted"]
    print(f"Adjusted odds ratio: {a['odds_ratio']:.2f} "
          f"(95% CI {a['ci_low']:.2f} to {a['ci_high']:.2f})")
    print(segments[["dimension", "segment", "adopters_d30", "others_d30"]]
          .round(3).to_string(index=False))


if __name__ == "__main__":
    main()
