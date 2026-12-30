"""Which guesses matter? Move each guessed parameter down and up, recalibrate, repeat the rate rise.

    python -m eco.sensitivity          # about 5 minutes on 4 cores
"""
import csv, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .params import Params
from .world import World

RANGES = {
    "income_tax": (0.03, 0.08), "sales_tax": (0.06, 0.14), "profit_tax": (0.15, 0.35), "transfer": (500, 2000),
    "stabiliser": (2, 8), "home_margin": (0.015, 0.04), "personal_margin": (0.06, 0.14), "firm_margin": (0.02, 0.05),
    "deposit_share": (0.3, 0.8), "floating_share": (0.3, 0.9), "rate_lag": (1, 6), "lgd_personal": (0.55, 0.9),
    "skill_spread": (0.6, 0.9), "basic_needs": (1000, 2000), "mpc_poor": (0.85, 0.99), "mpc_rich": (0.3, 0.7),
    "emi_limit": (0.35, 0.65), "home_holders": (0.08, 0.18), "personal_holders": (0.25, 0.45),
    "self_risk": (0.2, 0.5), "hardship_cost": (0.4, 0.8), "borrower_buffer": (0.25, 0.7),
    "markup": (0.2, 0.32), "reprice": (0.1, 0.4), "separation": (0.01, 0.04), "stock_months": (0.5, 1.5),
    "wage_slope": (0.75, 3.0), "price_reaction": (0.0, 0.15), "capital_months": (8, 18), "invest_reaction": (0.25, 1.0), "invest_months": (24, 72),
    "social_weight": (0.0, 0.5), "caution": (0.0, 1.0),
}


def one(job):
    seed, name, value, citizens, to = job
    try:
        base = World(Params(citizens=citizens, seed=seed, **({name: value} if name else {}))).calibrate(240)
        a, b = base.branch(), base.branch()
        A = [a.step(base.p.repo) for _ in range(24)][12:]; B = [b.step(to) for _ in range(24)][12:]
    except AssertionError as e:
        return name, value, seed, *([np.nan] * 5)
    m = lambda R, k: np.mean([r[k] for r in R])
    return (name, value, seed, 100 * (m(B, "missed_households") / m(A, "missed_households") - 1),
            100 * (m(B, "unemployment") - m(A, "unemployment")), 100 * (B[-1]["price"] / A[-1]["price"] - 1),
            100 * (m(B, "capital") - m(A, "capital")), sum(r["failures"] for r in B) - sum(r["failures"] for r in A))


HEAD = ["parameter", "value", "seed", "missed_pct", "unemployment_pts", "price_pct", "capital_pts", "failures"]


def run(citizens=40_000, seeds=10, to=0.095, ranges=RANGES):
    jobs = [(s, "", 0, citizens, to) for s in range(seeds)]
    jobs += [(s, k, v, citizens, to) for k, pair in ranges.items() for v in pair for s in range(seeds)]
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        return list(pool.map(one, jobs, chunksize=2))


if __name__ == "__main__":
    rows = run()
    with open("results/sensitivity.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(HEAD); w.writerows(rows)
    print("saved results/sensitivity.csv", len(rows))
