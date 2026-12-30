"""Charts for the credit model.   python -m eco.credit_report"""
import json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, QUIET, GRID, LIGHT, DARK = "#191919", "#666666", "#e4e4e4", "#84b9f3", "#0e3d7e"


def main():
    c = json.load(open("results/credit_model.json"))["curve"]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
    fig, ax = plt.subplots(figsize=(8, 4.6), dpi=200)
    x = [r["approved"] * 100 for r in c]
    for k, col in (("score", LIGHT), ("model", DARK)):
        ax.plot(x, [r[k] * 100 for r in c], color=col, lw=2, marker="o", ms=6, mec="white", mew=1.2)
    ax.text(48, 3.35, "Credit score only", color=INK, ha="right"); ax.text(62, .55, "Trained model", color=INK)
    ax.set_ylim(0, 10); ax.set_xlim(8, 102)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%"); ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.set_xlabel("Applicants approved, safest first", color=QUIET)
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True); ax.tick_params(length=0, labelcolor=QUIET)
    for s in ax.spines.values(): s.set_visible(False)
    fig.subplots_adjust(left=.08, right=.96, top=.78, bottom=.2)
    fig.text(.02, .93, "The model finds safer borrowers than the score alone", fontsize=13.5, weight="bold", color=INK)
    fig.text(.02, .87, "Loans that later miss three EMIs in a row, in four worlds the model never saw", color=QUIET)
    fig.text(.02, .025, "Simulated borrowers. The two lines meet at 100% because everyone is approved.", fontsize=9, color=QUIET)
    fig.savefig("results/credit_model.png")


if __name__ == "__main__": main()
