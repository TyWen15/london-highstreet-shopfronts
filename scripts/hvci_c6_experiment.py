#!/usr/bin/env python3
"""
HVCI C6 anchoring experiment
============================

Revision R1 stabilised the C6 scale for the human coder by replacing adjectival
grades with a countable-defect rule, lifting her own test-retest agreement
substantially. Applied to a model, the same verbal rule left the middle grade
almost unused: the model called most "fair" frontages "good". This script tests
whether the missing ingredient is verbal or visual.

C6 is an ordinal scale, so linearly weighted kappa is the primary statistic
throughout; unweighted values are reported alongside for continuity with
earlier drafts.

Three conditions, all scored on the same units, with the six anchor units held
out of every condition:

  core         C6 asked alongside C1, C2 and C3 (the original run)
  c6_plain     C6 asked on its own, same rule, no examples
  c6_anchored  C6 asked on its own, same rule, six worked examples

core against c6_plain isolates the effect of asking one thing at a time.
c6_plain against c6_anchored isolates the effect of the examples.

Usage
-----
    python hvci_c6_experiment.py
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

try:
    import openpyxl
except ImportError:
    sys.exit("Missing dependency: openpyxl.  Run:  pip install openpyxl")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent          # repository root
WORKBOOK = ROOT / "coding" / "HVCI_shopfront_coding_sheet_v4_EN.xlsx"
OUT_DIR = ROOT / "model"
ANCHOR_FILE = OUT_DIR / "c6_anchors.json"
REPORT = OUT_DIR / "c6_experiment_report.md"

CONDITIONS = [
    ("core", OUT_DIR / "predictions.csv",
     "C6 asked alongside C1, C2, C3"),
    ("c6_plain", OUT_DIR / "predictions_c6_plain.csv",
     "C6 alone, same rule, no examples"),
    ("c6_anchored", OUT_DIR / "predictions_c6_anchored.csv",
     "C6 alone, same rule, six worked examples"),
]

# C6 is ordinal: the primary statistic is linearly weighted kappa, and the
# benchmark is the coder's own weighted test-retest value. Unweighted figures
# are kept alongside because earlier drafts reported them.
CODER_TEST_RETEST_W = 0.823
CODER_TEST_RETEST_U = 0.794
GRADES = ["1", "2", "3"]
GRADE_NAME = {"1": "good", "2": "fair", "3": "poor"}


def kappa(pairs):
    n = len(pairs)
    if not n:
        return None
    po = sum(1 for a, b in pairs if a == b) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return None if abs(1 - pe) < 1e-12 else (po - pe) / (1 - pe)


def per_class(pairs):
    out = {}
    for g in GRADES:
        tp = sum(1 for a, b in pairs if a == g and b == g)
        fp = sum(1 for a, b in pairs if a != g and b == g)
        fn = sum(1 for a, b in pairs if a == g and b != g)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        out[g] = {"support": tp + fn, "predicted": tp + fp,
                  "precision": prec, "recall": rec, "f1": f1}
    return out


def weighted_kappa(pairs):
    """Linearly weighted kappa on the three-point ordinal C6 scale."""
    n = len(pairs)
    if not n:
        return None
    ix = {c: i for i, c in enumerate(GRADES)}
    w = lambda a, b: 1 - abs(ix[a] - ix[b]) / (len(GRADES) - 1)
    po = sum(w(a, b) for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(w(x, y) * ca[x] * cb[y] for x in GRADES for y in GRADES) / (n * n)
    return None if abs(1 - pe) < 1e-12 else (po - pe) / (1 - pe)


def macro_f1(pairs):
    st = per_class(pairs)
    used = [s["f1"] for s in st.values() if s["support"] > 0]
    return sum(used) / len(used) if used else None


def load_truth():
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
        v = row[idx["C6_condition"]] if "C6_condition" in idx else None
        out[uid] = str(v).strip().split()[0] if v else ""
    return out


def load_preds(path):
    if not path.exists():
        return None
    with path.open(newline="", encoding="utf-8-sig") as fh:
        return {r["unit_id"]: r.get("C6_pred", "").strip()
                for r in csv.DictReader(fh) if r.get("parse_ok") == "1"}


def main() -> None:
    truth = load_truth()
    anchors = set()
    if ANCHOR_FILE.exists():
        anchors = {a["unit_id"] for a in
                   json.loads(ANCHOR_FILE.read_text(encoding="utf-8"))["anchors"]}

    loaded = []
    for name, path, desc in CONDITIONS:
        p = load_preds(path)
        if p is None:
            print(f"  (skipping {name}: {path.name} not found)")
            continue
        loaded.append((name, desc, p))
    if not loaded:
        sys.exit("No prediction files found.")

    # score every condition on exactly the same units
    common = set(truth)
    for _, _, p in loaded:
        common &= set(p)
    common -= anchors
    common = {u for u in common if truth[u] in GRADES}
    units = sorted(common)
    if not units:
        sys.exit("No common units to compare.")

    L = ["# HVCI C6 anchoring experiment\n",
         f"- Units scored in every condition: **{len(units)}**",
         f"- Six anchor units held out of all conditions: "
         f"{', '.join(sorted(anchors)) if anchors else 'none'}",
         f"- C6 is ordinal: the primary statistic is **linearly weighted kappa**.",
         f"- Coder's own test-retest value: weighted **{CODER_TEST_RETEST_W}**, "
         f"unweighted {CODER_TEST_RETEST_U}. This is a repeatability benchmark, "
         f"not a ceiling.",
         "- Unit set: the 302 units common to all three conditions, with the six "
         "anchor units held out. The headline four-variable table in the results "
         "chapter uses all 308 units and therefore reports a slightly different "
         "C6 figure; both are correct for their own unit set.\n",
         "## Headline\n",
         "| Condition | What changed | Agreement | unweighted kappa | ratio "
         "| weighted kappa | Macro-F1 | 'fair' recall | 'fair' predicted |",
         "|---|---|---:|---:|---:|---:|---:|---:|---:|"]

    n_fair_human = sum(1 for u in units if truth[u] == "2")
    results = {}
    for name, desc, preds in loaded:
        pairs = [(truth[u], preds[u]) for u in units if preds[u] in GRADES]
        if not pairs:
            continue
        k = kappa(pairs)
        st = per_class(pairs)
        acc = sum(1 for a, b in pairs if a == b) / len(pairs)
        results[name] = (pairs, k, st, acc)
        kw = weighted_kappa(pairs)
        L.append(f"| `{name}` | {desc} | {acc:.1%} | {k:.3f} | "
                 f"{kw / CODER_TEST_RETEST_W:.2f} | **{kw:.3f}** | "
                 f"{macro_f1(pairs):.3f} | "
                 f"{st['2']['recall']:.2f} | {st['2']['predicted']} |")
    L.append("")
    L.append(f"The coder graded {n_fair_human} of {len(units)} units 'fair'. "
             f"The column on the right is how many the model placed there.\n")

    # ---- distributions ---------------------------------------------------
    L.append("## Grade distribution\n")
    L.append("| Grade | Human | " + " | ".join(f"`{n}`" for n, _, _ in loaded) + " |")
    L.append("|---|---:" + "|---:" * len(loaded) + "|")
    for g in GRADES:
        h = sum(1 for u in units if truth[u] == g)
        cells = []
        for name, _, preds in loaded:
            c = sum(1 for u in units if preds.get(u) == g)
            cells.append(f"{c} ({c / len(units):.0%})")
        L.append(f"| {g} {GRADE_NAME[g]} | {h} ({h / len(units):.0%}) | "
                 + " | ".join(cells) + " |")
    L.append("")

    # ---- confusion matrices ---------------------------------------------
    for name, _, _ in loaded:
        if name not in results:
            continue
        pairs, k, st, _ = results[name]
        L.append(f"## `{name}` confusion matrix\n")
        L.append("| human \\ model | 1 good | 2 fair | 3 poor | total |")
        L.append("|---|---:|---:|---:|---:|")
        for a in GRADES:
            row = [sum(1 for x, y in pairs if x == a and y == b) for b in GRADES]
            cells = [f"**{v}**" if a == GRADES[i] and v else (str(v) if v else ".")
                     for i, v in enumerate(row)]
            L.append(f"| **{a} {GRADE_NAME[a]}** | " + " | ".join(cells)
                     + f" | {sum(row)} |")
        L.append("")
        L.append("| Grade | Human n | Model n | Precision | Recall | F1 |")
        L.append("|---|---:|---:|---:|---:|---:|")
        for g in GRADES:
            s = st[g]
            L.append(f"| {g} {GRADE_NAME[g]} | {s['support']} | {s['predicted']} "
                     f"| {s['precision']:.2f} | {s['recall']:.2f} | {s['f1']:.2f} |")
        L.append("")

    # ---- interpretation --------------------------------------------------
    L.append("## Reading\n")
    wk = {n: weighted_kappa(results[n][0]) for n in results}
    if "core" in results and "c6_plain" in results:
        d = wk["c6_plain"] - wk["core"]
        L.append(f"- Asking C6 on its own rather than alongside three other "
                 f"variables moved kappa by **{d:+.3f}**. That is the cost, or "
                 f"otherwise, of bundling the questions.")
    if "c6_plain" in results and "c6_anchored" in results:
        d = wk["c6_anchored"] - wk["c6_plain"]
        rp = results["c6_plain"][2]["2"]["recall"]
        ra = results["c6_anchored"][2]["2"]["recall"]
        L.append(f"- Adding six worked examples moved kappa by **{d:+.3f}** and "
                 f"recall on the middle grade from {rp:.2f} to {ra:.2f}.")
        L.append("")
        if d >= 0.15:
            L.append("  The scale is transferable; it was the verbal anchors "
                     "that were doing too little work. What revision R1 achieved "
                     "for the coder with words, examples achieve for the model.")
        elif d >= 0.05:
            L.append("  Examples help but do not close the gap. The good/fair "
                     "boundary is partly, not wholly, a matter of calibration.")
        else:
            L.append("  Examples do not rescue the scale. The good/fair "
                     "distinction resists transfer even when demonstrated, which "
                     "points to the judgement itself rather than to how the rule "
                     "was expressed.")
    L.append("")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(L), encoding="utf-8")

    print(f"\nScored {len(units)} units in every condition "
          f"({len(anchors)} anchors held out).\n")
    print(f"{'condition':<14}{'agree':>9}{'unweighted':>12}{'weighted':>10}"
          f"{'ratio':>7}{'fair recall':>13}{'fair pred':>11}")
    print("-" * 78)
    for name, _, _ in loaded:
        if name not in results:
            continue
        pairs, k, st, acc = results[name]
        kw = weighted_kappa(pairs)
        print(f"{name:<14}{acc:>8.1%}{k:>12.3f}{kw:>10.3f}"
              f"{kw / CODER_TEST_RETEST_W:>7.2f}"
              f"{st['2']['recall']:>13.2f}{st['2']['predicted']:>11}")
    print(f"\nHuman 'fair' count: {n_fair_human} of {len(units)}")
    print(f"\nReport: {REPORT}")


if __name__ == "__main__":
    main()
