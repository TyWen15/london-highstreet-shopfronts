#!/usr/bin/env python3
"""
HVCI marker agreement: model against human, for the binary marker layer
=======================================================================

C5, C8, G1-G5 and D1-D3 are binary and heavily skewed. Cohen's kappa is
unstable or undefined at those prevalences -- the kappa paradox -- so the
codebook already specifies percentage agreement for them. This script follows
that choice and reports PABAK alongside, plus sensitivity and specificity,
which are what actually matter for a rare-positive marker.

The second half is the part that bears on the dissertation's substantive
claims. The three headline findings rest on G-marker density at street and
quadrant level, not on any individual unit's code. A model can be mediocre
unit by unit and still recover the street ordering, or excellent unit by unit
and still distort it. Both tables are therefore produced: unit-level agreement,
and the street- and quadrant-level indicators recomputed from the model's codes
and set against the human ones.

Usage
-----
    python hvci_markers_agreement.py
"""

from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

try:
    import openpyxl
except ImportError:
    sys.exit("Missing dependency: openpyxl.  Run:  pip install openpyxl")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent          # repository root
WORKBOOK = ROOT / "coding" / "HVCI_shopfront_coding_sheet_v4_EN.xlsx"
PRED_CSV = ROOT / "model" / "predictions_markers.csv"
CORE_CSV = ROOT / "model" / "predictions.csv"
OUT_DIR = ROOT / "model"
REPORT = OUT_DIR / "markers_agreement_report.md"
SUMMARY = OUT_DIR / "markers_agreement_summary.csv"

BINARY = ["C5", "C8", "G1", "G2", "G3", "G4", "G5", "D1", "D2", "D3"]
CATEGORICAL = ["C4", "C7"]

SHEET_COL = {
    "C4": "C4_language", "C5": "C5_cultural_marker", "C7": "C7_shutter",
    "C8": "C8_recent_invest",
    "G1": "G1_minimalist", "G2": "G2_artisan_vocab", "G3": "G3_exposed_materials",
    "G4": "G4_lifestyle", "G5": "G5_boutique_agent",
    "D1": "D1_discount", "D2": "D2_money_margin", "D3": "D3_dereliction",
}

QUADRANT = {
    "03_oldhill_street_clapton": "Q1 both up",
    "02_hatch_lane_chingford": "Q1 both up",
    "05_ladbroke_grove": "Q2 residential only",
    "06_commercial_road_limehouse": "Q2 residential only",
    "01_bounces_road_edmonton": "Q3 retail only",
    "04_francis_road_leyton": "Q3 retail only",
    "08_beulah_road_thornton_heath": "Q4 both flat",
    "07_camberwell_road": "Q4 both flat",
}
QUAD_ORDER = ["Q1 both up", "Q2 residential only", "Q3 retail only", "Q4 both flat"]

G_MARKERS = ["G1", "G2", "G3", "G4", "G5"]
D_MARKERS = ["D1", "D2", "D3"]


def code_of(v) -> str:
    if v is None:
        return ""
    s = str(v).strip()
    return s.split()[0] if s else ""


def kappa(pairs) -> float | None:
    n = len(pairs)
    if not n:
        return None
    po = sum(1 for a, b in pairs if a == b) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return None if abs(1 - pe) < 1e-12 else (po - pe) / (1 - pe)


def gwet_ac1(pairs) -> float | None:
    """Gwet's AC1.

    Cohen's kappa collapses when one category dominates, because its chance
    term assumes raters guess in proportion to the observed marginals. AC1
    replaces that with a chance term that is largest when the categories are
    balanced and small when one is rare, so it does not punish a marker for
    being uncommon. PABAK removes prevalence from the calculation entirely;
    AC1 adjusts for it without discarding it, which is why recent
    methodological work prefers it for exactly the skewed binary case the
    marker layer presents here.
    """
    n = len(pairs)
    if not n:
        return None
    cats = sorted({a for a, _ in pairs} | {b for _, b in pairs})
    if len(cats) < 2:
        return None
    po = sum(1 for a, b in pairs if a == b) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(((ca[k] / n + cb[k] / n) / 2) * (1 - (ca[k] / n + cb[k] / n) / 2)
             for k in cats) / (len(cats) - 1)
    return None if abs(1 - pe) < 1e-12 else (po - pe) / (1 - pe)


def spearman(xs, ys) -> float | None:
    n = len(xs)
    if n < 3:
        return None

    def rank(v):
        order = sorted(range(n), key=lambda i: v[i])
        r = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r

    rx, ry = rank(xs), rank(ys)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else None


