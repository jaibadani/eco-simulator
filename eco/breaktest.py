"""How much does it take to break a bank?   python -m eco.breaktest

Two harsh cases on top of ordinary rate rises: an extreme rate, and one bank suddenly losing assets.
"""
import csv, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .params import Params
from .world import World


def one(seed, citizens=100_000):
    base = World(Params(citizens=citizens, seed=seed)).calibrate(240)
    out = []
    for to in (0.055, 0.095, 0.15, 0.20, 0.25):
        w = base.branch(); rows = [w.step(to) for _ in range(36)]
        out.append(("rate", to, seed, sum(r["failures"] for r in rows), min(r["weakest_bank"] for r in rows),
                    max(r["unemployment"] for r in rows)))
    for share in (0.2, 1.0, 3.0, 6.0, 10.0):       # interbank lending as a share of bank capital
        w = base.branch()
        size = w.interbank.sum(1); size[size == 0] = 1
        grow = w.interbank * (share * w.equity / size)[:, None] - w.interbank
        w.interbank += grow; gap = grow.sum(0) - grow.sum(1)        # settle the new loans in reserves
        w.reserve += gap; w.advance += np.maximum(-w.reserve, 0); w.reserve = np.maximum(w.reserve, 0)
        w.rb_bond = w.reserve.sum() + w.gov_cash - w.advance.sum(); w.audit()
        b = int(np.argmax(w.interbank.sum(0)))                      # the bank that owes the others most
        worst = np.max(0.6 * w.interbank[:, b] / w.equity)          # largest first-round loss, share of the lender's capital
        hit = 1.5 * w.equity[b]                                     # lose bonds first, then borrow from the reserve bank
        cut = min(hit, w.bond[b]); w.bond[b] -= cut; w.advance[b] += hit - cut; w.rb_bond -= hit - cut
        w.equity[b] -= hit; w.audit()
        failed = w._bank_failures(); w.audit()
        out.append(("bank", share, seed, failed, worst, float("nan")))
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(os.cpu_count()) as pool: rows = [r for x in pool.map(one, range(12)) for r in x]
    with open("results/breaktest.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["case", "level", "seed", "banks_failed", "weakest_capital_or_largest_lender_loss", "peak_unemployment"]); w.writerows(rows)
    for case in ("rate", "bank"):
        for lv in sorted({r[1] for r in rows if r[0] == case}):
            x = np.array([r[3:] for r in rows if r[0] == case and r[1] == lv], float)
            print(case, lv, "banks failed, average %.1f, most %d" % (x[:, 0].mean(), x[:, 0].max()),
                  "largest loss to a lender %.0f%% of its capital" % (x[:, 1].mean() * 100) if case == "bank" else "weakest capital %.1f%%, peak unemployment %.1f%%" % (x[:, 1].mean() * 100, x[:, 2].mean() * 100))
