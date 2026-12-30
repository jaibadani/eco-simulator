"""What do lending rules do to borrowers and lenders?   python -m eco.fintech_experiment

Every world is calibrated with a score cut-off of 700, then copied. Each copy gets one lending rule,
at a 5.5% repo rate and again at 9.5%.
"""
import json, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .credit import load
from .experiment import save
from .params import Params
from .world import World


def one(seed, citizens=100_000, months=36):
    model = load(); same = json.load(open("results/credit_model.json"))["risk_cutoff_same_approval"]
    rules = {"score 700": {}, "score 620": dict(score_cutoff=620), "everyone": dict(score_cutoff=0),
             "model": dict(credit_model=model, risk_cutoff=same)}
    base = World(Params(citizens=citizens, seed=seed, fintech=True)).calibrate(240)
    out = []
    for rule, change in rules.items():
        for repo in (0.055, 0.095):
            w = base.branch()
            for k, v in change.items(): setattr(w.p, k, v)
            for m in range(months):
                r = w.step(repo); r = {k: v for k, v in r.items() if "_g" not in k}
                out.append(dict(r, seed=seed, rule=rule, repo_to=repo, month=m + 1))
    return out


if __name__ == "__main__":
    import pandas as pd
    with ProcessPoolExecutor(os.cpu_count()) as pool: rows = [r for x in pool.map(one, range(24)) for r in x]
    save(rows, "results/fintech.csv")
    d = pd.DataFrame(rows); d = d[d.month > 12]
    d["missed_1000"] = d.missed_households / d.borrowers * 1000
    d["approval"] = d.fin_approved / d.fin_applied
    d["loss_rate"] = d.fin_loss / d.fin_new
    cols = ["approval", "fin_loans", "loss_rate", "fin_bad", "fin_failures", "missed_households", "missed_1000", "unemployment", "output", "fin_equity"]
    m = d.groupby(["rule", "repo_to", "seed"])[cols].mean()
    print(m.groupby(level=[0, 1]).mean().round(4).to_string())
    a = m.xs("score 700", level="rule")
    for rule in ("score 620", "everyone", "model"):
        x = (m.xs(rule, level="rule") / a - 1) * 100
        for repo in (0.055, 0.095):
            z = x.xs(repo, level="repo_to")
            print(rule, repo, "  ".join(f"{c} {z[c].mean():+.2f}%±{1.96 * z[c].std() / len(z) ** .5:.2f}" for c in ("fin_loans", "loss_rate", "missed_households", "output", "fin_equity")))