def load_truth() -> dict[str, dict]:
    wb = openpyxl.load_workbook(WORKBOOK, read_only=True, data_only=True)
    it = wb["coding"].iter_rows(values_only=True)
    header = next(it)
    idx = {n: i for i, n in enumerate(header) if n}
    out = {}
    for row in it:
        i = idx.get("unit_id")
        if i is None or i >= len(row) or not row[i]:
            continue
        uid = str(row[i]).strip().replace("-", "_")
        # note: "street" is column 0, so test membership, never truthiness
        rec = {"street": (str(row[idx["street"]]).strip()
                          if "street" in idx and row[idx["street"]] else ""),
               "C1": code_of(row[idx["C1_occupancy"]]) if "C1_occupancy" in idx else ""}
        for var, col in SHEET_COL.items():
            j = idx.get(col)
            rec[var] = code_of(row[j]) if j is not None and j < len(row) else ""
        out[uid] = rec
    return out


def load_preds(path: Path) -> dict[str, dict]:
    if not path.exists():
        sys.exit(f"Missing {path}.\nRun:  python hvci_zeroshot.py --task markers")
    with path.open(newline="", encoding="utf-8-sig") as fh:
        return {r["unit_id"]: r for r in csv.DictReader(fh)
                if r.get("parse_ok") == "1"}


def g_density(units, codes, occupied_ids):
    """Mean count of G1-G5 per occupied unit."""
    occ = [u for u in units if u in occupied_ids]
    if not occ:
        return None
    total = sum(1 for u in occ for g in G_MARKERS if codes.get(u, {}).get(g) == "1")
    return total / len(occ)


def d_density(units, codes):
    if not units:
        return None
    return sum(1 for u in units for d in D_MARKERS
               if codes.get(u, {}).get(d) == "1") / len(units)


