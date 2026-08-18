#!/usr/bin/env python3
"""
HVCI figure add-on: Figures 5.5 and 5.6
=======================================

Two figures that replace Table 5.2 and Table 5.3 in the Results chapter, so the
material stops counting against the word limit (the handbook excludes figures
but not tables) and reads better besides.

    Figure 5.2  Frontage condition and recent-investment cues, by street
                (replaces Table 5.2)
    Figure 5.3  G markers, D markers and cultural markers, by quadrant
                (replaces Table 5.3)

Style follows hvci_figures.py: Okabe-Ito quadrant colours, DejaVu Sans,
300 dpi PNG + PDF into figures_out/, left-aligned two-line titles that state the
finding, direct value labels so each figure is intelligible from itself and its
caption alone.

Values are the equal-weighted street/quadrant figures reported in Chapter 5 and
verified against HVCI_street_indicators.xlsx.

Usage
-----
    python hvci_figures_addon.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
OUT = HERE / "figures_out"

QCOL = {"Q1": "#0072B2", "Q2": "#D55E00", "Q3": "#009E73", "Q4": "#CC79A7"}
QNAME = {"Q1": "Q1 both above reference", "Q2": "Q2 residential only",
         "Q3": "Q3 retail only", "Q4": "Q4 neither above reference"}

# good / fair / poor: dark -> neutral -> warm, separable in greyscale
C6COL = {"good": "#0072B2", "fair": "#BFBFBF", "poor": "#D55E00"}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 10.5,
    "axes.labelsize": 9.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linewidth": 0.6,
    "figure.dpi": 110,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

CAPTIONS: list[tuple[str, str]] = []


def save(fig, name: str, caption: str) -> None:
    OUT.mkdir(exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"{name}.{ext}")
    plt.close(fig)
    CAPTIONS.append((name, caption))
    print(f"  wrote {name}.png / .pdf")


# street, quadrant, good%, fair%, poor%, C8%   (descending by good%)
COND = [
    ("Ladbroke Grove",  "Q2", 69.2, 25.6,  5.1,  0.0),
    ("Francis Road",    "Q3", 67.4, 28.3,  4.3,  6.5),
    ("Hatch Lane",      "Q1", 54.8, 38.7,  6.5,  3.2),
    ("Commercial Road", "Q2", 49.0, 45.1,  5.9,  2.0),
    ("Bounces Road",    "Q3", 48.8, 41.5,  9.8, 19.5),
    ("Oldhill Street",  "Q1", 44.8, 41.4, 13.8, 37.9),
    ("Camberwell Road", "Q4", 30.8, 51.3, 17.9,  7.7),
    ("Beulah Road",     "Q4", 29.4, 61.8,  8.8,  8.8),
]

# quadrant, n units, G density, D density, C5 %
QUAD = [
    ("Q1", 60, 0.020, 0.048, 22.2),
    ("Q2", 90, 0.376, 0.020, 21.0),
    ("Q3", 87, 0.335, 0.024, 15.3),
    ("Q4", 73, 0.103, 0.051, 22.0),
]


def fig_5_2() -> None:
    """Frontage condition by street, with recent-investment cues alongside."""
    fig, (ax, axr) = plt.subplots(
        1, 2, figsize=(9.6, 5.0), sharey=True,
        gridspec_kw={"width_ratios": [3.05, 1.0], "wspace": 0.06})

    ys = list(range(len(COND)))
    for y, (street, q, good, fair, poor, c8) in enumerate(COND):
        left = 0.0
        for share, key in ((good, "good"), (fair, "fair"), (poor, "poor")):
            ax.barh(y, share, left=left, height=0.62, color=C6COL[key],
                    edgecolor="white", linewidth=0.8, zorder=3)
            if share >= 7.0:
                ax.text(left + share / 2, y, f"{share:.1f}",
                        ha="center", va="center", fontsize=8.0, zorder=4,
                        color="white" if key != "fair" else "#333333")
            left += share

    # the Q4 boundary: no street above it dips below 44.8% good
    ax.axvline(44.8, color="#444444", lw=1.0, ls=(0, (4, 3)), zorder=5)
    ax.text(1.0, len(COND) - 0.18,
            "dashed line: 44.8, the lowest good-condition share among the other six streets",
            fontsize=7.8, color="#444444", ha="left", va="center")

    ax.set_yticks(ys)
    ax.set_yticklabels([s for s, *_ in COND])
    for tick, (_, q, *_rest) in zip(ax.get_yticklabels(), COND):
        tick.set_color(QCOL[q])
    ax.set_ylim(len(COND) + 0.05, -0.6)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of coded units (%)")
    ax.grid(axis="y", visible=False)

    axr.barh(ys, [c8 for *_r, c8 in COND], height=0.62, color="#4D4D4D",
             zorder=3)
    for y, (*_r, c8) in enumerate(COND):
        axr.text(c8 + 1.2, y, f"{c8:.1f}", va="center", fontsize=8.0)
    axr.set_xlim(0, 46)
    axr.set_ylim(len(COND) + 0.05, -0.6)
    axr.set_xlabel("C8 recent-investment\ncues (%)")
    axr.grid(axis="y", visible=False)

    handles = [Patch(facecolor=C6COL[k], label=k) for k in ("good", "fair", "poor")]
    ax.legend(handles=handles, ncol=3, fontsize=8.5, frameon=False,
              loc="upper center", bbox_to_anchor=(0.5, -0.15),
              title="C6 frontage condition", title_fontsize=8.5)

    fig.suptitle("Maintenance separates the Q4 streets; visible investment does not follow it\n"
                 "Ladbroke Grove has the best-maintained frontages and no investment cues at all; "
                 "Oldhill Street has the most cues and the third-worst condition",
                 x=0.055, ha="left", fontsize=10.5, y=1.045)

    save(fig, "figure_5_2_condition_and_investment",
         "Frontage condition (C6 v1.1) and visible recent-investment cues (C8) "
         "for each of the eight case-study streets, ordered by the share of "
         "units in good condition. Street labels are coloured by change-type "
         "quadrant. Percentages are of all coded units on that street. The two "
         "Q4 streets fall below every other street on good condition, but C8 "
         "does not vary in the same order.")


def fig_5_3() -> None:
    """G, D and cultural markers summarised by quadrant."""
    fig, axes = plt.subplots(1, 3, figsize=(9.8, 3.7))
    qs = [q for q, *_ in QUAD]
    cols = [QCOL[q] for q in qs]
    ys = list(range(len(qs)))

    panels = [
        (2, "G-marker density\n(per trading unit)", 0.44, "{:.3f}"),
        (3, "D-marker density\n(per unit)",         0.075, "{:.3f}"),
        (4, "C5 cultural marker (%)",               27.0, "{:.1f}"),
    ]

    for ax, (idx, label, xmax, fmt) in zip(axes, panels):
        vals = [row[idx] for row in QUAD]
        ax.barh(ys, vals, height=0.62, color=cols, zorder=3)
        for y, v in zip(ys, vals):
            ax.text(v + xmax * 0.03, y, fmt.format(v), va="center", fontsize=8.2)
        ax.set_yticks(ys)
        ax.set_yticklabels(qs if ax is axes[0] else [])
        ax.set_ylim(len(qs) - 0.4, -0.6)
        ax.set_xlim(0, xmax)
        ax.set_xlabel(label)
        ax.grid(axis="y", visible=False)

    fig.suptitle("Only the gentrification markers separate the quadrants — and not in the expected order\n"
                 "Q1, the only type where both axes rose, has the lowest G density; "
                 "disinvestment and cultural markers are flat across all four",
                 x=0.055, ha="left", fontsize=10.5, y=1.10)

    handles = [Patch(facecolor=QCOL[q], label=f"{QNAME[q]}  (n={n})")
               for q, n, *_ in QUAD]
    fig.legend(handles=handles, ncol=2, fontsize=8.4, frameon=False,
               loc="lower center", bbox_to_anchor=(0.5, -0.20))

    save(fig, "figure_5_3_markers_by_quadrant",
         "Gentrification-associated markers, disinvestment-associated markers "
         "and cultural markers summarised by change-type quadrant. Each "
         "quadrant value is the equal-weighted mean of its two streets. "
         "G-marker density uses trading units as the denominator; D-marker "
         "density uses all units.")


def main() -> None:
    fig_5_2()
    fig_5_3()
    print("\nSuggested captions\n" + "-" * 60)
    for name, cap in CAPTIONS:
        print(f"\n{name}\n  {cap}")


if __name__ == "__main__":
    main()
