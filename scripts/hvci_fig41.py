#!/usr/bin/env python3
"""
Figure 4.1 — Methodology overview.

A two-stage flow diagram: Stage 1 builds the case contrasts from administrative
data; Stage 2 codes the shopfronts and tests how far the codebook transfers.
Objective tags show which part of the design answers which objective.

Style follows hvci_figures.py (Okabe-Ito, DejaVu Sans, 300 dpi PNG + PDF).
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = Path(__file__).resolve().parent
OUT = HERE / "figures_out"

BLUE, ORANGE, GREEN, PINK = "#0072B2", "#D55E00", "#009E73", "#CC79A7"
GREY, INK = "#F2F2F2", "#222222"

plt.rcParams.update({"font.family": "DejaVu Sans", "savefig.dpi": 300,
                     "savefig.bbox": "tight"})

fig, ax = plt.subplots(figsize=(11.4, 7.0))
ax.set_xlim(0, 107)
ax.set_ylim(0, 100)
ax.axis("off")


def box(x, y, w, h, title, body="", edge=INK, fill="white", lw=1.1, ts=9.2, bs=8.0,
        ty=0.62, by=0.26):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.9,rounding_size=1.2",
                                linewidth=lw, edgecolor=edge, facecolor=fill, zorder=3))
    if body:
        ax.text(x + w / 2, y + h * ty, title, ha="center", va="center",
                fontsize=ts, fontweight="bold", color=INK, zorder=4)
        ax.text(x + w / 2, y + h * by, body, ha="center", va="center",
                fontsize=bs, color="#444444", zorder=4)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=ts, fontweight="bold", color=INK, zorder=4)


def arrow(x1, y1, x2, y2, color=INK, lw=1.3):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=13, linewidth=lw, color=color, zorder=2))


def tag(x, y, text, color):
    ax.text(x, y, text, fontsize=8.0, fontweight="bold", color=color,
            ha="left", va="center", zorder=5, linespacing=1.35)


# ── stage panels ───────────────────────────────────────────────────────────
ax.add_patch(FancyBboxPatch((1.5, 3), 44, 92, boxstyle="round,pad=0.6,rounding_size=1.5",
                            linewidth=0, facecolor=GREY, zorder=0))
ax.add_patch(FancyBboxPatch((54.5, 3), 44, 92, boxstyle="round,pad=0.6,rounding_size=1.5",
                            linewidth=0, facecolor=GREY, zorder=0))
ax.text(23.5, 92.5, "STAGE 1  ·  constructing the contrasts",
        ha="center", fontsize=9.6, fontweight="bold", color=INK)
ax.text(76.5, 92.5, "STAGE 2  ·  reading and transferring",
        ha="center", fontsize=9.6, fontweight="bold", color=INK)

# ── Stage 1 ────────────────────────────────────────────────────────────────
L, W = 6, 33
box(L, 81, W, 6.5, "618 GLA high streets", "complete spatial frame")
arrow(23.5, 81, 23.5, 76.5)
box(L, 69, W, 7.5, "Two axes of change",
    "residential price  ·  commercial rateable value", edge=BLUE)
arrow(23.5, 69, 23.5, 64.5)
box(L, 57, W, 7.5, "Eligibility filter", "→ 521 high streets with sufficient data")
arrow(23.5, 57, 23.5, 52.5)
box(L, 45, W, 7.5, "Four quadrants",
    "Q1 both up · Q2 residential · Q3 rateable · Q4 neither", bs=7.4)
arrow(23.5, 45, 23.5, 40.5)
box(L, 32, W, 8.5, "Quadrant-specific ranking",
    "→ candidate shortlist\n→ feasibility and context checks", bs=7.6)
arrow(23.5, 32, 23.5, 27.5)
box(L, 19, W, 8.5, "Eight case high streets", "two per quadrant", edge=BLUE, lw=1.9)

arrow(23.5, 19, 23.5, 14)
ax.text(23.5, 11.5, "purposive contrasts, not a representative sample",
        ha="center", fontsize=7.8, style="italic", color="#555555")

# ── Stage 1 → Stage 2 ──────────────────────────────────────────────────────
arrow(41.5, 23.2, 57.5, 84.5, color=BLUE, lw=1.6)
# Objective 1 spans the two stages: the typology defines the types, the coding
# describes the streetscape, and the comparison is between them.
ax.text(46.6, 53, "Objective 1 · streetscape comparison", rotation=69.5,
        rotation_mode="anchor", ha="center", va="bottom", fontsize=8.0,
        fontweight="bold", color=ORANGE, zorder=5)

# ── Stage 2 ────────────────────────────────────────────────────────────────
R = 59
box(R, 81, W, 6.5, "310 shopfront units", "complete enumeration in the eight boundaries", bs=7.6)
arrow(76.5, 81, 76.5, 76.5)
box(R, 68, W, 8.5, "Manual coding",
    "26 fields · five codebook layers\nC1–C8 · G1–G5 · D1–D3", edge=ORANGE, bs=7.6)

arrow(76.5, 68, 76.5, 63.5)
box(R, 53, W, 10.5, "Blind re-test (n = 50)",
    "C6 below the 0.61 threshold\n→ codebook revision v1.1\n→ full re-code of all 310 units",
    edge=GREEN, bs=7.6, ty=0.74, by=0.28)
tag(93.2, 58.2, "Objective 2\nreliability\nbenchmark", GREEN)
arrow(76.5, 53, 76.5, 48.5)

box(R, 39, W, 9.5, "Vision–language model",
    "308 unit-level crops\ncore pass + marker pass", edge=PINK, bs=7.6)
arrow(76.5, 39, 76.5, 34.5)
box(R, 26, W, 8.5, "Unit-level agreement",
    "κ, PABAK, AC1 · per-variable hierarchy", bs=7.6)
arrow(76.5, 26, 76.5, 21.5)
box(R, 11, W, 10.5, "Street-level substitution",
    "do the spatial conclusions survive?\nrankings · quadrant means · boundary cases",
    edge=PINK, lw=1.9, bs=7.6)
tag(93.2, 16.2, "Objective 2\ntransfer &\nsubstitution", PINK)

OUT.mkdir(exist_ok=True)
for ext in ("png", "pdf"):
    fig.savefig(OUT / f"figure_4_1_methodology_overview.{ext}")
plt.close(fig)
print("wrote figure_4_1_methodology_overview.png / .pdf")
