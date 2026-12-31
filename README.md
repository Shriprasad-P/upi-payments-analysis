# Where should a payments app grow next?

An analysis of PhonePe's public data: **40.4 billion payments** in July to September 2026, across 36 states and 789 districts.

**Tools:** SQL (SQLite), Python, pandas, Excel, pytest

**[Open the interactive Tableau dashboard](https://public.tableau.com/app/profile/shriprasad.patil/viz/UPIusagegapbystatePhonePePulse/SixstatesholdmostofUPIsusagegaponPhonePe)**

## The answer

**Get existing users in six states to pay more often. Signing up more merchants is not enough on its own.**

![Payments per user against merchant cover, by state](outputs/charts/2_merchants_vs_usage.png)

| Finding | Evidence |
|---|---|
| Growth is slowing | Payments grew 52% in the year to 2024 Q3, 28% to 2025 Q3 and 22% to 2026 Q3 |
| Half of the growth comes from existing users | In the last year, users grew 10.9% and payments per user grew 10.3% |
| Merchant cover does not explain usage | Uttar Pradesh has 86 merchants per 1,000 users and 40 payments per user. Telangana has 68 merchants and 109 payments |
| The gap sits in six states | Uttar Pradesh, Tamil Nadu, Gujarat, West Bengal, Kerala and Punjab are about 5 billion payments a quarter below the national average rate |
| Payments are concentrated | 84 of 789 districts make half of all payments. Bengaluru Urban alone makes 5.7% |

![Extra payments if usage rose to the national average](outputs/charts/3_usage_gap.png)

## What I would do with this

1. **Test before spending.** Run a small campaign for inactive users in Tamil Nadu and Kerala, with a control group. Both have low usage and ordinary merchant cover.
2. **Treat Uttar Pradesh as an activation problem.** It has the second-best merchant cover in the country, so more merchant sign-ups are unlikely to be the fix.
3. **Ask for active users.** This data counts everyone who ever registered. The next step needs monthly active users.

## Limits

- **PhonePe only, not all UPI.** A low number can mean people use another app, not that they pay in cash. This matters most in Tamil Nadu, Kerala and Punjab.
- **Registered is not active.** Payments per user is lower than it would be for active users.
- **The 5 billion is a size, not a forecast.** It shows where the gap is largest. It does not say the gap can be closed.
- **19 states is a small sample.** The correlation of -0.06 covers states with 10 million or more users. It shows no clear link. It does not prove merchants have no effect.

## Data checks

Every category and district total adds up to its state total in all 35 quarters. The checks also found problems in the source:

- Ladakh's registered users **fall** by about 13,000 in 2026 Q3, although the count should only rise.
- Registered merchants fall in 11 states in 2023 Q1. That looks like a clean-up at the source.
- Six districts appear for the first time in 2026 Q3, and Shahdara in Delhi disappears. District trends across that quarter are not reliable, so this analysis does not use them.

## Run it

```bash
git clone --depth 1 https://github.com/PhonePe/pulse.git
pip install -r requirements.txt
python src/build_db.py        # JSON files to a SQLite star schema
python src/run_analysis.py    # tables, Excel workbook and charts
pytest                        # data checks
```

| Path | What it holds |
|---|---|
| `sql/` | Five queries, one per question, with CTEs and window functions |
| `src/build_db.py` | Loads about 5,100 JSON files into six tables |
| `outputs/analysis.xlsx` | Every result, one sheet per question |
| `dashboard/` | Star-schema tables, Tableau steps and Power BI measures |

## Source

[PhonePe Pulse](https://github.com/PhonePe/pulse), under the [CDLA-Permissive-2.0 licence](https://github.com/PhonePe/pulse/blob/main/LICENSE). The files in `outputs/` and `dashboard/data/` are derived from it.
