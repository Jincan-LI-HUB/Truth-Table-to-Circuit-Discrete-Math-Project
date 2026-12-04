"""Render B4 from signed V2 gains and the canonical research palette."""
import numpy as np

from plot_candidates import export, palette_config, plt, style, INK, LINE, GRID
from wo02_statistics import data

def main():
    colors = palette_config()
    style()
    figures, (rank, scale) = plt.subplots(1, 2, figsize=(6.9, 3.2), layout="constrained",
                                         gridspec_kw={"width_ratios": [1, 1.19]})
    records = [r for r in data("casewise_comparison") if r["repeat"] == "1" and r["method"] == "V2"]
    if len(records) != 50 or len({r["case_id"] for r in records}) != 50:
        raise ValueError("B4 needs the complete matched repeat-1 V2 bank")
    rows = [(r["case_id"], int(r["baseline_area"]) - int(r["area"]), int(r["baseline_area"])) for r in records]
    positive = sorted((a for _, a, _ in rows if a > 0), reverse=True)
    cumulative = np.r_[0, np.cumsum(positive) / sum(positive) * 100]
    rank.plot(range(len(cumulative)), cumulative, color=INK, lw=1.6, zorder=3)
    rank.scatter([3], [cumulative[3]], color=colors["ResearchRose"], edgecolor=INK, zorder=4)
    rank.plot([0, 3, 3], [cumulative[3], cumulative[3], 0], '--', color=LINE, lw=.7)
    rank.annotate(f"Top 3: {cumulative[3]:.2f}%", (3, cumulative[3]), xytext=(8, 4),
                  textcoords="offset points", color=INK, fontsize=8)
    rank.set(xlabel="Cases ranked by positive savings", ylabel="Cumulative gross savings (%)",
             ylim=(0, 105), xlim=(0, len(positive)+1))
    rank.set_title("A   Concentration of positive gains", loc="left", weight="bold")

    for bank, marker, color in (("S1", "o", "ResearchBlue"), ("S2", "^", "ResearchMint")):
        group = [(case, a, baseline) for case, a, baseline in rows if case.startswith(bank)]
        scale.scatter([100*a/b for _, a, b in group], [a for _, a, _ in group], s=27,
                      marker=marker, color=colors[color], edgecolor=INK, linewidth=.55,
                      label=f"Stage {bank[-1]}", zorder=3)
    scale.axvline(0, color=LINE, lw=.7)
    scale.axhline(0, color=LINE, lw=.7)
    scale.set_yscale("symlog", linthresh=300)
    scale.set(xlabel="Relative area saving (%)", ylabel="Signed weighted-area saving",
              ylim=(-4000, 140000))
    scale.set_yticks([-1000, 0, 1000, 10000, 100000], labels=["−1,000", "0", "1,000", "10,000", "100,000"])
    most_units = max(rows, key=lambda row: row[1])
    worst_ratio = min(rows, key=lambda row: row[1]/row[2])
    for (case, saving, baseline), offset, align in ((most_units, (-12, 10), "right"),
                                                     (worst_ratio, (12, -15), "left")):
        scale.annotate(case, (100*saving/baseline, saving), xytext=offset, textcoords="offset points",
                       ha=align, color=INK, fontsize=7,
                       arrowprops=dict(arrowstyle="-", color=LINE, lw=.65, shrinkA=2, shrinkB=3))
    scale.legend(loc="lower right")
    scale.set_title("B   Absolute and relative savings", loc="left", weight="bold")
    for axes in (rank, scale):
        axes.grid(axis="y", color=GRID, lw=.65, zorder=0)
    export(figures, "B4_savings_concentration")
    print("Exported B4 PDF, SVG and PNG from the 50 processed V2 ratios.")

if __name__ == "__main__":
    main()
