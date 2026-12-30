"""Everything the website shows, computed by the model.   python -m eco.web_data

Averages come from 24 paired worlds of 100,000 citizens. The households on the map are a random
sample from one more world, followed month by month under every rate.
"""
import base64, csv, json, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .params import Params
from .world import World

RATES = [0.045, 0.05, 0.055, 0.06, 0.065, 0.07, 0.075, 0.08, 0.085, 0.09, 0.095]
MONTHS, SEEDS, SAMPLE = 36, 24, 900
METRICS = ("missed_households", "unemployment", "new_loans", "investment", "price", "capital")


def averages(seed):
    base = World(Params(seed=seed)).calibrate(240)
    out = np.zeros((len(RATES), MONTHS, len(METRICS))); groups = np.zeros((len(RATES), 10)); fails = 0
    for i, r in enumerate(RATES):
        w = base.branch()
        for m in range(MONTHS):
            row = w.step(r); out[i, m] = [row[k] for k in METRICS]; fails += row["failures"]
            if m >= 12 and m < 24: groups[i] += [row[f"missed_g{g}"] / row[f"borrowers_g{g}"] * 1000 / 12 for g in range(1, 11)]
    calm = RATES.index(0.055)
    rel = out.copy()
    for j, k in enumerate(METRICS):
        rel[..., j] = (out[..., j] - out[calm, :, j]) * 100 if k in ("unemployment", "capital") else (out[..., j] / out[calm, :, j] - 1) * 100
    return out, rel, groups, fails


def households(seed=100):
    base = World(Params(seed=seed)).calibrate(240)
    g = np.random.default_rng(1)
    who = np.sort(g.choice(np.flatnonzero(base.home + base.pers > 0), SAMPLE, replace=False))
    state, burden, savings = [], [], []
    for r in RATES:
        w = base.branch()
        for _ in range(MONTHS):
            w.step(r)
            jobless = np.bincount(w.w_house, w.job == -1, w.H)[who] > 0
            state.append(w.last_missed[who] * 1 + jobless * 2)
            burden.append(np.clip(w.last_due[who] / w.income[who] * 100, 0, 250))
            savings.append(np.clip(w.dep[who] / w.income[who] * 10, 0, 250))
    pack = lambda x: base64.b64encode(np.array(x).round().astype(np.uint8).tobytes()).decode()
    info = [dict(people=int(base.size[h]), group=int(base.group[h]) + 1, income=int(base.income[h] / base.wage_index),
                 home=int(base.home[h] / base.wage_index), personal=int(base.pers[h] / base.wage_index),
                 bank=int(base.h_bank[h])) for h in who]
    return dict(info=info, state=pack(state), burden=pack(burden), savings=pack(savings))


def main():
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        house = pool.submit(households); got = list(pool.map(averages, range(SEEDS)))
    level = np.mean([x[0] for x in got], 0); rel = np.array([x[1] for x in got])
    groups = np.array([x[2] for x in got]); calm = RATES.index(0.055)
    gain = groups - groups[:, calm:calm + 1]      # extra households behind, per 1,000 borrowers
    y2 = rel[:, :, 12:24].mean(2)
    out = dict(rates=[round(r * 100, 2) for r in RATES], months=MONTHS, seeds=SEEDS, metrics=METRICS,
               effect=rel.mean(0).round(3).tolist(), error=(1.96 * rel.std(0, ddof=1) / SEEDS ** .5).round(3).tolist(),
               year2=y2.mean(0).round(3).tolist(), year2_error=(1.96 * y2.std(0, ddof=1) / SEEDS ** .5).round(3).tolist(),
               calm_level=level[calm].mean(0).round(4).tolist(), groups=gain.mean(0).round(2).tolist(), groups_calm=groups[:, calm].mean(0).round(1).tolist(),
               groups_error=(1.96 * gain.std(0, ddof=1) / SEEDS ** .5).round(2).tolist(),
               failures=int(sum(x[3] for x in got)), households=house.result(),
               credit=json.load(open("results/credit_model.json")),
               guesses=list(csv.DictReader(open("results/sensitivity_summary.csv"))),
               sizes=list(csv.DictReader(open("results/scale_summary.csv"))))
    os.makedirs("web", exist_ok=True)
    with open("web/data.js", "w") as f: f.write("window.ECO=" + json.dumps(out, separators=(",", ":"), allow_nan=False) + ";\n")
    print("web/data.js", round(os.path.getsize("web/data.js") / 1e6, 2), "MB", y2.mean(0)[:, :2].round(2).tolist(), "failures", out["failures"])


if __name__ == "__main__": main()
