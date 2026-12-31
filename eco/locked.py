"""Published figures set aside before the model was changed, to score Eco once at the end.

Chosen and committed before the work of step 16 began, and scored once (results/locked.csv, 1 of 11 in range).
They then guided round two, so they are ordinary checks now: three were tuned to and are marked TUNED, and none is
fresh any more. The fresh ones are in eco/locked2.py.

    python -m eco.locked --check                          # does every figure get measured? prints no values
    python -m eco.locked --seeds 48 --first-seed 3000 --out results/locked.csv
"""
import argparse, csv, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .full import full_world
from .validation import Target, near, third, loan_rate, summarise, show
from . import finance

RBI = "https://rbidocs.rbi.org.in/rdocs/Bulletin/PDFs/48T_25112026C94861490F9041B3A6051C43F18D0A1E.PDF"
PROFIT = "https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=64263"
MARGIN = "https://bharatsamachar.com/explainers/rbi-trend-progress-banking-2025-26-explained/"
WEALTH = "https://www.mospi.gov.in/sites/default/files/press_release/press_note-AIDIS-240821.pdf"
PLFS = "https://pib.gov.in/PressReleasePage.aspx?PRID=2246009"
NIPFP = "https://nipfp.org.in/media/documents/WP_2013_125.pdf"
DROUGHT = "https://epw.in/author/siddhartha-gadgil"

LOCKED = [
    Target("taxes", "Tax receipts, share of GDP", "%", *near(19.4), "TEST", RBI, "centre and states; 19.1 in 2024-25, 19.7 budgeted for 2025-26"),
    Target("interest", "Government interest payments, share of GDP", "%", *near(5.35), "TEST", RBI, "5.3 in 2024-25, 5.4 budgeted for 2025-26"),
    Target("deficit", "Government deficit, share of GDP", "%", 7.4, 8.1, "TUNED", RBI, "2025-26 budget and 2024-25"),
    Target("bank_roa", "Bank profit, share of assets", "%", *near(1.4), "TEST", PROFIT, "2025-26"),
    Target("bank_roe", "Bank profit, share of capital", "%", *near(13.2), "TEST", PROFIT, "2025-26"),
    Target("bank_margin", "Bank interest margin, share of assets", "%", 2.9, 3.1, "TEST", MARGIN, "2025-26 and the year before"),
    Target("wealth_top", "Assets held by the richest tenth of households", "%", 50.8, 55.7, "TEST", WEALTH, "rural and urban, 2019 survey, so old"),
    Target("jobless_youth", "Unemployment, ages 15 to 29", "%", 9.9, 15.0, "TUNED", PLFS, "2025, yearly and weekly measure"),
    Target("jobless_graduate", "Unemployment, graduates", "%", *near(11.2), "TUNED", PLFS, "2025, yearly measure"),
    Target("multiplier_tax", "Output per rupee of extra income tax, first year", "rupees", *third(-1.0), "TEST", NIPFP),
    Target("drought", "Severe drought (rain 20% short): output in the first year", "%", -5.0, -2.0, "TEST", DROUGHT, "range over 1951 to 2003; farming was a larger share then"),
]


def bank_facts(base, months=24):
    """Profit before dividends, and the interest margin."""
    w = base.branch()
    pay = finance.bank_payout
    profit = []

    def watch(w):
        profit.append((w.equity - w.bank_worth).sum())
        return pay(w)
    finance.bank_payout = watch
    try:
        assets, equity, net = [], [], []
        for _ in range(months):
            r = w.step()
            assets.append((w.deposits() + w.equity + w.advance).sum()); equity.append(w.equity.sum())
            net.append(loan_rate(w) * w.loans().sum() + r["bond_rate"] * w.bond.sum() - (w.p.deposit_share * r["repo"] + getattr(w.p, "deposit_extra", 0)) * w.dep.sum())
    finally: finance.bank_payout = pay
    year = 12 / months * np.sum(profit)
    return dict(bank_roa=100 * year / np.mean(assets), bank_roe=100 * year / np.mean(equity), bank_margin=100 * np.mean(net) / np.mean(assets))


def facts(base):
    a, twin = base.branch(), []
    for _ in range(12): twin.append(a.step())
    mean = lambda rows, k: np.mean([r[k] for r in rows])
    out = {k: 100 * mean(twin, n) for k, n in dict(taxes="gov_taxes", interest="gov_interest", deficit="gov_deficit",
           jobless_youth="jobless_youth", jobless_graduate="jobless_graduate").items()}
    assets = np.sort(a.dep + a.pol.outside + a.house * a.house_price + a.owner * a.stock_cap)[::-1]
    out["wealth_top"] = 100 * assets[: len(assets) // 10].sum() / assets.sum()
    def world(**levers):
        w = base.branch()
        for k, v in levers.items(): setattr(w.p, k, v)
        return [w.step() for _ in range(12)]
    size = 0.02
    pay = mean(twin, "gov_income_tax") / base.p.income_tax if base.p.income_tax else np.nan     # taxed pay, share of GDP
    b = world(income_tax=base.p.income_tax + size / pay)
    paid = mean(b, "gov_income_tax") - mean(twin, "gov_income_tax")
    out["multiplier_tax"] = (mean(b, "output") / mean(twin, "output") - 1) / paid
    out["drought"] = 100 * (mean(world(rain_shortfall=0.20), "output") / mean(twin, "output") - 1)
    out.update(bank_facts(base))
    return out


def one(job):
    seed, citizens = job
    try: return facts(full_world(citizens=citizens, seed=seed)), None, []
    except Exception as e: return {}, None, [f"seed {seed}: {type(e).__name__}: {e}"]


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--citizens", type=int, default=100_000)
    a.add_argument("--seeds", type=int, default=48)
    a.add_argument("--first-seed", type=int, default=3000)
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
