"""Chart and table from results/sensitivity.csv.   python -m eco.sensitivity_report"""
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .report import INK, QUIET, GRID, SURFACE, BLUES, style

NAMES = {
    "invest_reaction": "How strongly firms react to loan cost", "stabiliser": "How hard government leans against slumps",
    "invest_months": "How slowly firms change investment", "borrower_buffer": "Savings borrowers keep",
    "capital_months": "Machines firms need per rupee of sales", "skill_spread": "Pay inequality",
    "profit_tax": "Profit tax", "basic_needs": "Cost of basic needs", "emi_limit": "Largest EMI banks allow",
    "sales_tax": "Sales tax", "hardship_cost": "Cost of a hard spell", "firm_margin": "Firm loan margin",
    "caution": "Extra saving when worried", "personal_holders": "Share of homes with a personal loan",
    "wage_slope": "How fast wages react to the job market", "floating_share": "Share of floating-rate home loans",
    "price_reaction": "How fast shops cut prices", "markup": "Price markup", "personal_margin": "Personal loan margin",
    "stock_months": "Stock firms hold",
}


def load(path="results/sensitivity.csv"):
    d = pd.read_csv(path); d["parameter"] = d.parameter.fillna("")
    cols = ["missed_pct", "unemployment_pts", "price_pct", "capital_pts", "failures"]
    mid = d[d.parameter == ""][cols].mean()
    m = d[d.parameter != ""].groupby(["parameter", "value"])[cols].mean().reset_index()
    low, high = m.groupby("parameter").first(), m.groupby("parameter").last()
    out = pd.DataFrame({"low value": low.value, "high value": high.value, "missed at low": low.missed_pct,
                        "missed at high": high.missed_pct, "unemployment at low": low.unemployment_pts,
                        "unemployment at high": high.unemployment_pts})
    out["swing"] = (out["missed at high"] - out["missed at low"]).abs()
    return d, mid, out.sort_values("swing", ascending=False)


def main():
    d, mid, t = load()
    t.round(2).to_csv("results/sensitivity_summary.csv")
    top = t.head(12)[::-1]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "figure.facecolor": SURFACE})
    fig, ax = plt.subplots(figsize=(10, 6)); style(ax); ax.grid(axis="y", visible=False); ax.grid(axis="x", color=GRID, lw=0.8)
    for y, (k, r) in enumerate(top.iterrows()):
        a, b = r["missed at low"], r["missed at high"]
        ax.plot([a, b], [y, y], color=GRID, lw=5, solid_capstyle="round", zorder=1)
        ax.scatter(a, y, s=70, color=BLUES[0], edgecolor=SURFACE, lw=1.5, zorder=3, label="Guess set low" if y == 0 else None)
        ax.scatter(b, y, s=70, color=BLUES[2], edgecolor=SURFACE, lw=1.5, zorder=3, label="Guess set high" if y == 0 else None)
    ax.axvline(mid.missed_pct, color=QUIET, lw=1)
    ax.set_yticks(range(len(top)), [NAMES.get(k, k) for k in top.index], color=INK)
    ax.set_xlim(0, None); ax.xaxis.set_major_formatter(lambda v, _: f"+{v:.0f}%" if v else "0")
    ax.legend(loc="lower left", frameon=False, bbox_to_anchor=(0, -0.2), ncol=2, labelcolor=INK)
    fig.suptitle("No single guess reverses the result, but a few change its size", x=0.02, ha="left", color=INK, weight="bold", fontsize=13)
    fig.text(0.02, 0.92, "Extra households missing an EMI in year 2, repo rate raised from 5.5% to 9.5%. Vertical line: current settings.", color=QUIET)
    fig.text(0.02, 0.01, "Simulated. 40,000 citizens, 10 paired runs per dot. The 12 guesses that matter most.", color=QUIET, fontsize=9)
    fig.tight_layout(rect=(0, 0.03, 1, 0.91)); fig.savefig("results/sensitivity.png", dpi=160)
    v = d[d.parameter != ""].groupby(["parameter", "value"]).missed_pct.mean()
    print(t.head(8).round(1).to_string()); print("middle", mid.round(2).to_dict())
    print("range", v.min().round(1), v.max().round(1), "| runs where the rise did not raise missed EMIs:",
          int((d.missed_pct <= 0).sum()), "of", len(d), "| bank failures", d.failures.sum())


if __name__ == "__main__":
    main()
