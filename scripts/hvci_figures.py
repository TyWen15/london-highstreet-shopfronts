#!/usr/bin/env python3
"""
HVCI figure generation
======================

Produces the five data figures for the dissertation, at 300 dpi in both PNG and
PDF, into figures_out/.

    Figure 4.2  618 high streets: house-price change x rent change, quadrants
    Figure 5.1  Retail composition of the eight streets
    Figure 5.2  G-marker density by street, grouped by quadrant   <- the key one
    Figure 5.3  Model agreement against the coder's own test-retest agreement
    Figure 5.4  Cultural-marker recognition by street

Two further figures are not produced here: Figure 3.1 (a map, needs the GeoPackage
and geopandas) and Figure 4.1 (a workflow diagram, better drawn by hand).

The handbook requires every figure to be intelligible from the figure and its
caption alone, so each one carries its own axis labels, direct value labels and
a short subtitle. Suggested captions are printed at the end of the run.

Usage
-----
    python hvci_figures.py
    python hvci_figures.py --only 5.2

Requires: matplotlib, openpyxl
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
except ImportError:
    sys.exit("Missing dependency: matplotlib.  Run:  pip install matplotlib")

try:
    import openpyxl
except ImportError:
    sys.exit("Missing dependency: openpyxl.  Run:  pip install openpyxl")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent          # repository root
OUT = ROOT / "figures"
MASTER = ROOT / "data" / "highstreet_MASTER_618.csv"
WORKBOOK = ROOT / "coding" / "HVCI_shopfront_coding_sheet_v4_EN.xlsx"
INDICATORS = ROOT / "coding" / "HVCI_street_indicators.xlsx"
PRED_CORE = ROOT / "model" / "predictions.csv"
PRED_MARK = ROOT / "model" / "predictions_markers.csv"

# Okabe-Ito: distinguishable in colour and when printed greyscale
QCOL = {"Q1": "#0072B2", "Q2": "#D55E00", "Q3": "#009E73", "Q4": "#CC79A7"}
QNAME = {"Q1": "Q1 both above reference", "Q2": "Q2 residential only",
         "Q3": "Q3 retail only", "Q4": "Q4 neither above reference"}

STREETS = [
    ("Oldhill Street", "03_oldhill_street_clapton", "Q1"),
    ("Hatch Lane", "02_hatch_lane_chingford", "Q1"),
    ("Ladbroke Grove", "05_ladbroke_grove", "Q2"),
    ("Commercial Road", "06_commercial_road_limehouse", "Q2"),
    ("Bounces Road", "01_bounces_road_edmonton", "Q3"),
    ("Francis Road", "04_francis_road_leyton", "Q3"),
    ("Beulah Road", "08_beulah_road_thornton_heath", "Q4"),
    ("Camberwell Road", "07_camberwell_road", "Q4"),
]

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


def code_of(v) -> str:
    if v is None:
        return ""
    s = str(v).strip()
    return s.split()[0] if s else ""


# ---------------------------------------------------------------------------
# data loaders
# ---------------------------------------------------------------------------

def load_units() -> list[dict]:
    wb = openpyxl.load_workbook(WORKBOOK, read_only=True, data_only=True)
    it = wb["coding"].iter_rows(values_only=True)
    header = next(it)
    idx = {n: i for i, n in enumerate(header) if n}
    smap = {folder: (label, q) for label, folder, q in STREETS}
    rows = []
    for r in it:
        i = idx.get("unit_id")
        if i is None or not r[i]:
            continue
        street = str(r[idx["street"]]).strip() if "street" in idx and r[idx["street"]] else ""
        if street not in smap:
            continue
        label, q = smap[street]
        rows.append({
            "unit_id": str(r[i]).strip().replace("-", "_"),
            "street": label, "q": q,
            "C1": code_of(r[idx["C1_occupancy"]]),
            "C2": code_of(r[idx["C2_category"]]),
            "C3": code_of(r[idx["C3_ownership"]]),
            "C5": code_of(r[idx["C5_cultural_marker"]]),
            "C6": code_of(r[idx["C6_condition"]]),
            "C8": code_of(r[idx["C8_recent_invest"]]),
            "G": sum(1 for g in ("G1_minimalist", "G2_artisan_vocab",
                                 "G3_exposed_materials", "G4_lifestyle",
                                 "G5_boutique_agent")
                     if g in idx and code_of(r[idx[g]]) == "1"),
        })
    return rows


def load_indicators() -> dict[str, dict]:
    wb = openpyxl.load_workbook(INDICATORS, read_only=True, data_only=True)
    rows = list(wb["By street"].iter_rows(values_only=True))
    idx = {n: i for i, n in enumerate(rows[0]) if n}
    name_fix = {"Oldhill Street, Clapton": "Oldhill Street",
                "Hatch Lane, Chingford": "Hatch Lane",
                "Ladbroke Grove": "Ladbroke Grove",
                "Commercial Road, Limehouse": "Commercial Road",
                "Bounces Road, Edmonton": "Bounces Road",
                "Francis Road, Leyton": "Francis Road",
                "Beulah Road, Thornton Heath": "Beulah Road",
                "Camberwell Road": "Camberwell Road"}
    out = {}
    for r in rows[1:]:
        nm = r[idx["Street"]]
        if not nm:
            continue
        out[name_fix.get(nm, nm)] = {k: r[i] for k, i in idx.items()}
    return out


# ---------------------------------------------------------------------------
# Figure 4.2 — the Stage 1 scatter
# ---------------------------------------------------------------------------

def fig_4_2() -> None:
    if not MASTER.exists():
        print("  skip 4.2: highstreet_MASTER_618.csv not found")
        return
    with MASTER.open(newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))

    def f(r, k):
        try:
            return float(r[k])
        except (TypeError, ValueError):
            return None

    pts = [(f(r, "hp_relB"), f(r, "rv_relLondon"), r["quadrant"], r["name"])
           for r in rows]
    pts = [p for p in pts if p[0] is not None and p[1] is not None]

    cases = {"Oldhill Street, Clapton.": "Oldhill St",
             "Hatch Lane, Chingford.": "Hatch Lane",
             "Ladbroke Grove, Ladbroke Grove": "Ladbroke Grove",
             "Commercial Road, Limehouse.": "Commercial Rd",
             "Bounces Road, Edmonton.": "Bounces Rd",
             "Francis Road, Leyton": "Francis Rd",
             "Beulah Road, Thornton Heath.": "Beulah Rd",
             "Camberwell Road, Camberwell.": "Camberwell Rd"}

    fig, ax = plt.subplots(figsize=(7.2, 6.0))
    ax.axhline(0, color="#444444", lw=1.0, zorder=1)
    ax.axvline(0, color="#444444", lw=1.0, zorder=1)

    unassigned = [(x, y) for x, y, q, _ in pts if not q]
    if unassigned:
        ax.scatter(*zip(*unassigned), s=9, c="#CCCCCC", edgecolors="none",
                   zorder=2, label=f"not assigned ({len(unassigned)})")
    for qk in ["Q1", "Q2", "Q3", "Q4"]:
        sel = [(x, y) for x, y, q, _ in pts if q.startswith(qk)]
        if sel:
            ax.scatter(*zip(*sel), s=13, c=QCOL[qk], alpha=0.55,
                       edgecolors="none", zorder=3,
                       label=f"{QNAME[qk]} (n={len(sel)})")

    for x, y, q, nm in pts:
        if nm in cases:
            ax.scatter([x], [y], s=78, facecolors="none",
                       edgecolors="#111111", linewidths=1.5, zorder=5)
            ax.annotate(cases[nm], (x, y), textcoords="offset points",
                        xytext=(7, 5), fontsize=8, fontweight="bold", zorder=6)

    for tx, ty, lab in [(0.97, 0.97, "both above reference"), (0.97, 0.03, "residential only"),
                        (0.03, 0.97, "retail only"), (0.03, 0.03, "neither above reference")]:
        ax.text(tx, ty, lab, transform=ax.transAxes, fontsize=8.5,
                color="#666666", style="italic",
                ha="right" if tx > 0.5 else "left",
                va="top" if ty > 0.5 else "bottom")

    ax.set_xlabel("House-price change relative to borough (percentage points)")
    ax.set_ylabel("Retail rateable-value change relative to London (pp)")
    ax.set_title("Two axes of high-street change move independently\n"
                 "618 Greater London high streets, 2015–2024; r = 0.024 across "
                 "the 521 with sufficient data", loc="left", pad=12)
    ax.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=8)
    save(fig, "figure_4_2_stage1_scatter",
         "Change in house prices (relative to borough) against change in retail "
         "rateable values (relative to London) for 618 Greater London high "
         "streets. Quadrants are defined by the sign of each relative change. "
         "The eight case-study streets are ringed. The two axes are essentially "
         "uncorrelated (r = 0.024, n = 521).")


# ---------------------------------------------------------------------------
# Figure 5.1 — retail composition
# ---------------------------------------------------------------------------

def fig_5_1(units) -> None:
    groups = [
        ("Food & drink", {"03", "04", "05", "06"}, "#D55E00"),
        ("Convenience & grocery", {"01", "02"}, "#E69F00"),
        ("Personal & health services", {"07", "08"}, "#009E73"),
        ("Professional services", {"09"}, "#56B4E9"),
        ("Comparison & second-hand", {"10", "13"}, "#0072B2"),
        ("Community & institutional", {"11"}, "#CC79A7"),
        ("Other, auto, betting", {"12", "14", "15"}, "#999999"),
        ("Not codable", {"99"}, "#DDDDDD"),
    ]
    labels = [s for s, _, _ in STREETS]
    fig, ax = plt.subplots(figsize=(8.6, 5.0))
    left = [0.0] * len(labels)
    ypos = range(len(labels))

    for gname, codes, colour in groups:
        vals = []
        for lab in labels:
            us = [u for u in units if u["street"] == lab]
            vals.append(100 * sum(1 for u in us if u["C2"] in codes) / max(len(us), 1))
        ax.barh(list(ypos), vals, left=left, color=colour, label=gname,
                height=0.68, edgecolor="white", linewidth=0.6)
        for i, (v, l) in enumerate(zip(vals, left)):
            if v >= 7:
                ax.text(l + v / 2, i, f"{v:.0f}", ha="center", va="center",
                        fontsize=7.5,
                        color="white" if gname != "Not codable" else "#555555")
        left = [a + b for a, b in zip(left, vals)]

    ax.set_yticks(list(ypos))
    ax.set_yticklabels([f"{s}\n{QNAME[q]}" for s, _, q in STREETS], fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of coded units (%)")
    ax.grid(axis="y", visible=False)
    ax.set_title("Where houses gentrified, the street turned to food and drink\n"
                 "Retail composition of the eight case-study high streets",
                 loc="left", pad=12)
    ax.legend(ncol=3, fontsize=8, loc="upper center",
              bbox_to_anchor=(0.5, -0.13), frameon=False)
    save(fig, "figure_5_1_retail_composition",
         "Retail composition of the eight case-study high streets, as a "
         "percentage of coded units. The two Q2 streets, where house prices rose "
         "but retail rents did not, carry 43–46% food and drink; no other street "
         "exceeds 24%.")


# ---------------------------------------------------------------------------
# Figure 5.2 — G-marker density (the key figure)
# ---------------------------------------------------------------------------

def fig_5_2(units) -> None:
    dens, qof = {}, {}
    for lab, _, q in STREETS:
        us = [u for u in units if u["street"] == lab]
        occ = [u for u in us if u["C1"] == "1"]
        dens[lab] = sum(u["G"] for u in occ) / len(occ) if occ else 0.0
        qof[lab] = q

    qs = ["Q1", "Q2", "Q3", "Q4"]
    qmean = {q: sum(dens[s] for s in dens if qof[s] == q) / 2 for q in qs}

    fig, ax = plt.subplots(figsize=(8.4, 5.4))
    for i, q in enumerate(qs):
        ss = sorted([s for s, _, qq in STREETS if qq == q], key=lambda s: dens[s])
        lo, hi = ss[0], ss[1]
        ax.plot([dens[lo], dens[hi]], [i, i], color=QCOL[q], lw=2.6,
                alpha=0.35, zorder=2, solid_capstyle="round")
        ax.scatter([qmean[q]], [i], marker="|", s=560, color=QCOL[q],
                   linewidths=2.2, zorder=3)
        # the lower street is labelled below its point, the higher one above,
        # so the two labels in a quadrant can never collide
        for s, dy, va in ((lo, -22, "top"), (hi, 22, "bottom")):
            ax.scatter([dens[s]], [i], s=115, color=QCOL[q], zorder=4,
                       edgecolors="white", linewidths=1.2)
            ax.annotate(f"{s}  {dens[s]:.3f}", (dens[s], i),
                        textcoords="offset points", xytext=(0, dy),
                        ha="center", va=va, fontsize=8.2)

    ax.set_yticks(range(len(qs)))
    ax.set_yticklabels([QNAME[q] for q in qs])
    ax.set_ylim(len(qs) - 0.45, -0.55)          # inverted, with room for labels
    ax.set_xlim(-0.05, 0.70)
    ax.set_xlabel("Gentrification-marker density\n"
                  "(mean count of G1–G5 markers per trading unit)")
    ax.grid(axis="y", visible=False)
    ax.set_title("The street, not the quadrant, is the meaningful unit\n"
                 "The widest gap within a single quadrant (0.540) exceeds the "
                 "full range of quadrant means (0.355)", loc="left", pad=14)
    ax.scatter([], [], marker="|", s=200, color="#555555", label="quadrant mean")
    ax.scatter([], [], s=80, color="#555555", label="individual street")
    ax.legend(ncol=2, fontsize=8.5, loc="upper center",
              bbox_to_anchor=(0.5, -0.16), frameon=False)
    save(fig, "figure_5_2_gdensity_by_street",
         "Gentrification-marker density for each of the eight case-study "
         "streets, grouped by change-type quadrant. Bars span the two streets in "
         "each quadrant; the vertical tick is the equal-weighted mean of its two "
         "streets. Q3 has the widest within-quadrant span in the dataset.")


# ---------------------------------------------------------------------------
# Figure 5.3 — model agreement against the repeatability benchmark
# ---------------------------------------------------------------------------

def fig_5_3() -> None:
    # C6 is ordinal, so its pair uses linearly weighted kappa; the rest are nominal
    # Primary results use the original human reference labels and all 308 parsed
    # core units. C6 therefore uses 0.378 here; 0.391 belongs to the separate
    # three-condition experiment on the common n=302 unit set.
    data = [("C1\noccupancy", 0.810, 0.785), ("C2\ncategory", 0.691, 0.765),
            ("C3\nownership", 0.672, 0.488), ("C6 condition\n(weighted κ)", 0.823, 0.378)]
    labels = [d[0] for d in data]
    ceiling = [d[1] for d in data]
    model = [d[2] for d in data]
    x = range(len(data))
    w = 0.36

    fig, ax = plt.subplots(figsize=(7.0, 4.4))
    b1 = ax.bar([i - w / 2 for i in x], ceiling, w, color="#BBBBBB",
                edgecolor="none", label="Coder's own test–retest κ (repeatability benchmark)")
    b2 = ax.bar([i + w / 2 for i in x], model, w, color="#0072B2",
                edgecolor="none", label="Model vs human κ")
    for bars in (b1, b2):
        for b in bars:
            ax.annotate(f"{b.get_height():.3f}",
                        (b.get_x() + b.get_width() / 2, b.get_height()),
                        textcoords="offset points", xytext=(0, 3),
                        ha="center", fontsize=8)
    for i, (_, c, m) in enumerate(data):
        ax.annotate(f"ratio {m / c:.2f}", (i, max(c, m)),
                    textcoords="offset points", xytext=(0, 19), ha="center",
                    fontsize=8, fontweight="bold",
                    color="#009E73" if m / c > 0.9 else "#D55E00")

    ax.axhline(0.61, color="#888888", ls="--", lw=0.9)
    ax.text(len(data) - 0.45, 0.625, "0.61 acceptability threshold",
            fontsize=7.5, color="#666666", ha="right")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 1.0)
    ax.set_ylabel("Cohen's κ")
    ax.grid(axis="x", visible=False)
    ax.set_title("Transferability varies sharply by variable\n"
                 "Occupancy and category transfer more reliably than ownership "
                 "and condition (n = 308)", loc="left", pad=16)
    ax.legend(loc="upper right", fontsize=8, frameon=False)
    save(fig, "figure_5_3_model_vs_ceiling",
         "Agreement between the model and the human codes, set against the "
         "coder's own test–retest agreement for the same variable. The benchmark "
         "is how closely the coder reproduced her own codes on re-coding; it "
         "measures self-consistency, not correctness, and is not an upper bound "
         "\u2014 C2 exceeds it. C6 is ordinal and uses linearly weighted kappa.")


# ---------------------------------------------------------------------------
# Figure 5.4 — cultural-marker recognition by street
# ---------------------------------------------------------------------------

def fig_5_4(units) -> None:
    if not PRED_MARK.exists():
        print("  skip 5.4: predictions_markers.csv not found")
        return
    with PRED_MARK.open(newline="", encoding="utf-8-sig") as fh:
        preds = {r["unit_id"]: r for r in csv.DictReader(fh)
                 if r.get("parse_ok") == "1"}

    rows = []
    for lab, _, q in STREETS:
        us = [u for u in units if u["street"] == lab and u["unit_id"] in preds]
        human = [u for u in us if u["C5"] == "1"]
        hit = [u for u in human
               if preds[u["unit_id"]].get("C5_pred", "").strip() == "1"]
        if human:
            rows.append((lab, q, len(hit) / len(human), len(human), len(us)))
    rows.sort(key=lambda t: t[2])

    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ypos = range(len(rows))
    ax.barh(list(ypos), [r[2] for r in rows],
            color=[QCOL[r[1]] for r in rows], height=0.62, edgecolor="none")
    for i, (lab, q, s, nh, _) in enumerate(rows):
        ax.annotate(f"{s:.2f}   ({nh} units marked by the coder)",
                    (s, i), textcoords="offset points", xytext=(6, 0),
                    va="center", fontsize=8)
    ax.set_yticks(list(ypos))
    ax.set_yticklabels([f"{r[0]}  ({QNAME[r[1]].split()[0]})" for r in rows],
                       fontsize=8.5)
    ax.set_xlim(0, 1.30)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_xlabel("Proportion of the coder's cultural markers that the model also found")
    ax.grid(axis="y", visible=False)
    ax.axvline(1.0, color="#888888", lw=0.8, ls=":")
    ax.set_title("The model does not recognise every community equally\n"
                 "Recall on C5 cultural marker, by street", loc="left", pad=12)
    save(fig, "figure_5_4_c5_recognition",
         "Proportion of cultural markers recorded by the coder that the model "
         "also detected, by street. Recognition is near-complete on five streets "
         "and fails on Oldhill Street, where the coder marked 38% of units. "
         "Where the model misses the marker, the codebook rule that suppresses "
         "gentrification markers on community retail never fires.")


# ---------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description="HVCI figures")
    ap.add_argument("--only", help="produce a single figure, e.g. 5.2")
    args = ap.parse_args()

    units = load_units()
    print(f"Loaded {len(units)} coded units.\n")

    jobs = {"4.2": lambda: fig_4_2(),
            "5.1": lambda: fig_5_1(units),
            "5.2": lambda: fig_5_2(units),
            "5.3": lambda: fig_5_3(),
            "5.4": lambda: fig_5_4(units)}

    for key in (["4.2", "5.1", "5.2", "5.3", "5.4"] if not args.only
                else [args.only]):
        if key not in jobs:
            sys.exit(f"Unknown figure {key}. Choose from {sorted(jobs)}")
        print(f"Figure {key}")
        jobs[key]()

    print(f"\nOutput: {OUT}")
    print("\nSuggested captions\n" + "-" * 70)
    for name, cap in CAPTIONS:
        print(f"\n{name}\n  {cap}")
    print("\nStill to make by hand:")
    print("  Figure 3.1  map of the eight streets (needs geopandas + the GeoPackage)")
    print("  Figure 4.1  workflow diagram (draw in PowerPoint or diagrams.net)")


if __name__ == "__main__":
    main()
