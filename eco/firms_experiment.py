"""What does each firm and sector lever do?   python -m eco.firms_experiment [--seeds 8] [--out file.csv]

Each world is copied, one lever is changed in the copy, and both run for two years with the same luck.
Prints the average difference in year 1 and year 2 with a 95% range over seeds.
"""
import argparse, csv, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .firms import fail
from .params import Params
from .world import World

KEYS = ("price", "poor_prices", "output", "unemployment", "missed_households", "bankruptcies", "shortage", "investment")
POINTS = ("unemployment", "shortage")
PLAN = {                                  # name: parameters to change
    "markup +5 points": dict(markup_shift=0.05), "markup -5 points": dict(markup_shift=-0.05),
    "productivity +5%": dict(productivity=1.05), "productivity -5%": dict(productivity=0.95),
    "energy price +50%": dict(pricing_energy=1.5), "energy price -30%": dict(pricing_energy=0.7),
    "farm price +20%": dict(pricing_farming=1.2), "materials price +20%": dict(pricing_materials=1.2),
    "farm output -10%": dict(supply_farming=0.9), "farm output -20%": dict(supply_farming=0.8),
    "energy output -10%": dict(supply_energy=0.9), "energy output -20%": dict(supply_energy=0.8),
    "materials output -20%": dict(supply_materials=0.8), "transport output -20%": dict(supply_trade=0.8),
    "construction output -20%": dict(supply_construction=0.8), "business services output -20%": dict(supply_business=0.8),
    "demand for hotels and trade -30%": dict(demand_trade=0.7),
    "invoices paid after 1 month": dict(invoice_months=1.0), "invoices paid after 3 months": dict(invoice_months=3.0),
    "input stores 0.5 month": dict(input_months=0.5), "input stores 2 months": dict(input_months=2.0),
    "bank credit to firms 6 months": dict(credit_months=6.0), "bank credit to firms 15 months": dict(credit_months=15.0),
    "no new firms": dict(entry_rate=0.0), "easy entry": dict(entry_rate=0.3),
    "no rivalry on price": dict(competition=0.0),
    "10 largest firms fail": "fail", "repo rate 7.5%": "repo"}


def one(job):
    seed, citizens, names, months = job
    base = World(Params(citizens=citizens, seed=seed, sectors=True)).calibrate(240)
    def go(change):
        w = base.branch(); repo = None
        if change == "fail": fail(w, np.argsort(-w.sales * w.price)[:10])
        elif change == "repo": repo = 0.075
        else:
            for k, v in change.items(): setattr(w.p, k, v)
        rows = [w.step(repo) for _ in range(months)]
        return {k: np.array([r[k] for r in rows], float).reshape(-1, 12).mean(1) for k in KEYS}
    calm = go({})
    out = {}
    for n in names:
        x = go(PLAN[n])
        out[n] = {k: (x[k] - calm[k]) * 100 if k in POINTS else (x[k] - calm[k]) * 12 if k == "bankruptcies"
                  else (x[k] / calm[k] - 1) * 100 for k in KEYS}
    return out


def run(names=None, citizens=100_000, seeds=8, months=24):
    names = names or list(PLAN)
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        parts = list(pool.map(one, [(s, citizens, names, months) for s in range(seeds)]))
    rows = []
    for n in names:
        for y in range(months // 12):
            row = dict(lever=n, year=y + 1)
            for k in KEYS:
                v = np.array([p[n][k][y] for p in parts])
                row[k], row[k + "_ci"] = v.mean(), 1.96 * v.std(ddof=1) / len(v) ** 0.5
            rows.append(row)
    return rows


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--seeds", type=int, default=8); a.add_argument("--citizens", type=int, default=100_000)
    a.add_argument("--only", nargs="+"); a.add_argument("--out")
    v = a.parse_args()
    rows = run(v.only, v.citizens, v.seeds)
    print("percent change, except unemployment and shortage (points) and bankruptcies (firms a year)")
    print(f"{'':34}yr" + "".join(f"{k[:12]:>15}" for k in KEYS))
    for r in rows: print(f"{r['lever']:34}{r['year']:2}" + "".join(f"{r[k]:+9.2f}±{r[k + '_ci']:<5.2f}" for k in KEYS))
    if v.out:
        with open(v.out, "w", newline="") as f:
            w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
