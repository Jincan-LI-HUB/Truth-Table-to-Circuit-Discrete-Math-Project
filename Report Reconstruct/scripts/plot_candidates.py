"""Render WO-01 candidate figures from matched repeat 1 and the canonical TeX palette."""
import json
import os
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "audit/matplotlib_cache"
CACHE.mkdir(exist_ok=True)
os.environ["MPLCONFIGDIR"] = str(CACHE)

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator
import numpy as np

from reconstruct import METRICS, OUT, read_csv

FIGURES = ROOT / "figures/baseline_comparison"
DISPLAY = ("Area", "Delay", "Runtime", "ADP")
INK, LINE, GRID = "#253746", "#637481", "#E4EAEB"

def palette_config():
    text = (ROOT / "reference/palette/palette.tex").read_text(encoding="utf-8-sig")
    colors = {}
    for line in text.splitlines():
        definition = line.split("%", maxsplit=1)[0].strip()
        if definition:
            match = re.fullmatch(r"\\definecolor\{(\w+)\}\{HTML\}\{([0-9A-Fa-f]{6})\}", definition)
            if not match or match[1] in colors:
                raise ValueError(f"Unsupported or duplicate palette definition: {line}")
            colors[match[1]] = f"#{match[2]}"
    if not colors:
        raise ValueError("The canonical palette is empty")
    (OUT / "research_palette.json").write_text(json.dumps(colors, indent=2) + "\n", encoding="utf-8")
    return colors

def style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 8,
        "axes.labelcolor": INK, "axes.edgecolor": LINE, "text.color": INK,
        "xtick.color": INK, "ytick.color": INK, "xtick.labelsize": 7, "ytick.labelsize": 7,
        "xtick.major.size": 2.5, "ytick.major.size": 2.5,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.linewidth": .5, "axes.titlesize": 8, "axes.titlepad": 5,
        "legend.frameon": False, "legend.fontsize": 7.3,
        "pdf.fonttype": 42, "svg.fonttype": "none", "svg.hashsalt": "UFUG2106-WO01",
        "figure.facecolor": "white", "savefig.facecolor": "white",
    })

def export(figure, name):
    for ext in ("pdf", "svg", "png"):
        metadata = {"pdf": {"CreationDate": None}, "svg": {"Date": None}, "png": {}}[ext]
        figure.savefig(FIGURES / f"{name}.{ext}", dpi=300, metadata=metadata)
    plt.close(figure)

def method_handles(methods, with_lines=True):
    return [Line2D([], [], color=edge, marker=mark, linestyle=ls if with_lines else "none", markerfacecolor=fill,
                   markeredgecolor=edge, markersize=5, linewidth=1.15, label=name)
            for name, (mark, fill, edge, ls) in methods.items()]

def profile(aggregate, methods):
    fig, axes = plt.subplots(2, 1, figsize=(3.33, 3.20), sharex=True, sharey=True)
    fig.subplots_adjust(left=.205, right=.965, top=.821, bottom=.143, hspace=.45)
    index = {(r["method"], r["metric"]): r for r in aggregate}
    for ax, (field, title) in zip(axes, (("ratio_of_sums", "Ratio of sums"),
                                       ("geomean", "Geometric mean"))):
        ax.axhline(1, lw=.8, color=LINE, ls="--", zorder=1)
        ax.grid(axis="y", lw=.45, color=GRID, zorder=0)
        for offset, (method, (marker, fill, edge, _)) in zip((-.12, .12), methods.items()):
            ys = [float(index[(method, metric)][field]) for metric in METRICS]
            ax.scatter(np.arange(len(METRICS)) + offset, ys, s=29, marker=marker,
                       facecolors=fill, edgecolors=edge, linewidths=.75, zorder=3)
        ax.set_title(title, loc="left", fontweight="semibold")
        ax.set_yticks([.75, 1, 1.25, 1.50, 1.75, 2], ["0.75", "1", "1.25", "1.50", "1.75", "2"])
        ax.set_ylim(.682, 2.025)
        ax.set_xlim(-.45, 3.45)
    axes[-1].set_xticks(range(len(DISPLAY)), DISPLAY)
    fig.supylabel("Ratio to course baseline", x=.044, fontsize=8)
    fig.legend(handles=method_handles(methods, with_lines=False), loc="upper center", bbox_to_anchor=(.55, .98),
               ncol=2, columnspacing=1.45, handlelength=1.5)
    export(fig, "B1_normalized_profile")

