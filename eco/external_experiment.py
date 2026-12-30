"""What does each outside shock do?   python -m eco.external_experiment [--closed]

Every shock runs against a twin world without it, 12 seeds, 24 months. About 40 seconds on 4 cores.
"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .params import Params
from .world import World

CASES = {
    "oil 10% dearer": dict(oil_price=0.10), "oil 50% dearer": dict(oil_price=0.5), "oil 30% cheaper": dict(oil_price=-0.3),
    "rupee pushed 5% weaker": dict(rupee_shock=0.05), "world income 1% lower": dict(world_demand=-0.01),
    "world income 5% lower": dict(world_demand=-0.05), "25% tariff on our exports": dict(foreign_tariff=0.25),
    "10-point higher import tariff": dict(import_tariff=0.10),
    "investors pull out 3% of GDP": dict(capital_outflow=0.03), "rates abroad +2 points": dict(foreign_rate=0.02),
    "remittances down 30%": dict(remittances=-0.3), "rain 10% short": dict(rain_shortfall=0.10),
    "rain 20% short": dict(rain_shortfall=0.20), "rain 10% above normal": dict(rain_shortfall=-0.10),
    "food 20% dearer": dict(food_shock=0.2),
    "lockdown, 3 months": dict(lockdown=1.0), "pandemic, no lockdown": dict(pandemic=3.0),
    "pandemic and lockdown": dict(pandemic=3.0, lockdown=1.0),
}


def one(job):
    seed, citizens, months, cases, changes = job
    base = World(Params(citizens=citizens, seed=seed, **changes)).calibrate(240)
    def go(levers):
        w = base.branch()
        for k, v in levers.items(): setattr(w.p, k, v)
        return [w.step(base.p.repo) for _ in range(months)]
    keys = ("output", "cpi", "unemployment", "missed_households", "current_account", "rupee", "fx_reserves", "failures", "infected")
    take = lambda rows: np.array([[r[k] for k in keys] for r in rows], float)
    return take(go({})), {name: take(go(c)) for name, c in cases.items()}


def run(cases=None, citizens=100_000, seeds=12, months=24, **changes):
    jobs = [(s, citizens, months, cases or CASES, changes) for s in range(seeds)]
    with ProcessPoolExecutor(os.cpu_count()) as pool: return list(pool.map(one, jobs))


def table(got):
    """Per case: effects against the twin world, average and 95% range over seeds."""
    out = {}
    for name in got[0][1]:
        d = []
        for calm, shocks in got:
            a, b = calm, shocks[name]; y1, y2 = slice(0, 12), slice(12, 24)
            pct = lambda j, s: 100 * (b[s, j].mean() / a[s, j].mean() - 1)
            d.append([pct(0, y1), pct(0, y2), pct(1, y1), pct(1, y2), 100 * (b[y1, 2] - a[y1, 2]).mean(), 100 * (b[y2, 2] - a[y2, 2]).mean(),
                      pct(3, y1), pct(3, y2), 100 * (b[y1, 4] - a[y1, 4]).mean(), 100 * (b[y1, 5].mean() - 1),
                      100 * (b[-1, 6] - a[-1, 6]), b[:, 7].sum(), 100 * (b[:, 0].reshape(-1, 3).mean(1) / a[:, 0].reshape(-1, 3).mean(1) - 1).min(),
                      100 * (b[:, 2] - a[:, 2]).max(), 100 * b[:, 8].max()])
        d = np.array(d); out[name] = d.mean(0), 1.96 * d.std(0, ddof=1) / len(d) ** 0.5
    return out


HEAD = ("output y1 %", "output y2 %", "prices y1 %", "prices y2 %", "jobless y1 pts", "jobless y2 pts", "missed EMI y1 %", "missed EMI y2 %",
        "current acc y1 pts", "rupee y1 %", "reserves end pts", "bank failures", "worst quarter output %", "worst month jobless pts", "peak infected %")

if __name__ == "__main__":
    closed = "--closed" in sys.argv
    print("open_economy =", not closed, "\n", " | ".join(HEAD))
    for name, (m, c) in table(run(open_economy=not closed)).items():
        print(f"{name:32s}", " ".join(f"{a:+.2f}±{b:.2f}" for a, b in zip(m, c)))
