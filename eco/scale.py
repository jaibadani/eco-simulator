"""Does the answer change with the size of the world?   python -m eco.scale 1000000 --seeds 3

After calibration each world forks: one process runs the calm twin, another the rate rise.
"""
import argparse, json, multiprocessing as mp, os, resource, time
from .full import AGEING, MONTHS, full_params
from .params import Params
from .world import World

KEEP = ("missed_households", "unemployment", "new_loans", "investment", "output", "npa", "weakest_bank", "failures")


def _branch(world, to, months, q):
    t = time.time(); rows = [world.step(to) for _ in range(months)]
    q.put((to, rows, time.time() - t, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6))


def one(citizens, seed, to=0.095, months=36, calm=240, full=False):
    ctx = mp.get_context("fork"); t = time.time()
    w = World((full_params if full else Params)(citizens=citizens, seed=seed)); built = time.time() - t
    if full: calm = MONTHS
    t = time.time()
    w.calibrate(calm, AGEING if full else 0); calm_s = time.time() - t
    q = ctx.Queue(); ps = [ctx.Process(target=_branch, args=(w, r, months, q)) for r in (w.p.repo, to)]
    for p in ps: p.start()
    got = [q.get() for _ in ps]
    for p in ps: p.join()
    return dict(citizens=citizens, seed=seed, to=to, build_seconds=built, month_seconds=calm_s / calm,
                peak_gb=max(g[3] for g in got),
                calm=next(g[1] for g in got if g[0] == w.p.repo), shock=next(g[1] for g in got if g[0] == to))


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("citizens", type=int); a.add_argument("--seeds", type=int, default=1)
    a.add_argument("--first-seed", type=int, default=0)
    a.add_argument("--full", action="store_true", help="every feature on"); v = a.parse_args()
    for s in range(v.first_seed, v.first_seed + v.seeds):
        r = one(v.citizens, s, full=v.full); folder = "results/scale_full" if v.full else "results/scale"
        os.makedirs(folder, exist_ok=True)
        json.dump(r, open(f"{folder}/{v.citizens}_{s}.json", "w"), default=float)
        print(v.citizens, s, f"{r['month_seconds']:.2f} s a month, {r['peak_gb']:.1f} GB", flush=True)
