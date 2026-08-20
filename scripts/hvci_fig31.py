#!/usr/bin/env python3
"""Figure 3.1 — location of the eight case high streets within Greater London.

Style matches hvci_figures.py: Okabe-Ito quadrant palette, DejaVu Sans, 300 dpi,
PNG + PDF.  Written 2026-08-19 to fill the one figure hvci_figures.py never
produced (it needs the GeoPackage and geopandas).
"""
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import geopandas as gpd

GPKG = "/mnt/user-data/uploads/whole project/_repo_london-highstreet-shopfronts/boundaries/GLA_high_street_boundaries_cleaned_dissolved.gpkg"
MASTER = "/mnt/user-data/uploads/whole project/highstreet_MASTER_618.csv"
OUT = Path(".")

QCOL = {"Q1": "#0072B2", "Q2": "#D55E00", "Q3": "#009E73", "Q4": "#CC79A7"}
QNAME = {"Q1": "Q1 both above reference", "Q2": "Q2 residential only",
         "Q3": "Q3 retail only", "Q4": "Q4 neither above reference"}

# hid -> (short label, quadrant, label offset in metres, ha, va)
CASES = {
    367: ("Oldhill Street",  "Q1", (-9000,  4200), "right", "bottom"),
    390: ("Hatch Lane",      "Q1", ( 3200,  3200), "left",  "bottom"),
    357: ("Ladbroke Grove",  "Q2", (-9500,  2600), "right", "bottom"),
    191: ("Commercial Road", "Q2", ( 3200,  2600), "left",  "bottom"),
    365: ("Bounces Road",    "Q3", (-3000,  4200), "right", "bottom"),
    466: ("Francis Road",    "Q3", ( 3400,   700), "left",  "center"),
    80:  ("Camberwell Road", "Q4", ( 3400, -2600), "left",  "top"),
    41:  ("Beulah Road",     "Q4", (  600, -4200), "center","top"),
}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.titlesize": 10.5, "axes.labelsize": 9.5,
    "figure.dpi": 110, "savefig.dpi": 300, "savefig.bbox": "tight",
})

g = gpd.read_file(GPKG)
quad = {int(r["hid"]): r["quadrant"] for r in csv.DictReader(open(MASTER, encoding="utf-8-sig")) if r["quadrant"]}

fig, ax = plt.subplots(figsize=(7.4, 6.0))

# all 618 high streets as context
g.plot(ax=ax, facecolor="#d9d9d9", edgecolor="none", linewidth=0)

# the eight cases
for hid, (label, q, (dx, dy), ha, va) in CASES.items():
    sub = g[g["highstreet_id"] == hid]
    assert len(sub) == 1, (hid, len(sub))
    assert quad.get(hid, "").startswith(q), (hid, quad.get(hid), q)
    c = QCOL[q]
    sub.plot(ax=ax, facecolor=c, edgecolor=c, linewidth=0.8)
    pt = sub.geometry.iloc[0].representative_point()
    # marker: 2px surface ring so it reads against the grey field
    ax.plot(pt.x, pt.y, "o", ms=7.5, mfc=c, mec="white", mew=1.4, zorder=5)
    tx, ty = pt.x + dx, pt.y + dy
    ax.annotate(
        label, xy=(pt.x, pt.y), xytext=(tx, ty),
        ha=ha, va=va, fontsize=8.4, color="#1a1a1a", zorder=6,
        arrowprops=dict(arrowstyle="-", color="#8c8c8c", linewidth=0.7,
                        shrinkA=0, shrinkB=5),
        bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="none", alpha=0.85),
    )

ax.set_aspect("equal")
ax.set_axis_off()
ax.margins(0.06)

handles = [Line2D([], [], marker="o", linestyle="none", ms=7.5,
                  mfc=QCOL[q], mec="white", mew=1.2, label=QNAME[q])
           for q in ("Q1", "Q2", "Q3", "Q4")]
handles.append(Line2D([], [], marker="s", linestyle="none", ms=7.5,
                      mfc="#d9d9d9", mec="none",
                      label="Other GLA high streets (n = 610)"))
ax.legend(handles=handles, loc="upper left", frameon=False,
          fontsize=8.2, handletextpad=0.6, borderaxespad=0.0,
          labelspacing=0.55)

ax.set_title("The eight case high streets within Greater London", loc="left",
             pad=8, fontsize=10.5)
ax.text(0.0, -0.015,
        "618 GLA high street boundaries; the eight cases are coloured by Stage 1 change type.\n"
        "Boundaries are enlarged by their marker — a high street covers 4–32 ha. British National Grid (EPSG:27700).",
        transform=ax.transAxes, fontsize=7.8, color="#4d4d4d", va="top")

# scale bar: 10 km
x0, y0 = ax.get_xlim()[0], ax.get_ylim()[0]
xs = x0 + (ax.get_xlim()[1] - x0) * 0.72
ys = y0 + (ax.get_ylim()[1] - y0) * 0.045
ax.plot([xs, xs + 10000], [ys, ys], color="#4d4d4d", linewidth=1.6, solid_capstyle="butt")
ax.text(xs + 5000, ys + 900, "10 km", ha="center", va="bottom", fontsize=7.6, color="#4d4d4d")

for ext in ("png", "pdf"):
    fig.savefig(OUT / f"figure_3_1_case_high_streets.{ext}")
print("wrote figure_3_1_case_high_streets.png / .pdf")
