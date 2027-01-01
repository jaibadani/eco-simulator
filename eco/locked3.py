"""A third set of published figures, set aside before the work of step 17.

Chosen and committed before any change to the model in that step, to be scored once at its end.
No setting may be changed because of a result here. Four of them replay the pandemic year: the lockdown is made
just strong enough to shrink output by the published 4.1%, and the other figures are then read off.

    python -m eco.locked3 --check
    python -m eco.locked3 --seeds 48 --first-seed 5000 --out results/locked3.csv
"""
import argparse, csv, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .full import full_world
from .validation import Target, near, third, summarise, show

BACK = "https://newsbytesapp.com/news/business/indias-2020-21-gdp-contraction-revised-to-41-in-new-data/tldr"
FRE = "https://pib.gov.in/Pressreleaseshare.aspx?PRID=1793861&lang=2&reg=48"
GROWTH = "https://ndtv.com/india-news/indias-post-covid-gdp-growth-averaged-11-2-in-fy22-and-fy23-up-from-earlier-estimate-of-8-6-12534792"
OIL = "http://rbidocs.rbi.org.in/rdocs/MintStreetMemos/MSM23_04012019.pdf"
HOMES = "https://thehindubusinessline.com/money-and-banking/household-debt-rises-to-455-of-gdp-borrower-profiles-improve-rbi-fsr/article71167095.ece"
OWNERS = "https://rbi.org.in/scripts/BS_ViewBulletin.aspx?Id=24429"
WEALTH = "https://www.mospi.gov.in/sites/default/files/press_release/press_note-AIDIS-240821.pdf"
FALL = -4.1                                                  # real GDP in 2020-21, new national accounts

LOCKED = [
    Target("pandemic_spending", "Pandemic year: household spending", "%", -7.5, -3.7, "TEST", BACK,
           "7.5 in the new accounts; the old ones (6.0 with GDP down 6.6, " + FRE + ") give 3.7 for the same fall in GDP"),
    Target("pandemic_investment", "Pandemic year: investment", "%", -11.2, -9.2, "TEST", BACK, "10.2 in the new accounts"),
    Target("pandemic_rebound", "Growth in the year after the pandemic year", "%", 8.6, 11.9, "TEST", GROWTH, "old and new accounts"),
    Target("oil_account", "Oil 10% dearer: current account in the first year, share of GDP", "%", *third(-0.28), "TEST", OIL,
           "0.43 for 10 dollars on a price of 65"),
    Target("home_loans", "Home loans, share of household debt", "%", *near(26.3), "TEST", HOMES, "RBI, June 2026; the rest here covers every other loan"),
    Target("bank_bonds", "Government debt held by banks", "%", *near(38), "TEST", OWNERS, "commercial and co-operative banks, centre and states, 2025-26"),
    Target("poorer_half", "Assets held by the poorer half of households", "%", 6.2, 10.2, "TEST", WEALTH, "urban and rural, 2019 survey, so old"),
]


def facts(base):
    mean = lambda rows, k: np.mean([r[k] for r in rows])
    def world(months=12, **levers):
        w = base.branch()
        for k, v in levers.items(): setattr(w.p, k, v)
        return w, [w.step() for _ in range(months)]
    change = lambda rows, before, k: 100 * (mean(rows, k) / mean(before, k) - 1)
    before, out = base.history[-12:], {}
    a, twin = world()
    # the lockdown that gives the published fall in output, by the secant rule
    x0, y0, x1 = 0.0, change(twin, before, "output"), 0.3
    for _ in range(5):
        w, year = world(lockdown=x1, lockdown_months=12)
        y1 = change(year, before, "output")
        if abs(y1 - FALL) < 0.1: break
        x0, y0, x1 = x1, y1, float(np.clip(x1 + (FALL - y1) * (x1 - x0) / (y1 - y0), 0.01, 1))
    out["pandemic_spending"] = change(year, before, "spending")
    total = lambda rows: np.mean([r["share_investment"] * r["gdp"] / r["price"] for r in rows])
    out["pandemic_investment"] = 100 * (total(year) / total(before) - 1)
    w.p.lockdown = 0.0
    out["pandemic_rebound"] = change([w.step() for _ in range(12)], year, "output")
    _, oil = world(oil_price=0.3, oil_pass=1.0, fuel_reprice=1.0)
    out["oil_account"] = 100 * (mean(oil, "current_account") - mean(twin, "current_account")) / 3
    out["home_loans"] = 100 * a.home.sum() / (a.home + a.pers).sum()
    bonds = a.bond.sum()
    out["bank_bonds"] = 100 * bonds / (bonds + a.rb_bond + a.pol.outside.sum())
    assets = np.sort(a.dep + a.pol.outside + a.house * a.house_price + a.owner * a.stock_cap)
    out["poorer_half"] = 100 * assets[: len(assets) // 2].sum() / assets.sum()
    return out


def one(job):
    seed, citizens = job
    try: return facts(full_world(citizens=citizens, seed=seed)), None, []
    except Exception as e: return {}, None, [f"seed {seed}: {type(e).__name__}: {e}"]


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--citizens", type=int, default=100_000)
    a.add_argument("--seeds", type=int, default=48)
    a.add_argument("--first-seed", type=int, default=5000)
    a.add_argument("--check", action="store_true", help="two small worlds; says only whether each figure was measured")
    a.add_argument("--out")
    v = a.parse_args()
    seeds, citizens = (2, 20_000) if v.check else (v.seeds, v.citizens)
    with ProcessPoolExecutor(os.cpu_count()) as pool: done = list(pool.map(one, [(s, citizens) for s in range(v.first_seed, v.first_seed + seeds)]))
    rows, curves, errors = summarise(done, LOCKED)
    if v.check:
        for r in rows: print(f"{r['key']:18}", "measured" if np.isfinite(r["eco"]) else "NOT MEASURED")
        print(*errors, sep="\n")
    else:
        show(rows, curves, errors)
        if v.out:
            with open(v.out, "w", newline="") as f:
                w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
