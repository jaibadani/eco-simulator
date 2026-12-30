"""Train and test a credit model on simulated borrowers.   python -m eco.credit

1. Lend to every applicant in some worlds, record who later misses three EMIs in a row.
2. Train a logistic regression on worlds 0-7. Test it on worlds 8-11, which it never saw.
3. Compare it with the plain credit-score cut-off at the same approval rate.
"""
import json, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .params import Params
from .world import World

PATH = os.path.join(os.path.dirname(__file__), "credit_model.json")


def collect(seed, citizens=100_000):
    w = World(Params(citizens=citizens, seed=seed, fintech=True, score_cutoff=0, log_applications=True)).calibrate(180)
    w.applications.clear()
    for _ in range(48): w.step()
    done = [(ids, x) for t, ids, x in w.applications if t < w.t - w.p.fintech_term]  # loans that ran their full term
    ids, x = np.concatenate([d[0] for d in done]), np.concatenate([d[1] for d in done])
    return x, np.isin(ids, w.bad_records).astype(int), np.full(len(ids), seed)


def load():
    with open(PATH) as f: m = json.load(f)
    return {k: np.array(v) if isinstance(v, list) and k not in ("features",) else v for k, v in m.items()}


def main():
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    with ProcessPoolExecutor(os.cpu_count()) as pool: parts = list(pool.map(collect, range(12)))
    x, y, s = (np.concatenate([p[i] for p in parts]) for i in range(3))
    train = s < 8
    mean, scale = x[train].mean(0), x[train].std(0)
    fit = LogisticRegression(max_iter=1000).fit((x[train] - mean) / scale, y[train])
    risk = fit.predict_proba((x[~train] - mean) / scale)[:, 1]
    def auc_with(cols):                     # how much does each kind of information add?
        z = (x[:, cols] - mean[cols]) / scale[cols]
        m = LogisticRegression(max_iter=1000).fit(z[train], y[train])
        return float(roc_auc_score(y[~train], m.predict_proba(z[~train])[:, 1]))
    yt, score = y[~train], x[~train][:, 0]
    curve = []
    for keep in np.arange(0.1, 1.01, 0.1):
        n = int(len(yt) * keep)
        curve.append(dict(approved=round(float(keep), 1), model=float(yt[np.argsort(risk)[:n]].mean()),
                          score=float(yt[np.argsort(-score, kind="stable")[:n]].mean())))
    bins = np.array_split(np.argsort(risk), 10)
    out = dict(features=list(World.FEATURES), weights=fit.coef_[0].tolist(), bias=float(fit.intercept_[0]),
               mean=mean.tolist(), scale=scale.tolist())
    with open(PATH, "w") as f: json.dump(out, f, indent=1)
    same = float((score >= 700).mean())
    report = dict(loans_train=int(train.sum()), loans_test=int((~train).sum()), default_rate_test=float(yt.mean()),
                  auc_model=float(roc_auc_score(yt, risk)), auc_score=float(roc_auc_score(yt, -score)),
                  auc_train=float(roc_auc_score(y[train], fit.predict_proba((x[train] - mean) / scale)[:, 1])),
                  auc_payment_history_only=auc_with([0, 1]), auc_without_savings=auc_with([0, 1, 2, 4, 5, 6, 7]),
                  auc_savings_only=auc_with([3]),
                  approval_at_700=same, risk_cutoff_same_approval=float(np.quantile(risk, same)),
                  curve=curve, calibration=[[float(risk[b].mean()), float(yt[b].mean())] for b in bins],
                  weights=dict(zip(World.FEATURES, np.round(fit.coef_[0], 3).tolist())))
    os.makedirs("results", exist_ok=True)
    with open("results/credit_model.json", "w") as f: json.dump(report, f, indent=1)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
