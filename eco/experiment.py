"""Run the same world many times: once with no change, then once per scenario, and compare.

    python -m eco.experiment                            # 5.50% to 6.00%, 7.50% and 9.50%, 24 seeds
    python -m eco.experiment --to 7.5 --by-channel      # which route does the damage?
"""
import argparse, csv, os
from concurrent.futures import ProcessPoolExecutor
from .params import Params
from .world import World, ALL


def one_seed(job):
    seed, scenarios, citizens, months, calm_months, changes = job
    base = World(Params(citizens=citizens, seed=seed, **changes)).calibrate(calm_months)
    out = []
    for name, to, channels in scenarios:     # the first scenario is "no change"
        w = base.branch()
        for m in range(months):
            r = dict(w.step(to, channels), seed=seed, repo_to=to, route=name)
            r["month"] = m + 1               # month 1 is the month of the change
            out.append(r)
    return out


def run(scenarios, citizens=100_000, seeds=24, months=36, workers=None, calm_months=240, **changes):
    jobs = [(s, scenarios, citizens, months, calm_months, changes) for s in range(seeds)]
    with ProcessPoolExecutor(workers or os.cpu_count()) as pool:
        return [row for rows in pool.map(one_seed, jobs) for row in rows]


def save(rows, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--start", type=float, default=5.5)
    a.add_argument("--to", type=float, nargs="+", default=[6.0, 7.5, 9.5])
    a.add_argument("--by-channel", action="store_true")
    a.add_argument("--citizens", type=int, default=100_000)
    a.add_argument("--seeds", type=int, default=24)
    a.add_argument("--months", type=int, default=36)
    a.add_argument("--out", default="results/rate_rise.csv")
    v = a.parse_args()
    plan = [("calm", v.start / 100, ALL)] + [("all", x / 100, ALL) for x in v.to]
    if v.by_channel:
        plan += [(c, v.to[-1] / 100, (c,)) for c in ALL]
        if v.out == "results/rate_rise.csv": v.out = "results/by_channel.csv"
    rows = run(plan, v.citizens, v.seeds, v.months, repo=v.start / 100)
    save(rows, v.out)
    print("saved", v.out, len(rows), "rows")
