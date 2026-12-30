"""What does each big change do to the full economy?   python -m eco.full_experiment [--seeds 24]

Every feature is on. For each seed one calm world is built and copied. One thing is changed in each
copy, and all copies then live through the same three years with the same luck. The table shows the
average difference from the calm copy in the second year, with a 95% range over seeds.
"""
import argparse, csv, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .finance import crash_homes, crash_shares, hit_bank
from .full import full_world

KEYS = ("output", "price", "unemployment", "missed_households", "household_debt", "house_price", "gov_debt", "failures")
POINTS = ("unemployment", "household_debt", "gov_debt")
PLAN = {                                       # name: levers, a repo rate, or a one-off shock
    "Repo rate 6%": 0.06, "Repo rate 7.5%": 0.075, "Repo rate 9.5%": 0.095, "Repo rate 3.5%": 0.035,
    "GST up 3 points": dict(sales_tax=+0.03), "Income tax up 3 points": dict(income_tax=+0.03),
    "Public spending up 1% of GDP": dict(extra_spending=0.01), "Public works up 1% of GDP": dict(public_works=0.01),
    "Basic income Rs 500 a month": dict(basic_income=500.0), "Pension Rs 1,000 a month": dict(pension=1000.0),
    "Minimum wage Rs 10,000 a month": dict(min_wage=10000.0),
    "Oil 50% dearer": dict(oil_price=0.5), "Monsoon rain 20% short": dict(rain_shortfall=0.2),
    "World demand down 5%": dict(world_demand=-0.05), "Tariffs on our exports up 25 points": dict(foreign_tariff=0.25),
    "Rupee pushed 10% weaker": dict(rupee_shock=0.1), "Foreign money leaves, 3% of GDP": dict(capital_outflow=0.03),
    "Pandemic, no lockdown": dict(pandemic=3.0), "Pandemic with a 3-month lockdown": dict(pandemic=3.0, lockdown=1.0),
    "Farm output down 20%": dict(supply_farming=0.8), "Energy output down 20%": dict(supply_energy=0.8),
    "Firms' markup up 5 points": dict(markup_shift=0.05), "Productivity up 5%": dict(productivity=1.05),
    "Home loans capped at 60% of the price": dict(ltv_max=0.6), "Bank capital rule up 5 points": dict(capital_min=+0.05),
    "Home prices fall 30%": crash_homes, "Share prices fall 40%": crash_shares, "One bank fails": hit_bank}
ADD = ("sales_tax", "income_tax", "capital_min")     # these start above zero, so the plan gives the change


def change(w, what):
    """Apply one entry of PLAN. Returns the repo rate to use, or None for no change."""
    if isinstance(what, float): return what
    if callable(what): what(w); return None
    for k, v in what.items(): setattr(w.p, k, getattr(w.p, k) + v if k in ADD else v)


def one(job):
    seed, citizens, names, months = job
    base = full_world(citizens=citizens, seed=seed)
    def go(what):
        w = base.branch(); repo = None if what is None else change(w, what)
        rows = [w.step(repo) for _ in range(months)]
        worst = max(r["audit_error"] for r in rows)
        return {k: np.array([r[k] for r in rows], float).reshape(-1, 12).mean(1) for k in KEYS}, worst
    calm, worst = go(None)
    out = {}
    for n in names:
        x, bad = go(PLAN[n]); worst = max(worst, bad)
        out[n] = {k: (x[k] - calm[k]) * 100 if k in POINTS else (x[k] - calm[k]) * 12 if k == "failures"
                  else (x[k] / calm[k] - 1) * 100 for k in KEYS}
    return calm, out, worst


def run(names=None, citizens=100_000, seeds=24, months=36, first_seed=200):
    names = names or list(PLAN)
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        done = list(pool.map(one, [(s, citizens, names, months) for s in range(first_seed, first_seed + seeds)]))
    rows = []
    for n in names:
        for y in range(months // 12):
            row = dict(change=n, year=y + 1)
            for k in KEYS:
                x = np.array([d[1][n][k][y] for d in done])
                row[k], row[k + "_range"] = x.mean(), 1.96 * x.std(ddof=1) / len(x) ** 0.5 if len(x) > 1 else 0.0
            rows.append(row)
    calm = {k: np.mean([d[0][k] for d in done], 0) for k in KEYS}
    return rows, calm, max(d[2] for d in done)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--seeds", type=int, default=24); a.add_argument("--citizens", type=int, default=100_000)
    a.add_argument("--out", default="results/full_levers.csv")
    v = a.parse_args()
    rows, calm, worst = run(citizens=v.citizens, seeds=v.seeds)
    with open(v.out, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    print("calm world by year:", {k: np.round(x, 4).tolist() for k, x in calm.items()}, " worst audit error", worst)
    print(f"{'second year':42}" + "".join(f"{k[:15]:>17}" for k in KEYS))
    for r in rows:
        if r["year"] == 2: print(f"{r['change']:42}" + "".join(f"{r[k]:+9.2f} ±{r[k + '_range']:<6.2f}" for k in KEYS))