def ecdf(rows, methods):
    fig, axes = plt.subplots(2, 2, figsize=(3.33, 3.79), sharey=True)
    fig.subplots_adjust(left=.185, right=.973, top=.841, bottom=.154, hspace=.54, wspace=.29)
    limits = {
        "area": (.51, 2.54, (.6, 1, 2)),
        "delay": (.65, 1.88, (.75, 1, 1.5)),
        "runtime_ms": (.60, 6.05, (.65, 1, 2, 5)),
        "adp": (.55, 3.06, (.6, 1, 2)),
    }
    for ax, metric, title in zip(axes.flat, METRICS, DISPLAY):
        low, high, ticks = limits[metric]
        ax.axvline(1, color=LINE, lw=.7, ls=":", zorder=1)
        ax.grid(axis="y", lw=.45, color=GRID)
        for method, (marker, fill, edge, linestyle) in methods.items():
            data = [float(r[f"ratio_{metric}"]) for r in rows
                    if r["method"] == method and r[f"ratio_{metric}"] != "NA"]
            if len(data) != 50 or min(data) <= low or max(data) >= high:
                raise ValueError(f"Reassess ECDF plotting range/denominator for {metric}: {data}")
            x, counts = np.unique(sorted(data), return_counts=True)
            y = np.cumsum(counts) / len(data)
            ax.step([low, *x, high], [0, *y, 1], where="post", color=edge,
                    linestyle=linestyle, lw=1.25, zorder=3)
            ax.scatter(x, y, s=10, marker=marker, facecolors=fill, edgecolors=edge,
                       linewidths=.33, zorder=4)
        ax.set_title(title, loc="left", fontweight="semibold")
        ax.set_xscale("log")
        ax.set_xlim(low, high)
        ax.set_ylim(-.035, 1.035)
        ax.xaxis.set_major_locator(FixedLocator(ticks))
        ax.xaxis.set_major_formatter(FixedFormatter([f"{tick:g}" for tick in ticks]))
        ax.xaxis.set_minor_locator(NullLocator())
        ax.set_yticks([0, .5, 1], ["0", "0.5", "1"])
    fig.supylabel("Fraction of cases at or below ratio", x=.044, fontsize=8)
    fig.supxlabel("Ratio to course baseline (log scale)", y=.036, fontsize=8)
    fig.legend(handles=method_handles(methods), loc="upper center", bbox_to_anchor=(.55, .983),
               ncol=2, columnspacing=1.45, handlelength=1.5)
    export(fig, "B2_casewise_ecdf")

def tradeoff(rows, colors):
    fig, axes = plt.subplots(1, 2, figsize=(6.90, 3.10), sharey=True)
    fig.subplots_adjust(left=.115, right=.981, top=.802, bottom=.20, wspace=.155)
    stage_style = {"1": ("o", colors["ResearchBlue"]), "2": ("^", colors["ResearchMint"])}
    bounds = (.49, 2.49, .652, 1.82)
    labels = {
        "V1": {"S2-025": (-8, -4, "right", "top")},
        "V2": {"S1-023": (-3, 9, "right", "bottom"),
               "S1-024": (6, -5, "left", "top"),
               "S2-021": (29, 1, "left", "center"),
               "S2-013": (-3, -19, "left", "top")},
    }
    for ax, method in zip(axes, ("V1", "V2")):
        ax.axhline(1, color=LINE, lw=.75, ls="--", zorder=1)
        ax.axvline(1, color=LINE, lw=.75, ls="--", zorder=1)
        ax.fill_between([bounds[0], 1], bounds[2], 1, color=colors["ResearchIvory"], zorder=0)
        ax.fill_between([1, bounds[1]], 1, bounds[3], color=colors["ResearchStone"], alpha=.38, zorder=0)
        ax.text(.023, .038, "Both lower", transform=ax.transAxes, va="bottom", color=LINE, fontsize=6.5)
        ax.text(.977, .97, "Both higher", transform=ax.transAxes, va="top", ha="right",
                color=LINE, fontsize=6.5)
        group = [r for r in rows if r["method"] == method]
        if len(group) != 50:
            raise ValueError(f"Trade-off denominator: {method}")
        for stage, (marker, fill) in stage_style.items():
            for meets in ("Y", "N"):
                points = [r for r in group if r["stage"] == stage and r["delay_ok"] == meets]
                ax.scatter([float(r["ratio_area"]) for r in points],
                           [float(r["ratio_delay"]) for r in points], marker=marker, s=24,
                           facecolors=fill if meets == "Y" else "none", edgecolors=INK,
                           linewidths=.52, zorder=3)
        for r in group:
            label = r["case_id"]
            if label in labels[method]:
                dx, dy, ha, va = labels[method][label]
                point = float(r["ratio_area"]), float(r["ratio_delay"])
                ax.annotate(label, point, xytext=(dx, dy), textcoords="offset points",
                            ha=ha, va=va, fontsize=6.8, zorder=5,
                            arrowprops=dict(arrowstyle="-", lw=.48, color=LINE, shrinkA=1.8, shrinkB=3))
        ax.set(xlim=bounds[:2], ylim=bounds[2:])
        ax.set_xticks([.5, 1, 1.5, 2, 2.4], ["0.5", "1", "1.5", "2", "2.4"])
        ax.set_yticks([.75, 1, 1.25, 1.5, 1.75], ["0.75", "1", "1.25", "1.50", "1.75"])
        ax.set_title(method, loc="left", fontweight="semibold")
    fig.supylabel("Delay / course baseline", x=.027, fontsize=8)
    fig.supxlabel("Area / course baseline", y=.063, fontsize=8)
    legend = [Line2D([], [], marker=mark, linestyle="none", markerfacecolor=fill,
                     markeredgecolor=INK, markeredgewidth=.55, markersize=5.3,
                     label=f"Stage {stage}") for stage, (mark, fill) in stage_style.items()]
    legend.append(Line2D([], [], linestyle="none", label="All 100 plotted observations meet their delay target"))
    fig.legend(handles=legend, loc="upper center", bbox_to_anchor=(.55, .985),
               ncol=3, columnspacing=1, handlelength=.9, handletextpad=.5)
    export(fig, "B3_area_delay_tradeoff")

def main():
    colors = palette_config()
    style()
    methods = {
        "V1": ("o", colors["ResearchSlate"], LINE, "--"),
        "V2": ("D", colors["ResearchBlue"], INK, "-"),
    }
    aggregate = [r for r in read_csv(OUT / "aggregate_metrics.csv")
                 if r["repeat"] == "1" and r["stage"] == "overall"]
    rows = [r for r in read_csv(OUT / "casewise_comparison.csv") if r["repeat"] == "1"]
    profile(aggregate, methods)
    ecdf(rows, methods)
    tradeoff(rows, colors)
    print("Exported B1–B3 in PDF, SVG and PNG.")

if __name__ == "__main__":
    main()
