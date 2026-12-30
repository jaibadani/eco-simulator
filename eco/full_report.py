"""Chart what each big change does to the full economy.   python -m eco.full_report"""
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, GRID, BAR, FAINT = "#191919", "#e4e4e4", "#257de0", "#b9c3cf"
SHOW = (("output", "Output, %"), ("cpi", "Prices, %"), ("unemployment", "Unemployment, points"), ("missed_households", "Households missing an EMI, %"))
LEFT_OUT = ("Repo rate 6%", "Repo rate 7.5%", "Public works up 1% of GDP", "Pandemic, no lockdown")


def draw(source="results/full_levers.csv", out="results/full_levers.png"):
    rows = [r for r in csv.DictReader(open(source)) if r["year"] == "2" and r["change"] not in LEFT_OUT]
    rows.sort(key=lambda r: float(r["output"]))
    fig, axes = plt.subplots(1, len(SHOW), figsize=(13, 0.33 * len(rows) + 1.6), sharey=True)
    for ax, (key, title) in zip(axes, SHOW):
        for i, r in enumerate(rows):
            v, e = float(r[key]), float(r[key + "_range"])
            sure = abs(v) > e
            ax.barh(i, v, height=0.62, color=BAR if sure else FAINT, zorder=2)
            ax.plot([v - e, v + e], [i, i], color=INK, lw=1, zorder=3)
        ax.axvline(0, color=INK, lw=0.8, zorder=4)
        ax.set_title(title, fontsize=10.5, color=INK, loc="left")
        ax.grid(axis="x", color=GRID, lw=0.7, zorder=0); ax.tick_params(length=0, labelsize=9, colors=INK)
        for s in ax.spines.values(): s.set_visible(False)
    axes[0].set_yticks(range(len(rows)), [r["change"] for r in rows]); axes[0].invert_yaxis()
    fig.text(0.01, 0.008, "Second year after the change, against an identical world without it. Thin lines: 95% range over 24 worlds of 100,000 citizens. "
             "Grey: could be chance.", fontsize=8.5, color=INK)
    fig.tight_layout(rect=(0, 0.025, 1, 1)); fig.savefig(out, dpi=170, facecolor="white"); plt.close(fig)


if __name__ == "__main__": draw()