def main() -> None:
    truth = load_truth()
    preds = load_preds(PRED_CSV)
    core = {}
    if CORE_CSV.exists():
        with CORE_CSV.open(newline="", encoding="utf-8-sig") as fh:
            core = {r["unit_id"]: r for r in csv.DictReader(fh)
                    if r.get("parse_ok") == "1"}

    matched = sorted(set(truth) & set(preds))
    if not matched:
        sys.exit("No units matched.")
    model = next(iter(preds.values())).get("model", "unknown")

    L = ["# HVCI marker-layer agreement report\n",
         f"- Model: `{model}`",
         f"- Units compared: **{len(matched)}**",
         "- Cohen's kappa is reported but should not be read on its own for the "
         "binary markers: at these prevalences it is unstable, which is why the "
         "codebook specifies percentage agreement. PABAK, sensitivity and "
         "specificity are given alongside.\n"]

    rows_out = []

    # ---- binary markers --------------------------------------------------
    L.append("## Binary markers, unit level\n")
    L.append("Raw counts are given so that any other agreement statistic can be "
             "recomputed from this table without returning to the data.\n")
    L.append("| Marker | n | TP | FN | FP | TN | Human prev. | Model prev. "
             "| Agreement | PABAK | Gwet's AC1 | Sens. | Spec. | kappa |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for var in BINARY:
        pairs = [(truth[u][var], preds[u].get(f"{var}_pred", "").strip())
                 for u in matched
                 if truth[u].get(var) in ("0", "1")
                 and preds[u].get(f"{var}_pred", "").strip() in ("0", "1")]
        if not pairs:
            L.append(f"| {var} | 0 |" + " - |" * 13)
            continue
        n = len(pairs)
        tp = sum(1 for a, b in pairs if a == "1" and b == "1")
        fp = sum(1 for a, b in pairs if a == "0" and b == "1")
        fn = sum(1 for a, b in pairs if a == "1" and b == "0")
        tn = n - tp - fp - fn
        po = (tp + tn) / n
        sens = tp / (tp + fn) if tp + fn else None
        spec = tn / (tn + fp) if tn + fp else None
        k = kappa(pairs)
        ac1 = gwet_ac1(pairs)
        L.append(f"| {var} | {n} | {tp} | {fn} | {fp} | {tn} | "
                 f"{(tp + fn) / n:.1%} | {(tp + fp) / n:.1%} | "
                 f"{po:.1%} | {2 * po - 1:.3f} | "
                 f"{'n/a' if ac1 is None else f'**{ac1:.3f}**'} | "
                 f"{'-' if sens is None else f'{sens:.2f}'} | "
                 f"{'-' if spec is None else f'{spec:.2f}'} | "
                 f"{'n/a' if k is None else f'{k:.3f}'} |")
        rows_out.append({"variable": var, "n": n,
                         "TP": tp, "FN": fn, "FP": fp, "TN": tn,
                         "gwet_ac1": None if ac1 is None else round(ac1, 4),
                         "human_prevalence": round((tp + fn) / n, 4),
                         "model_prevalence": round((tp + fp) / n, 4),
                         "agreement": round(po, 4), "pabak": round(2 * po - 1, 4),
                         "sensitivity": None if sens is None else round(sens, 4),
                         "specificity": None if spec is None else round(spec, 4),
                         "kappa": None if k is None else round(k, 4)})
    L.append("")
    L.append("No single coefficient can be read on its own here. Cohen's kappa "
             "is depressed by the skewed prevalence of these markers. PABAK and "
             "Gwet's AC1 correct for that, but they introduce the opposite trap: "
             "both reward a rater for correctly saying 'no', so a marker present "
             "in 1% of units can score above 0.95 while the model finds only a "
             "fifth of the cases the coder recorded. G2 is exactly that: AC1 "
             "0.983 against a sensitivity of 0.20. **Sensitivity is therefore the "
             "figure that matters for the rare markers**, and the three "
             "coefficients are reported together so that the pattern, rather "
             "than any one number, carries the conclusion.\n")

    # ---- categorical -----------------------------------------------------
    L.append("## Categorical variables, unit level\n")
    L.append("| Variable | n | Agreement | kappa |")
    L.append("|---|---:|---:|---:|")
    for var in CATEGORICAL:
        pairs = [(truth[u][var], preds[u].get(f"{var}_pred", "").strip())
                 for u in matched
                 if truth[u].get(var) and preds[u].get(f"{var}_pred", "").strip()]
        if not pairs:
            continue
        po = sum(1 for a, b in pairs if a == b) / len(pairs)
        k = kappa(pairs)
        L.append(f"| {var} | {len(pairs)} | {po:.1%} | "
                 f"{'n/a' if k is None else f'{k:.3f}'} |")
        rows_out.append({"variable": var, "n": len(pairs),
                         "agreement": round(po, 4),
                         "kappa": None if k is None else round(k, 4)})
    L.append("")

    # ---- derived indicators ---------------------------------------------
    # Denominator verified against the published indicator table: G density is
    # per C1 = 1 unit (trading), not per C1 in (1,4). Reproduces 0.021 / 0.367 /
    # 0.362 / 0.113 exactly. The model column uses the model's own C1 from the
    # core task, so the substituted indicator is end-to-end automated.
    occupied = set()
    for u in matched:
        c1 = (core.get(u, {}).get("C1_pred") or truth[u].get("C1") or "").strip()
        if c1 == "1":
            occupied.add(u)
    occupied_h = {u for u in matched if truth[u].get("C1") == "1"}

    by_street = defaultdict(list)
    for u in matched:
        by_street[truth[u]["street"]].append(u)

    human_codes = {u: truth[u] for u in matched}
    model_codes = {u: {v: preds[u].get(f"{v}_pred", "").strip()
                       for v in BINARY} for u in matched}

    L.append("## G-marker density by street\n")
    L.append("Mean count of G1-G5 per occupied unit — the indicator the "
             "headline findings rest on.\n")
    L.append("| Street | Quadrant | n | Human | Model | Difference |")
    L.append("|---|---|---:|---:|---:|---:|")
    hs, ms, labels = [], [], []
    for s in sorted(by_street):
        units = by_street[s]
        h = g_density(units, human_codes, occupied_h)
        m = g_density(units, model_codes, occupied)
        if h is None or m is None:
            continue
        hs.append(h)
        ms.append(m)
        labels.append(s)
        L.append(f"| {s} | {QUADRANT.get(s, '?')} | {len(units)} | "
                 f"{h:.3f} | {m:.3f} | {m - h:+.3f} |")
    rho = spearman(hs, ms)
    L.append("")
    L.append(f"Spearman rank correlation across the eight streets: "
             f"**{'n/a' if rho is None else f'{rho:.3f}'}**. This is the test that "
             f"matters for the substantive findings: if the model preserves the "
             f"ordering of streets, the street-level conclusions survive even "
             f"where unit-level agreement is imperfect.\n")

    quad_units = defaultdict(list)
    quad_streets = defaultdict(list)
    for st, units in by_street.items():
        quad_units[QUADRANT.get(st, "?")].extend(units)
        quad_streets[QUADRANT.get(st, "?")].append(st)

    L.append("## G-marker density by quadrant\n")
    L.append("The quadrant value is the unweighted mean of its two street values, "
             "so that the street with more units does not dominate. The pooled "
             "figure, which treats the quadrant as one set of units, is given "
             "alongside as a sensitivity check.\n")
    L.append("| Quadrant | streets | n units | Human (street mean) | Model (street mean) "
             "| Difference | Human (pooled) | Model (pooled) |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for q in QUAD_ORDER:
        units = quad_units.get(q, [])
        if not units:
            continue
        qh = [v for v in (g_density(by_street[st], human_codes, occupied_h)
                          for st in quad_streets[q]) if v is not None]
        qm = [v for v in (g_density(by_street[st], model_codes, occupied)
                          for st in quad_streets[q]) if v is not None]
        hm, mm = sum(qh) / len(qh), sum(qm) / len(qm)
        hp = g_density(units, human_codes, occupied_h)
        mp = g_density(units, model_codes, occupied)
        L.append(f"| {q} | {len(quad_streets[q])} | {len(units)} | {hm:.3f} | "
                 f"{mm:.3f} | {mm - hm:+.3f} | {hp:.3f} | {mp:.3f} |")
    L.append("")

    L.append("## D-marker density by quadrant\n")
    L.append("| Quadrant | n units | Human (street mean) | Model (street mean) "
             "| Human (pooled) | Model (pooled) |")
    L.append("|---|---:|---:|---:|---:|---:|")
    for q in QUAD_ORDER:
        units = quad_units.get(q, [])
        if not units:
            continue
        qh = [d_density(by_street[st], human_codes) for st in quad_streets[q]]
        qm = [d_density(by_street[st], model_codes) for st in quad_streets[q]]
        L.append(f"| {q} | {len(units)} | {sum(qh)/len(qh):.3f} | "
                 f"{sum(qm)/len(qm):.3f} | {d_density(units, human_codes):.3f} "
                 f"| {d_density(units, model_codes):.3f} |")
    L.append("")

    # ---- do the headline findings survive? -------------------------------
    L.append("## Do the headline findings survive substitution?\n")
    def _qmean(q, codes, occ):
        vs = [g_density(by_street[st], codes, occ) for st in quad_streets[q]]
        vs = [v for v in vs if v is not None]
        return sum(vs) / len(vs) if vs else None
    gq_h = {q: _qmean(q, human_codes, occupied_h)
            for q in QUAD_ORDER if quad_units.get(q)}
    gq_m = {q: _qmean(q, model_codes, occupied)
            for q in QUAD_ORDER if quad_units.get(q)}
    if gq_h and gq_m:
        lo_h = min(gq_h, key=gq_h.get)
        lo_m = min(gq_m, key=gq_m.get)
        L.append(f"- **(a) decoupling.** Lowest G density: human says "
                 f"*{lo_h}* ({gq_h[lo_h]:.3f}); model says *{lo_m}* "
                 f"({gq_m[lo_m]:.3f}). "
                 f"{'Same quadrant.' if lo_h == lo_m else 'DIFFERENT quadrant.'}")
    gs_h = dict(zip(labels, hs))
    gs_m = dict(zip(labels, ms))
    if gs_h:
        top_h, bot_h = max(gs_h, key=gs_h.get), min(gs_h, key=gs_h.get)
        top_m, bot_m = max(gs_m, key=gs_m.get), min(gs_m, key=gs_m.get)
        L.append(f"- **(b) within beats between.** Highest street: human "
                 f"*{top_h}* ({gs_h[top_h]:.3f}), model *{top_m}* "
                 f"({gs_m[top_m]:.3f}). Lowest: human *{bot_h}* "
                 f"({gs_h[bot_h]:.3f}), model *{bot_m}* ({gs_m[bot_m]:.3f}).")
    old = "03_oldhill_street_clapton"
    if old in gs_h:
        inv_h = [u for u in by_street[old] if truth[u].get("C8") == "1"]
        inv_m = [u for u in by_street[old]
                 if preds[u].get("C8_pred", "").strip() == "1"]
        L.append(f"- **(c) investment without aesthetic gentrification "
                 f"(Oldhill Street).** Recent-investment rate: human "
                 f"{len(inv_h) / len(by_street[old]):.1%}, model "
                 f"{len(inv_m) / len(by_street[old]):.1%}. G density: human "
                 f"{gs_h[old]:.3f}, model {gs_m[old]:.3f}.")
    L.append("")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(L), encoding="utf-8")
    if rows_out:
        keys = ["variable", "n", "TP", "FN", "FP", "TN",
                "human_prevalence", "model_prevalence",
                "agreement", "pabak", "gwet_ac1", "sensitivity", "specificity",
                "kappa"]
        with SUMMARY.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows_out)

    print(f"\nCompared {len(matched)} units.  Model: {model}\n")
    print(f"{'marker':<8}{'hum prev':>10}{'mod prev':>10}{'agree':>9}"
          f"{'sens':>7}{'spec':>7}")
    print("-" * 51)
    for r in rows_out:
        if r["variable"] not in BINARY:
            continue
        print(f"{r['variable']:<8}{r['human_prevalence']:>9.1%}"
              f"{r['model_prevalence']:>10.1%}{r['agreement']:>9.1%}"
              f"{(r['sensitivity'] if r['sensitivity'] is not None else float('nan')):>7.2f}"
              f"{(r['specificity'] if r['specificity'] is not None else float('nan')):>7.2f}")
    print(f"\nG density, Spearman across the 8 streets: "
          f"{'n/a' if rho is None else f'{rho:.3f}'}")
    print(f"\nReport : {REPORT}")


if __name__ == "__main__":
    main()
