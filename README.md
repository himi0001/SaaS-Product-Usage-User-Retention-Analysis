# SaaS Product Usage & User Retention Analysis
SQL (SQLite) · Python · Pandas · Statistics · Power BI

> **Simulated data.** `src/generate_data.py` sets the onboarding rates and the
> retention gap (tuned to about 46% vs 28%). Results demonstrate the method;
> they are not findings about real users.

## Run
```bash
pip install -r requirements.txt
python run_all.py
python -m unittest discover -s tests -v
```
Python 3.10+, SQLite 3.28+.

## Definitions
| Term | Meaning |
|---|---|
| Key-feature adopter | Used `automation` on days 0-6 after signup |
| Day-30 retention | At least one session on days 30-36 |
| Eligible for Day-30 | Signed up at least 36 days before the data ends |
| Monthly churn | Active last calendar month, no activity this month |

Adoption is measured before the retention window, so long-lived users do not get
extra time to count as adopters.

## Results (seed 42)
- Onboarding: 13,000 signups, 86.3% verify, 69.6% create a workspace, 50.4%
  create a project, 26.2% invite a teammate.
- Largest onboarding losses: teammate invite (48.0%) and project creation (27.6%).
- Day-30 retention (11,533 eligible): adopters 45.9% vs others 28.5%.
- Among users who created a project: 45.9% vs 37.3% (gap 8.5 points).
- Adjusted odds ratio for adoption: 1.34 (95% CI 1.21-1.50).

![Retention curve](outputs/retention_curve.png)

## Interpretation
Adoption is **associated** with higher retention; this does not show it causes it.
About half the raw gap disappears when comparing only activated users, and
unmeasured motivation may explain more. Next step: A/B test an onboarding nudge
toward automation and compare Day-30 retention by assigned group.

## Recommendations
1. Simplify project creation (templates, sample project).
2. Prompt teammate invites at a moment where collaboration is useful.
3. Test surfacing automation during the first week.

## Structure
```
sql/      views, onboarding funnel, feature adoption, cohorts, churn
src/      simulator, SQL runner, retention statistics, Power BI export
powerbi/  DAX measures and dashboard build guide
outputs/  results (created by run_all.py)
tests/    unit and data checks
```
