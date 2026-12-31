"""Run every SQL file, then save the results as CSV, Excel and charts.

Usage: python src/run_analysis.py --db pulse.db
"""
import argparse
import math
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
BLUE, GREY, INK, MUTED, GRID = "#257de0", "#b5b5b5", "#191919", "#666666", "#e7e7e7"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                     "axes.edgecolor": "#c2c2c2", "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False})


def growth_split(con, start, end):
    """Split payment growth into 'more users' and 'more payments per user'.

    payments = users x payments per user, so the logs of the two growth rates
    add up exactly to the log of total growth.
    """
    rows = dict((r[0], r[1:]) for r in con.execute(
        "SELECT quarter_id, SUM(txn_count), SUM(users) FROM fact_state_quarter GROUP BY 1"))
    (p0, u0), (p1, u1) = rows[start], rows[end]
    total, users = math.log(p1 / p0), math.log(u1 / u0)
    return {"payments_growth_pct": round(100 * (p1 / p0 - 1), 1),
            "users_growth_pct": round(100 * (u1 / u0 - 1), 1),
            "payments_per_user_growth_pct": round(100 * ((p1 / u1) / (p0 / u0) - 1), 1),
            "share_from_new_users_pct": round(100 * users / total, 1),
            "share_from_higher_usage_pct": round(100 * (1 - users / total), 1)}


def title(ax, head, sub):
    ax.figure.text(0.02, 0.955, head, fontsize=14, fontweight="bold")
    ax.figure.text(0.02, 0.905, sub, fontsize=10, color=MUTED)


def footer(fig):
    fig.text(0.02, 0.015, "Source: PhonePe Pulse (CDLA-Permissive-2.0). PhonePe payments only, not all UPI.",
             fontsize=8, color=MUTED)


def chart_trend(trend, path):
    fig, ax = plt.subplots(figsize=(9, 5))
    d = trend.reset_index(drop=True)
    ax.plot(d.index, d.payments_bn, color=BLUE, lw=2)
    ax.scatter(d.index[-1], d.payments_bn.iloc[-1], color=BLUE, s=50, zorder=3)
    ax.annotate(f"{d.payments_bn.iloc[-1]:.1f} bn", (d.index[-1], d.payments_bn.iloc[-1]),
                xytext=(-8, 8), textcoords="offset points", ha="right", fontweight="bold")
    ticks = [i for i, q in enumerate(d.quarter) if q.endswith("Q1")]
    ax.set_xticks(ticks, [d.quarter[i][:4] for i in ticks])
    ax.set_ylim(0)
    ax.set_ylabel("Payments per quarter (billion)")
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    title(ax, "Payments still grow, but the pace is easing",
          f"Year-on-year growth: {d.payments_yoy_pct.iloc[-9]:.0f}% in {d.quarter.iloc[-9]}, "
          f"{d.payments_yoy_pct.iloc[-5]:.0f}% in {d.quarter.iloc[-5]}, "
          f"{d.payments_yoy_pct.iloc[-1]:.0f}% in {d.quarter.iloc[-1]}")
    footer(fig)
    fig.subplots_adjust(top=0.86, bottom=0.12, left=0.09, right=0.97)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def chart_scatter(score, path):
    d = score[score.users_mn >= 10]
    call = {"Telangana": (8, 0), "Karnataka": (8, 0), "Andhra Pradesh": (8, 0), "Tamil Nadu": (8, -3),
            "Kerala": (8, -4), "Gujarat": (8, -3), "Uttar Pradesh": (8, -3), "West Bengal": (8, 4),
            "Delhi": (8, 0), "Punjab": (-8, -4)}
    low = {"Tamil Nadu", "Gujarat", "Kerala", "Punjab", "Uttar Pradesh", "West Bengal"}
    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.scatter(d.merchants_per_1000_users, d.payments_per_user, s=70, zorder=3,
               color=[BLUE if s in low else GREY for s in d.state], edgecolor="white", lw=1.5)
    for r in d.itertuples():
        if r.state in call:
            dx, dy = call[r.state]
            ax.annotate(r.state, (r.merchants_per_1000_users, r.payments_per_user), xytext=(dx, dy),
                        textcoords="offset points", ha="left" if dx > 0 else "right", fontsize=9,
                        fontweight="bold" if r.state in low else "normal")
    ax.set_xlabel("Registered merchants per 1,000 registered users")
    ax.set_ylabel("Payments per registered user, 2026 Q3")
    ax.set_xlim(50, 95)
    ax.set_ylim(0, 120)
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    corr = d.merchants_per_1000_users.corr(d.payments_per_user)
    title(ax, "More merchants does not mean more payments per user",
          f"States with 10 million+ users. Correlation {corr:.2f}. Blue: the six largest usage gaps")
    footer(fig)
    fig.subplots_adjust(top=0.87, bottom=0.15, left=0.08, right=0.98)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def chart_gap(gap, path):
    d = gap.head(6).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.barh(d.state, d.extra_payments_mn, color=BLUE, height=0.55)
    for y, r in enumerate(d.itertuples()):
        ax.text(r.extra_payments_mn + 15, y,
                f"{r.extra_payments_mn:,.0f} mn   ({r.payments_per_user:.1f} per user now)", va="center")
    ax.set_xlim(0, gap.extra_payments_mn.max() * 1.42)
    ax.xaxis.set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", length=0, labelcolor=INK)
    title(ax, "Six states hold most of the usage gap",
          f"Extra payments per quarter if usage rose to the national average of {gap.national_avg.iloc[0]:.0f} per user")
    footer(fig)
    fig.subplots_adjust(top=0.85, bottom=0.08, left=0.15, right=0.98)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main(db):
    con = sqlite3.connect(db)
    (OUT / "charts").mkdir(parents=True, exist_ok=True)
    res = {p.stem: pd.read_sql(p.read_text(), con) for p in sorted((ROOT / "sql").glob("*.sql"))}
    last = con.execute("SELECT MAX(quarter_id) FROM dim_quarter").fetchone()[0]
    res["06_growth_split"] = pd.DataFrame(
        [{"period": "last 12 months", **growth_split(con, last - 10, last)},
         {"period": "last 3 years", **growth_split(con, last - 30, last)}])

    with pd.ExcelWriter(OUT / "analysis.xlsx", engine="openpyxl") as xl:
        for name, df in res.items():
            df.to_csv(OUT / f"{name}.csv", index=False)
            df.to_excel(xl, sheet_name=name[:31], index=False)
            ws = xl.sheets[name[:31]]
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = ws.dimensions
            for i, col in enumerate(df.columns, 1):
                ws.cell(1, i).font = Font(bold=True)
                ws.column_dimensions[get_column_letter(i)].width = max(
                    len(col), df[col].astype(str).str.len().max()) + 3

    chart_trend(res["01_growth_trend"], OUT / "charts/1_growth.png")
    chart_scatter(res["03_state_scorecard"], OUT / "charts/2_merchants_vs_usage.png")
    chart_gap(res["04_usage_gap"], OUT / "charts/3_usage_gap.png")

    model = ROOT / "dashboard/data"
    model.mkdir(parents=True, exist_ok=True)
    for t in ("dim_quarter", "dim_state", "fact_state_quarter", "fact_category"):
        pd.read_sql(f"SELECT * FROM {t}", con).to_csv(model / f"{t}.csv", index=False)
    print(res["06_growth_split"].T.to_string())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="pulse.db")
    main(ap.parse_args().db)
