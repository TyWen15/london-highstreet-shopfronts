#!/usr/bin/env python3
"""
Figure 5.7 — effect of substituting model codes for manual codes.

Replaces Table 5.8. A dumbbell chart: manual value on one end, model value on
the other, with the direction of the shift and whether the underlying finding
survives. Two panels because the indicators are on different scales.

Style follows hvci_figures.py.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
OUT = HERE / "figures_out"

SURV = "#009E73"   # survives
FAIL = "#D55E00"   # does not survive
PART = "#E69F00"   # direction survives, discrimination weakens

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.titlesize": 10.5, "axes.labelsize": 9.5,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.6,
    "figure.dpi": 110, "savefig.dpi": 300, "savefig.bbox": "tight",
})

# label, manual, model, status
PCT = [
    ("Ladbroke Grove — F&B %",        44.7, 39.5, SURV),
    ("Commercial Road — F&B %",       43.1, 45.1, SURV),
    ("Bounces Road — national chain %", 5.0,  0.0, PART),
    ("Francis Road — national chain %", 4.3,  0.0, PART),
    ("Beulah Road — C6 good %",       29.4, 82.4, FAIL),
    ("Camberwell Road — C6 good %",   30.8, 74.4, FAIL),
]
DEN = [
    ("Q1 quadrant — G density",       0.020, 0.433, FAIL),
    ("Q4 quadrant — G density",       0.103, 0.121, FAIL),
    ("Oldhill Street — G density",    0.000, 0.545, FAIL),
]


def panel(ax, rows, xmax, fmt, xlabel):
    ys = list(range(len(rows)))
    for y, (lab, man, mod, col) in zip(ys, rows):
        ax.plot([man, mod], [y, y], color=col, lw=2.2, alpha=0.45, zorder=2,
                solid_capstyle="round")
        ax.scatter([man], [y], s=95, facecolor="white", edgecolor="#333333",
                   linewidths=1.4, zorder=4)
        ax.scatter([mod], [y], s=95, color=col, zorder=4,
                   edgecolor="white", linewidths=1.0)
        off = 1 if mod >= man else -1
        ax.annotate(fmt.format(mod), (mod, y), textcoords="offset points",
                    xytext=(off * 11, 0), ha="left" if off > 0 else "right",
                    va="center", fontsize=8.0, color=col)
        ax.annotate(fmt.format(man), (man, y), textcoords="offset points",
                    xytext=(-off * 11, 0), ha="right" if off > 0 else "left",
                    va="center", fontsize=8.0, color="#333333")
    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows])
    ax.set_ylim(len(rows) - 0.4, -0.6)
    ax.set_xlim(*xmax)
    ax.set_xlabel(xlabel)
    ax.grid(axis="y", visible=False)


fig, (a1, a2) = plt.subplots(
    2, 1, figsize=(8.8, 6.2),
    gridspec_kw={"height_ratios": [len(PCT), len(DEN)], "hspace": 0.42})

panel(a1, PCT, (-6, 100), "{:.1f}", "Share of units (%)")
panel(a2, DEN, (-0.10, 0.64), "{:.3f}", "G-marker density (per trading unit)")

fig.suptitle("Substituting model codes leaves two of five findings intact\n"
             "Composition transfers; frontage condition and the gentrification markers do not",
             x=0.02, ha="left", fontsize=10.5, y=1.01)

handles = [
    Line2D([], [], marker="o", ls="", markerfacecolor="white",
           markeredgecolor="#333333", markersize=9, label="manual code"),
    Line2D([], [], marker="o", ls="", color=SURV, markersize=9, label="finding survives"),
    Line2D([], [], marker="o", ls="", color=PART, markersize=9,
           label="direction survives, discrimination weakens"),
    Line2D([], [], marker="o", ls="", color=FAIL, markersize=9, label="finding does not survive"),
]
fig.legend(handles=handles, ncol=2, fontsize=8.4, frameon=False,
           loc="lower center", bbox_to_anchor=(0.5, -0.075))

OUT.mkdir(exist_ok=True)
for ext in ("png", "pdf"):
    fig.savefig(OUT / f"figure_5_6_model_substitution.{ext}")
plt.close(fig)
print("wrote figure_5_6_model_substitution.png / .pdf")
