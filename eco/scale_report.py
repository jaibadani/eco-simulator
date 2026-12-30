"""Compare world sizes: table and chart.   python -m eco.scale_report   (after eco.experiment and eco.scale)"""
import csv, glob, json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, QUIET, GRID, LIGHT, DARK = "#191919", "#666666", "#e4e4e4", "#84b9f3", "#0e3d7e"


def effect(calm, shock):
    """Year-2 change caused by the rate rise, and the size of the monthly wobble in the calm twin."""
    f = lambda rows, k: np.array([float(r[k]) for r in rows])
    c, s = calm[12:24], shock[12:24]
    return dict(missed=(f(s, "missed_households").sum() / f(c, "missed_households").sum() - 1) * 100,
                unemployment=(f(s, "unemployment").mean() - f(c, "unemployment").mean()) * 100,
                investment=(f(s, "investment").sum() / f(c, "investment").sum() - 1) * 100,
                output=(f(s, "output").sum() / f(c, "output").sum() - 1) * 100)


def main():
    rows = list(csv.DictReader(open("results/rate_rise.csv")))
    pick = lambda seed, to: [r for r in rows if r["seed"] == seed and abs(float(r["repo_to"]) - to) < 1e-9]
    sizes = {100_000: [effect(pick(s, .055), pick(s, .095)) for s in sorted({r["seed"] for r in rows})]}
    paths, cost = {}, {}
    for f in sorted(glob.glob("results/scale/*.json")):
        r = json.load(open(f)); n = int(r["citizens"])
        cost.setdefault(n, []).append((r["month_seconds"], r["peak_gb"]))
        if n == 100_000: continue
        sizes.setdefault(n, []).append(effect(r["calm"], r["shock"]))
    out = []
    for n in sorted(sizes):
        row = dict(citizens=n, runs=len(sizes[n]))
        for k in sizes[n][0]:
            v = np.array([e[k] for e in sizes[n]])
            row[k] = round(v.mean(), 2); row[k + "_spread"] = round(v.std(ddof=1), 2) if len(v) > 1 else ""
        row["seconds_a_month"] = round(np.mean([c[0] for c in cost.get(n, [(np.nan, 0)])]), 2)
        row["peak_gb"] = round(max(c[1] for c in cost.get(n, [(0, np.nan)])), 1)
        out.append(row); print(row)
    with open("results/scale_summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, out[0].keys()); w.writeheader(); w.writerows(out)

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=200)
    names = {100_000: "100,000", 1_000_000: "1 million", 10_000_000: "10 million"}
    for i, n in enumerate(sorted(sizes)):
        v = [e["missed"] for e in sizes[n]]
        jitter = np.linspace(-.14, .14, len(v)) if len(v) > 1 else [0]
        ax.scatter(v, i + np.array(jitter), s=60, color=LIGHT, edgecolor="white", linewidth=1.2, zorder=3)
        if len(v) > 1: ax.plot([np.mean(v)] * 2, [i - .27, i + .27], color=DARK, lw=2.5, zorder=4)
    ax.set_yticks(range(len(sizes)), [f"{names[n]} citizens\n{len(sizes[n])} run{'s' * (len(sizes[n]) > 1)}" for n in sorted(sizes)], color=INK)
    ax.set_xlim(0); ax.set_ylim(len(sizes) - .4, -.5); ax.xaxis.set_major_formatter(lambda x, _: f"+{x:.0f}%" if x else "0")
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True); ax.tick_params(length=0, labelcolor=QUIET)
    for s in ax.spines.values(): s.set_visible(False)
    fig.subplots_adjust(left=.2, right=.96, top=.76, bottom=.17)
    fig.text(.02, .93, "A bigger world gives the same answer with less noise", fontsize=13.5, weight="bold", color=INK)
    fig.text(.02, .865, "Extra households missing an EMI in year 2, repo rate raised from 5.5% to 9.5%", color=QUIET)
    fig.text(.02, .03, "Simulated. Each dot is one pair of worlds. Dark line: average.", fontsize=9, color=QUIET)
    fig.savefig("results/scale.png")


if __name__ == "__main__": main()
