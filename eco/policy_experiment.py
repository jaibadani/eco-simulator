"""What does each government or RBI lever do?   python -m eco.policy_experiment

Every lever value in docs/features/policy.levers.json runs against a twin world where nothing changed.
It also works out how much output each extra rupee of deficit buys, to compare with published estimates.
"""
import argparse, json, os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from .params import Params
from .world import World

LIST = Path(__file__).parent.parent / "docs/features/policy.levers.json"
SHOW = ("unemployment", "output", "price", "missed", "gov_deficit", "gov_debt")
NEEDS = {"rbi_target": dict(rbi_rule=True), "rbi_inflation_weight": dict(rbi_rule=True),
         "rbi_jobs_weight": dict(rbi_rule=True), "fiscal_by_tax": dict(deficit_limit=0.0), "bond_years": dict(repo_shift=0.02)}

# published first-year output change per rupee: NIPFP working paper 2013-125 (nipfp.org.in/media/documents/WP_2013_125.pdf)
PER_RUPEE = [("extra_spending", 0.01, "other day-to-day spending", 0.99), ("public_works", 0.01, "capital spending", 2.45),
             ("transfer", 2000.0, "transfers", 0.98), ("income_tax", 0.10, "income tax", -1.01),
             ("sales_tax", 0.15, "indirect tax", -1.08), ("profit_tax", 0.35, "company tax", -1.02)]


def cases():
    out = []
    for lever in json.loads(LIST.read_text())["levers"]:
        k = lever["param"]
        out += [(k, v, {**NEEDS.get(k, {}), k: v}) for v in lever["values"] if v != lever["default"]]
    return out


def play(base, months, changes):
    w = base.branch()
    for k, v in changes.items():
        assert hasattr(w.p, k), k
        setattr(w.p, k, v)
    return [w.step() for _ in range(months)]


def one_seed(job):
    seed, citizens, months, plan = job
    base = World(Params(citizens=citizens, seed=seed)).calibrate(240)
    twins, out = {}, []
    for name, value, changes in plan:
        need = NEEDS.get(name, {})                        # a lever that needs a switch is compared with the switch on
        if name not in twins: twins[name] = play(base, months, need) if need else twins.setdefault("", play(base, months, {}))
        a, b = twins[name], play(base, months, changes)
        year = lambda rows, k: np.mean([r[k] for r in rows[12:24]])
        d = []
        for k in SHOW:
            x, y = year(a, k), year(b, k)
            d.append(100 * (y / x - 1) if k in ("output", "price", "missed") else 100 * (y - x))
        first = lambda rows, k: np.mean([r[k] for r in rows[:12]])
        gain = first(b, "output") / first(a, "output") - 1
        # size of the change before anyone reacts, as a share of GDP
        tax = {"income_tax": "gov_income_tax", "sales_tax": "gov_gst", "profit_tax": "gov_profit_tax"}.get(name)
        if tax: size = first(a, tax) * (value / getattr(base.p, name) - 1)
        elif name == "transfer": size = first(b, "gov_welfare") - first(a, "gov_welfare")
        else: size = value if name in ("extra_spending", "public_works") else np.nan
        out.append(d + [gain / size if size else np.nan])
    return out


def run(plan, seeds=24, citizens=100_000, months=24):
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        return np.array(list(pool.map(one_seed, [(s, citizens, months, plan) for s in range(seeds)])))


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--seeds", type=int, default=24)
    a.add_argument("--citizens", type=int, default=100_000)
    v = a.parse_args()
    plan = cases()
    x = run(plan, v.seeds, v.citizens)
    m, ci = x.mean(0), 1.96 * x.std(0, ddof=1) / len(x) ** 0.5
    print("Average of year 2 against the twin. Points for unemployment, deficit and debt; percent for the rest.")
    print("| Lever | Set to | " + " | ".join(SHOW) + " |\n|" + " --- |" * (len(SHOW) + 2))
    for (k, val, _), row, c in zip(plan, m, ci):
        print(f"| {k} | {val} | " + " | ".join(f"{q:+.2f} (±{e:.2f})" for q, e in zip(row[:-1], c[:-1])) + " |")
    print("\nFirst-year change in output per rupee\n| Lever | Eco | Published |\n| --- | --- | --- |")
    for k, val, label, published in PER_RUPEE:
        i = next(i for i, q in enumerate(plan) if q[:2] == (k, val))
        print(f"| {k} ({label}) | {m[i, -1]:+.2f} (±{ci[i, -1]:.2f}) | {published:+.2f} |")
