"""
Plot the characterization sweeps written by sweep.py.

Reads results/sweeps/*.csv (the tables are the full data; the plot is a summary)
and writes results/sweeps/characterization.png.
"""

import csv

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

SWEEPS = "results/sweeps"
# categorical colors in fixed order, each with its own marker so identity is not
# carried by color alone
SERIES = [("#257de0", "o"), ("#f47230", "s"), ("#00b894", "^"), ("#f2a600", "D")]
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"


def read(name):
    with open(f"{SWEEPS}/{name}.csv") as fh:
        return list(csv.DictReader(fh))


def style(ax, title, xlabel, ylabel):
    ax.set_title(title, loc="left", fontsize=11, color=INK)
    ax.set_xlabel(xlabel, color=MUTED)
    ax.set_ylabel(ylabel, color=MUTED)
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=MUTED)


def tradeoff(ax):
    rows = [r for r in read("tolerance") if r["N"] == "512"]
    for (color, marker), K in zip(SERIES, ("2", "4", "6", "8")):
        pts = [r for r in rows if r["design"] == "convex_tol" and r["K"] == K]
        x = [float(r["psl_db"]) for r in pts]
        y = [float(r["notch_mean_db"]) for r in pts]
        ax.plot(x, y, color=color, marker=marker, ms=6, lw=1.5, label=f"convex, K = {K}")
        # direct labels at the two ends of each tolerance path
        ax.annotate(f"K={K} ±0", (x[0], y[0]), textcoords="offset points", xytext=(6, 2),
                    fontsize=8, color=INK)
        ax.annotate("±∞", (x[-1], y[-1]), textcoords="offset points", xytext=(6, -8),
                    fontsize=8, color=INK)
    ceil = next(r for r in rows if r["design"] == "ap_ceiling")
    ax.plot(float(ceil["psl_db"]), float(ceil["notch_mean_db"]), marker="X", ms=9,
            color=INK, ls="none", label="ceiling only (from chirp)")
    style(ax, "Trade-off, N = 512: passband tolerance ±0 → ±∞ dB",
          "Peak sidelobe (dB)  ← better", "Mean notch depth (dB)  ← better")
    ax.set_xlim(right=1)   # room for the legend clear of the data
    ax.legend(fontsize=8, frameon=False, loc="lower right")


def length(ax):
    rows = read("length")
    x = [int(r["N"]) for r in rows]
    for key, (color, marker), label in (("notch_mean_db", SERIES[0], "mean"),
                                        ("notch_worst_db", SERIES[1], "worst bin")):
        y = [float(r[key]) for r in rows]
        ax.plot(x, y, color=color, marker=marker, ms=6, lw=2, label=label)
        ax.annotate(label, (x[-1], y[-1]), textcoords="offset points", xytext=(6, -3),
                    fontsize=8, color=INK)
    ax.set_xscale("log", base=2)
    ax.set_xticks(x, [str(v) for v in x])
    ax.axhline(-30, color=MUTED, lw=1, ls="--")
    ax.annotate("speaker's goal, about −30 dB", (x[0], -30), textcoords="offset points", xytext=(2, 4),
                fontsize=8, color=MUTED)
    style(ax, "Ceiling-only notch vs. pulse length", "Samples per pulse, N",
          "Notch depth (dB)")
    ax.legend(fontsize=8, frameon=False)


def convergence(ax, key, title, ylabel):
    rows = read("convergence")
    names = list(dict.fromkeys(r["design"] for r in rows))
    for (color, marker), name in zip(SERIES, names):
        pts = [r for r in rows if r["design"] == name]
        ax.plot([int(r["passes"]) for r in pts], [float(r[key]) for r in pts],
                color=color, marker=marker, ms=5, lw=2, label=name)
    ax.set_xscale("log")
    style(ax, title, "Projection passes", ylabel)
    ax.legend(fontsize=7, frameon=False)


if __name__ == "__main__":
    fig, ax = plt.subplots(2, 2, figsize=(12, 9))
    tradeoff(ax[0, 0])
    length(ax[0, 1])
    convergence(ax[1, 0], "notch_mean_db", "Convergence, N = 512, K = 4: notch",
                "Mean notch depth (dB)")
    convergence(ax[1, 1], "psl_db", "Convergence, N = 512, K = 4: sidelobes",
                "Peak sidelobe (dB)")
    fig.tight_layout()
    fig.savefig(f"{SWEEPS}/characterization.png", dpi=130)
    print(f"wrote {SWEEPS}/characterization.png")
