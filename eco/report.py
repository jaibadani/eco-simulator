"""Turn results/rate_rise.csv into two charts and a small table.   python -m eco.report"""
import os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, QUIET, GRID, SURFACE = "#191919", "#666666", "#e4e4e4", "#ffffff"
BLUES = ["#84b9f3", "#257de0", "#0e3d7e"]


def effects(d):
    """Difference between each world and its own no-change twin, per seed and month."""
    calm = d[d.route == "calm"].repo_to.iloc[0]
    key = ["seed", "month"]
    d = d.set_index(key)
    base = d[d.route == "calm"].drop(columns=["repo_to", "route"])
    return base, {to: d[(d.repo_to == to) & (d.route == "all")].drop(columns=["repo_to", "route"]) - base
                  for to in sorted(d.repo_to.unique()) if to != calm}, calm


def mean_ci(x):
    return x.mean(), 1.96 * x.std() / len(x) ** 0.5


def style(ax):
    ax.set_facecolor(SURFACE); ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(colors=QUIET, length=0)


def table(base, diff):
    names = {"missed_households": "Households missing an EMI", "bad_loans": "Bad loans, share of household loans",
             "unemployment": "Unemployment", "new_loans": "New household loans", "investment": "Firm investment", "output": "Output",
             "capital": "Bank capital ratio", "failures": "Bank failures"}
    rows = []
    for k, label in names.items():
        relative = k in ("missed_households", "new_loans", "investment", "output")
        level = base[k].mean()
        row = {"Year 2 effect": label}
        for to, x in diff.items():
            m, c = mean_ci(x[k].unstack().loc[:, 13:24].mean(axis=1))
            if k == "failures": row[f"to {to:.2%}"] = f"{x[k].groupby('seed').sum().mean():.0f}"
            elif relative: row[f"to {to:.2%}"] = f"{m / level:+.2%} (±{c / level:.2%})"
            else: row[f"to {to:.2%}"] = f"{m * 100:+.3f} points (±{c * 100:.3f})"
        rows.append(row)
    return pd.DataFrame(rows)


def routes(src):
    """Which route carries the damage? Each bar lets the rate change act through one route only."""
    if not os.path.exists(src): return
    d = pd.read_csv(src).set_index(["seed", "month"])
    base = d[d.route == "calm"]
    to = d[d.route != "calm"].repo_to.iloc[0]
    names = {"all": "All routes together", "credit": "New loans get smaller", "firms": "Firms invest less",
             "emi": "EMIs on old loans rise", "money": "Savers and lenders earn more"}
    vals = {}
    for k in names:
        x = (d[d.route == k].missed_households - base.missed_households).unstack().loc[:, 13:24].mean(axis=1)
        m, c = mean_ci(x); vals[k] = (m / base.missed_households.mean() * 100, c / base.missed_households.mean() * 100)
    fig, ax = plt.subplots(figsize=(9, 4.4)); style(ax); ax.grid(axis="y", visible=False); ax.grid(axis="x", color=GRID, lw=0.8)
    y = range(len(names))[::-1]
    ax.barh(y, [v[0] for v in vals.values()], xerr=[v[1] for v in vals.values()], height=0.55, color=BLUES[1],
            error_kw=dict(ecolor=INK, elinewidth=1, capsize=3))
    ax.axvline(0, color=QUIET, lw=1); ax.set_yticks(y, names.values(), color=INK)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:+.0f}%" if v else "0")
    ax.set_title("Lost jobs and spending do more harm than higher EMIs", loc="left", color=INK, weight="bold", pad=30)
    ax.text(0, 1.04, f"Change in households missing an EMI, year 2, rate raised to {to * 100:g}%", transform=ax.transAxes, color=QUIET)
    fig.text(0.01, 0.01, "Simulated. Each bar lets the rate act through one route only; whiskers are 95% ranges.", color=QUIET, fontsize=9)
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("results/by_route.png", dpi=160); plt.close(fig)
    print({k: f"{m:+.1f}±{c:.1f}%" for k, (m, c) in vals.items()})


def main(src="results/rate_rise.csv"):
    d = pd.read_csv(src)
    base, diff, calm = effects(d)
    n = d.seed.nunique()
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "figure.facecolor": SURFACE})

    fig, ax = plt.subplots(figsize=(9, 5)); style(ax)
    for color, (to, x) in zip(BLUES, diff.items()):
        m = x["missed_households"].unstack() / base["borrowers"].unstack() * 1000
        mid, ci = m.mean(), 1.96 * m.std() / n ** 0.5
        ax.fill_between(mid.index, mid - ci, mid + ci, color=color, alpha=0.18, lw=0)
        ax.plot(mid.index, mid, color=color, lw=2, solid_capstyle="round")
        ax.text(mid.index[-1] + 0.6, mid.iloc[-1], f"to {to * 100:g}%", color=INK, va="center")
    ax.axhline(0, color=QUIET, lw=1)
    ax.set_xlim(1, mid.index[-1] + 4); ax.set_xticks([1, 6, 12, 18, 24, 30, 36])
    ax.set_xlabel("Months after the repo rate rises", color=QUIET)
    ax.set_title("Bigger rate rises push more borrowers into missed EMIs", loc="left", color=INK, weight="bold", pad=30)
    ax.text(0, 1.03, f"Extra borrowing households missing an EMI, per 1,000, against staying at {calm * 100:g}%",
            transform=ax.transAxes, color=QUIET)
    fig.text(0.01, 0.01, f"Simulated. {n} paired runs; shading is the 95% range of the average.", color=QUIET, fontsize=9)
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("results/missed_emis.png", dpi=160); plt.close(fig)

    to = max(diff); x = diff[to]
    fig, ax = plt.subplots(figsize=(9, 5)); style(ax)
    mids, cis = [], []
    for i in range(1, 11):
        a = x[f"missed_g{i}"].unstack().loc[:, 13:24].mean(axis=1)
        b = base[f"borrowers_g{i}"].unstack().loc[:, 13:24].mean(axis=1)
        m, c = mean_ci(a / b * 1000); mids.append(m); cis.append(c)
    ax.bar(range(1, 11), mids, width=0.62, color=BLUES[1])
    ax.errorbar(range(1, 11), mids, yerr=cis, fmt="none", ecolor=INK, elinewidth=1, capsize=3)
    ax.axhline(0, color=QUIET, lw=1); ax.set_xticks(range(1, 11))
    ax.set_xlabel("Income group, 1 = poorest tenth of households, 10 = richest", color=QUIET)
    ax.set_title("Lower-income borrowers take most of the damage", loc="left", color=INK, weight="bold", pad=30)
    ax.text(0, 1.03, f"Extra missed EMIs per 1,000 borrowers in year 2, rate raised to {to * 100:g}%",
            transform=ax.transAxes, color=QUIET)
    fig.text(0.01, 0.01, f"Simulated. {n} paired runs; bars show the average, whiskers its 95% range.", color=QUIET, fontsize=9)
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("results/by_income.png", dpi=160); plt.close(fig)

    routes("results/by_channel.csv")
    t = table(base, diff); t.to_csv("results/summary.csv", index=False)
    print(t.to_string(index=False))
    cal = base[["unemployment", "household_debt", "bad_loans", "capital"]].mean()
    print("\nNo-change world, average:", {k: round(v, 4) for k, v in cal.items()},
          "missed per 1,000 borrowers", round(1000 * base.missed.mean(), 1))


if __name__ == "__main__":
    main()
