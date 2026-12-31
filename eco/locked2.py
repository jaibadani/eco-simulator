"""A second set of published figures, set aside before round two of step 16.

The first set (eco/locked.py) was scored once, 1 of 11 in range, and then guided the changes of round two,
so it is no longer fresh. These four were chosen and committed before those changes. No setting may be changed
because of a result here.

    python -m eco.locked2 --check
    python -m eco.locked2 --seeds 48 --first-seed 4000 --out results/locked2.csv
"""
import argparse, csv, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .full import full_world
from .validation import Target, near, summarise, show

FOOD = "https://rbi.org.in/Scripts/BS_ViewBulletin.aspx?Id=22525"
GST = "https://livemint.com/economy/gst-reforms-impact-cpi-inflation-retail-inflation-could-fall-35-bps-fy26-sbi-research-report-rupee-depreciation-economy-11765600062126.html"
TARIFF = "https://economictimes.indiatimes.com/news/economy/indicators/us-tariffs-may-shave-30-80-bps-off-indias-gdp-growth-this-fiscal/printarticle/123532338.cms"
SLIP = "https://fortuneindia.com/personal-finance/banking/banks-net-profit-falls-78-in-fy26-as-margins-come-under-pressure-report/178586"

LOCKED = [
    Target("food_spill", "Food 1% dearer: rise of other prices within a year", "%", 0.14, 0.30, "TEST", FOOD,
           "0.14 to 0.21 in RBI estimates since 2015; 0.3 in IMF Working Paper 14/178"),
    Target("gst_prices", "GST cut worth 0.4% of GDP: consumer prices in the first year", "%", -1.2, -0.35, "TEST", GST,
           "SBI Research 0.35 (after the event) to HSBC and others 1.0 to 1.2 (before it, all of the cut passed on)"),
    Target("tariff", "US tariff of 50%: output in the first year", "%", -0.8, -0.3, "TEST", TARIFF,
           "economists' range; effective rate up 33 points on exports worth 2% of GDP, spread over all exports, 21% of GDP"),
    Target("slippage", "Loans that turned bad in a year, share of good loans", "%", *near(1.2), "TEST", SLIP, "2025-26, all bank lending; household loans here"),
]


def facts(base):
    mean = lambda rows, k: np.mean([r[k] for r in rows])
    def world(**levers):
        w = base.branch()
        for k, v in levers.items(): setattr(w.p, k, v)
        return [w.step() for _ in range(12)]
    twin = world()
    out = {}
    food = world(food_shock=0.10)
    out["food_spill"] = 100 * max(np.mean([food[i + j]["price"] / twin[i + j]["price"] - 1 for j in range(3)]) for i in (0, 3, 6, 9)) / 10
    size = 0.004 / mean(twin, "gov_gst")                      # the cut costs 0.4% of GDP
    cut = world(sales_tax=base.p.sales_tax * (1 - size * mean(twin, "gov_gst") / gst_part(base, twin)))
    out["gst_prices"] = 100 * np.mean([c["cpi"] / t["cpi"] - 1 for c, t in zip(cut, twin)])
    out["tariff"] = 100 * (mean(world(foreign_tariff=0.33 * 2 / 21), "output") / mean(twin, "output") - 1)
    w = base.branch(); fresh = good = 0.0
    for _ in range(12):
        before = {k: getattr(w, k + "_miss").copy() for k in ("home", "pers")}
        w.step()
        for k in before:
            now, bal = getattr(w, k + "_miss"), getattr(w, k)
            fresh += bal[(before[k] < w.p.miss_npa) & (now >= w.p.miss_npa)].sum(); good += bal[now < w.p.miss_npa].sum() / 12
    out["slippage"] = 100 * fresh / good
    return out


def gst_part(base, twin):
    """GST on shopping, share of GDP: all taxes on goods, less the part that `product_tax` brings in."""
    a = base.branch(); a.p.sales_tax = base.p.sales_tax + 0.001
    b = base.branch()
    x, y = a.step(), b.step()
    return base.p.sales_tax * (x["gov_gst"] - y["gov_gst"]) / 0.001


def one(job):
    seed, citizens = job
    try: return facts(full_world(citizens=citizens, seed=seed)), None, []
    except Exception as e: return {}, None, [f"seed {seed}: {type(e).__name__}: {e}"]


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--citizens", type=int, default=100_000)
    a.add_argument("--seeds", type=int, default=48)
    a.add_argument("--first-seed", type=int, default=4000)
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
