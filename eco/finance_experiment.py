"""What does each finance lever do?   python -m eco.finance_experiment

Every world is calibrated with finance and fintech lending switched on, then copied. Each copy gets one
change. Effects are averages over the second year against the untouched copy
(`_y1`: over the first year).
"""
import csv, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from . import finance
from .params import Params
from .world import World

LEVERS = {   # values to try; the default is the untouched world
    "repo": [0.035, 0.075, 0.095],
    "capital_min": [0.07, 0.11, 0.13], "ccyb": [0.01, 0.025], "rw_home": [0.20, 0.50, 0.75], "rw_personal": [1.0, 1.5, 2.0],
    "rw_firm": [0.8, 1.2, 1.5], "rw_fintech": [0.75, 1.25, 1.5],
    "interbank_freeze": [0.5, 1.0], "last_resort": [0.5, 0.0],
    "ltv_max": [0.6, 0.7, 0.9], "stamp_duty": [0.0, 0.03, 0.10], "foreclosure": [0.0, 0.6, 1.0], "emi_limit": [0.4, 0.6],
    "house_momentum": [0.8, 0.95],
    "foreign_flow": [-0.01, -0.005, 0.005, 0.01], "stock_tax": [0.0, 0.005, 0.01], "equity_premium": [0.04, 0.07],
    "trend_chasers": [0.0, 0.8],
    "upi_mdr": [0.003, 0.01, 0.02], "upi_user_fee": [0.002, 0.005, 0.01], "upi_outage": [0.05, 0.2, 0.5], "cash_cost": [0.0, 0.01],
    "fintech_rate_cap": [0.15, 0.18, 0.21], "data_sharing": [0.5, 1.0],
    "home_margin": [0.015, 0.04], "personal_margin": [0.06, 0.13],
}
SHOCKS = {   # name: (levers, what happens in the first month)
    "bank hit, state pays": ({}, lambda w: finance.hit_bank(w, 1.5)),
    "bank hit, depositors pay": (dict(bailout=0.0), lambda w: finance.hit_bank(w, 1.5)),
    "bank hit, depositors pay, insurance 1 lakh": (dict(bailout=0.0, insured_limit=100_000), lambda w: finance.hit_bank(w, 1.5)),
    "bank loses half its capital": ({}, lambda w: finance.hit_bank(w, 0.7)),
    "home prices fall 30%": ({}, finance.crash_homes),
    "share prices fall 40%": ({}, finance.crash_shares),
}
KEYS = ("missed_households", "unemployment", "output", "new_loans", "investment", "household_debt", "capital", "failures",
        "advances", "loan_supply", "house_price", "home_sales", "homes_lost", "stock_index", "interbank", "deposits_moved",
        "depositor_loss", "upi_users", "payment_fees", "fin_new", "fin_loss", "fin_approved", "fin_applied")
YEAR1 = ("missed_households", "unemployment", "output", "house_price", "stock_index")   # also kept for the first year
SUMS = ("failures", "deposits_moved", "depositor_loss", "homes_lost")    # added up over both years


def one(seed, citizens=100_000, months=24, levers=LEVERS, shocks=SHOCKS, **switches):
    base = World(Params(citizens=citizens, seed=seed, **(dict(finance=True, fintech=True) | switches))).calibrate(240)
    out = []
    def go(name, value, changes, event=None):
        w = base.branch()
        for k, v in changes.items():
            if k != "repo": setattr(w.p, k, v)             # p.repo is the normal rate; a change goes to step()
        if event: event(w)
        repo = changes.get("repo")
        rows = [w.step(repo) for _ in range(months)]
        out.append(dict(lever=name, value=value, seed=seed) |
                   {k: float(np.sum([r[k] for r in rows]) if k in SUMS else np.mean([r[k] for r in rows[-12:]])) for k in KEYS} |
                   {k + "_y1": float(np.mean([r[k] for r in rows[:12]])) for k in YEAR1})
    go("none", 0, {})
    for k, values in levers.items():
        for v in values: go(k, v, {k: v})
    for k, (changes, event) in shocks.items(): go(k, 1, changes, event)
    return out


def compare(rows):
    """Average effect and its 95% margin for every change: percent, or points for shares and rates."""
    import pandas as pd
    d = pd.DataFrame(rows)
    calm = d[d.lever == "none"].set_index("seed")
    points = {"unemployment", "unemployment_y1", "household_debt", "capital", "advances", "loan_supply", "interbank", "upi_users"}
    res = []
    for (lever, value), g in d[d.lever != "none"].groupby(["lever", "value"], sort=False):
        g = g.set_index("seed"); r = dict(lever=lever, value=value)
        for k in KEYS + tuple(k + "_y1" for k in YEAR1):
            x = (g[k] - calm[k]) * (100 if k in points or k in ("deposits_moved", "depositor_loss") else 1) if k in points or k in SUMS else (g[k] / calm[k] - 1) * 100
            r[k], r[k + "_error"] = x.mean(), 1.96 * x.std() / len(x) ** 0.5
        res.append(r)
    return pd.DataFrame(res)


if __name__ == "__main__":
    seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    with ProcessPoolExecutor(os.cpu_count()) as pool: rows = [r for x in pool.map(one, range(seeds)) for r in x]
    os.makedirs("results", exist_ok=True)
    with open("results/finance.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    c = compare(rows)
    c.round(4).to_csv("results/finance_summary.csv", index=False)
    show = ["missed_households", "unemployment", "output", "new_loans", "investment", "house_price", "stock_index", "failures", "output_y1", "stock_index_y1"]
    for _, r in c.iterrows():
        print(f"{r.lever:>42} {r.value:<6}", "  ".join(f"{k[:9]} {r[k]:+.2f}±{r[k + '_error']:.2f}" for k in show))
