"""Does Eco react like published estimates for India?   python -m eco.benchmark

Repeats a test from RBI-linked research: raise the rate by 1 point for one quarter only, then put it back.
Published peak effects: non-farm growth 0.40 points lower after 2 quarters, manufactured-goods
inflation 0.25 points lower after 5 quarters (econpapers.repec.org/paper/pramprapa/70631.htm).
"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .params import Params
from .world import World


def one(job):
    seed, citizens, changes = job
    base = World(Params(citizens=citizens, seed=seed, **changes)).calibrate(240)
    a, b = base.branch(), base.branch()
    before = [r["price"] for r in base.history[-12:]]
    path = [base.p.repo + 0.01] * 3 + [base.p.repo] * 24
    A = [a.step(base.p.repo) for _ in path]; B = [b.step(x) for x in path]
    q = lambda rows, k: np.array([r[k] for r in rows]).reshape(9, 3).mean(1)
    growth = (q(B, "output") / q(A, "output") - 1)[:4]             # first four quarters: same base year
    pa, pb = np.r_[before, [r["price"] for r in A]], np.r_[before, [r["price"] for r in B]]
    infl = (pb[12:] / pb[:-12] - pa[12:] / pa[:-12]).reshape(9, 3).mean(1)
    return growth * 100, infl * 100


def run(citizens=100_000, seeds=24, **changes):
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        out = list(pool.map(one, [(s, citizens, changes) for s in range(seeds)]))
    return np.array([o[0] for o in out]), np.array([o[1] for o in out])


if __name__ == "__main__":
    g, i = run()
    ci = lambda x: 1.96 * x.std(0, ddof=1) / len(x) ** 0.5
    for name, x, target in (("Yearly output growth", g, "-0.40 at quarter 2"), ("Yearly inflation", i, "-0.25 at quarter 5")):
        print(f"{name}, points, by quarter after the change (published peak {target})")
        print("  ", "  ".join(f"Q{k + 1} {m:+.2f}±{c:.2f}" for k, (m, c) in enumerate(zip(x.mean(0), ci(x)))))
