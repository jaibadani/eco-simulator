"""Run the same world twice, with and without a rate change, and compare.

    python -m eco.experiment                      # 5.50% to 6.00%, 20 seeds
    python -m eco.experiment --to 7.5 --seeds 40
"""
import argparse, csv, os
from concurrent.futures import ProcessPoolExecutor
from .params import Params
from .world import World


def one_seed(job):
    seed, targets, citizens, months, changes = job
    base = World(Params(citizens=citizens, seed=seed, **changes)).calibrate(240)
    out = []
    for to in targets:                       # the first target is "no change"
        w = base.branch()
        for m in range(months):
            r = dict(w.step(to), seed=seed, repo_to=to)
            r["month"] = m + 1               # month 1 is the month of the change
            out.append(r)
    return out


def run(targets, citizens=100_000, seeds=20, months=36, workers=None, **changes):
    jobs = [(s, targets, citizens, months, changes) for s in range(seeds)]
    with ProcessPoolExecutor(workers or os.cpu_count()) as pool:
        return [row for rows in pool.map(one_seed, jobs) for row in rows]


def save(rows, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--start", type=float, default=5.5)
    a.add_argument("--to", type=float, nargs="+", default=[6.0])
    a.add_argument("--citizens", type=int, default=100_000)
    a.add_argument("--seeds", type=int, default=20)
    a.add_argument("--months", type=int, default=36)
    a.add_argument("--out", default="results/rate_rise.csv")
    v = a.parse_args()
    rows = run([v.start / 100] + [x / 100 for x in v.to], v.citizens, v.seeds, v.months, repo=v.start / 100)
    save(rows, v.out)
    print("saved", v.out, len(rows), "rows")
