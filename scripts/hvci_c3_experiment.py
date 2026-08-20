#!/usr/bin/env python3
"""
HVCI C3 evidence-rule experiment
================================

C3 asks whether a business trades from one site, belongs to a national chain,
or belongs to a regional chain, franchise or symbol group. A single frontal
photograph cannot show how many sites a business has. The codebook nonetheless
requires photos-only coding, so that the manual codes and an image-only
classifier rest on the same information.

Against the human codes the model reached kappa 0.488 on C3, and on the
regional/franchise grade specifically it scored F1 0.06, calling 18 of 19 such
units independent. This script asks whether that is the evidence rule biting or
the category itself being ill-defined.

Three conditions, scored on the same units:

  core      C3 asked alongside C1, C2 and C6, photos-only (the original run)
  c3_plain  C3 asked on its own, photos-only          <- controls for isolation
  c3_open   C3 asked on its own, brand knowledge permitted

core against c3_plain isolates asking one thing at a time.
c3_plain against c3_open isolates the evidence rule, which is the question.

Usage
-----
    python hvci_c3_experiment.py
"""

from __future__ import annotations

import csv
import re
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
REPORT = OUT_DIR / "c3_experiment_report.md"

CONDITIONS = [
    ("core", OUT_DIR / "predictions.csv",
     "with C1, C2, C6; photos-only"),
    ("c3_plain", OUT_DIR / "predictions_c3_plain.csv",
     "alone; photos-only"),
    ("c3_open", OUT_DIR / "predictions_c3_open.csv",
     "alone; brand knowledge permitted"),
]

HUMAN_CEILING = 0.672
GRADES = ["1", "2", "3", "9"]
GRADE_NAME = {"1": "independent", "2": "national chain",
              "3": "regional/franchise", "9": "unclear"}
COLLAPSE = {"1": "independent", "2": "multi-site", "3": "multi-site",
            "9": "unclear"}


def kappa(pairs):
    n = len(pairs)
    if not n:
        return None
    po = sum(1 for a, b in pairs if a == b) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return None if abs(1 - pe) < 1e-12 else (po - pe) / (1 - pe)


def stats_for(pairs, labels):
    out = {}
    for g in labels:
        tp = sum(1 for a, b in pairs if a == g and b == g)
        fp = sum(1 for a, b in pairs if a != g and b == g)
        fn = sum(1 for a, b in pairs if a == g and b != g)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        out[g] = {"support": tp + fn, "predicted": tp + fp,
                  "precision": prec, "recall": rec, "f1": f1}
    return out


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
        v = row[idx["C3_ownership"]] if "C3_ownership" in idx else None
        out[uid] = {"C3": str(v).strip().split()[0] if v else "",
                    "addr": (str(row[idx["address_visible"]]).strip()
                             if "address_visible" in idx
                             and row[idx["address_visible"]] else "")}
    return out


def load_preds(path):
    if not path.exists():
        return None
    with path.open(newline="", encoding="utf-8-sig") as fh:
        return {r["unit_id"]: {"C3": r.get("C3_pred", "").strip(),
                               "why": r.get("model_reasoning", "")}
                for r in csv.DictReader(fh) if r.get("parse_ok") == "1"}


def main() -> None:
    truth = load_truth()
    loaded = []
    for name, path, desc in CONDITIONS:
        p = load_preds(path)
        if p is None:
            print(f"  (skipping {name}: {path.name} not found)")
            continue
        loaded.append((name, desc, p))
    if not loaded:
        sys.exit("No prediction files found.")

    common = set(truth)
    for _, _, p in loaded:
        common &= set(p)
    units = sorted(u for u in common if truth[u]["C3"] in GRADES)
    if not units:
        sys.exit("No common units.")

    L = ["# HVCI C3 evidence-rule experiment\n",
         f"- Units scored in every condition: **{len(units)}**",
         f"- Human intra-rater kappa for C3: **{HUMAN_CEILING}** (the ceiling)",
         "- The question is whether lifting the photos-only rule rescues C3. "
         "If it does, the problem is the evidence the codebook allows. If it "
         "does not, the problem is the category.\n",
         "## Headline\n",
         "| Condition | Rule | Agreement | kappa | % of ceiling "
         "| Collapsed kappa | 'regional/franchise' recall | F1 |",
         "|---|---|---:|---:|---:|---:|---:|---:|"]

    results = {}
    for name, desc, preds in loaded:
        pairs = [(truth[u]["C3"], preds[u]["C3"]) for u in units
                 if preds[u]["C3"] in GRADES]
        if not pairs:
            continue
        k = kappa(pairs)
        st = stats_for(pairs, GRADES)
        acc = sum(1 for a, b in pairs if a == b) / len(pairs)
        coll = [(COLLAPSE[a], COLLAPSE[b]) for a, b in pairs]
        ck = kappa(coll)
        results[name] = (pairs, k, st, acc, ck)
        L.append(f"| `{name}` | {desc} | {acc:.1%} | **{k:.3f}** | "
                 f"{k / HUMAN_CEILING:.0%} | {ck:.3f} | "
                 f"{st['3']['recall']:.2f} | {st['3']['f1']:.2f} |")
    L.append("")

    # ---- distribution ----------------------------------------------------
    L.append("## Distribution\n")
    L.append("| Grade | Human | " + " | ".join(f"`{n}`" for n, _, _ in loaded) + " |")
    L.append("|---|---:" + "|---:" * len(loaded) + "|")
    for g in GRADES:
        h = sum(1 for u in units if truth[u]["C3"] == g)
        cells = [str(sum(1 for u in units if p[u]["C3"] == g))
                 for _, _, p in loaded]
        L.append(f"| {g} {GRADE_NAME[g]} | {h} | " + " | ".join(cells) + " |")
    L.append("")

    # ---- confusion matrices ---------------------------------------------
    for name, _, _ in loaded:
        if name not in results:
            continue
        pairs, k, st, _, _ = results[name]
        L.append(f"## `{name}` confusion matrix\n")
        L.append("| human \\ model | " + " | ".join(GRADES) + " | total |")
        L.append("|---" * (len(GRADES) + 2) + "|")
        for a in GRADES:
            row = [sum(1 for x, y in pairs if x == a and y == b) for b in GRADES]
            if not sum(row):
                continue
            cells = [f"**{v}**" if GRADES[i] == a and v else (str(v) if v else ".")
                     for i, v in enumerate(row)]
            L.append(f"| **{a} {GRADE_NAME[a]}** | " + " | ".join(cells)
                     + f" | {sum(row)} |")
        L.append("")
        L.append("| Grade | Human n | Model n | Precision | Recall | F1 |")
        L.append("|---|---:|---:|---:|---:|---:|")
        for g in GRADES:
            s = st[g]
            if not s["support"] and not s["predicted"]:
                continue
            L.append(f"| {g} {GRADE_NAME[g]} | {s['support']} | {s['predicted']} "
                     f"| {s['precision']:.2f} | {s['recall']:.2f} | {s['f1']:.2f} |")
        L.append("")

    # ---- did the open condition actually use brand knowledge? -----------
    if "c3_open" in results:
        preds = dict(loaded[[n for n, _, _ in loaded].index("c3_open")][2])
        named = [u for u in units
                 if re.search(r"\brecognis|\bknown\b|\bnational chain\b|"
                              r"\bfranchise\b|\bsymbol group\b",
                              preds[u]["why"], re.I)]
        L.append("## Did the open condition draw on brand knowledge?\n")
        L.append(f"- Reasoning mentions recognition or a chain/franchise "
                 f"judgement in **{len(named)} of {len(units)}** units "
                 f"({len(named) / len(units):.0%}).\n")
        wrong3 = [u for u in units if truth[u]["C3"] == "3"
                  and preds[u]["C3"] != "3"]
        if wrong3:
            L.append("Units the coder graded regional/franchise that the open "
                     "condition still missed:\n")
            L.append("| Unit | Address | Model | Reasoning |")
            L.append("|---|---|---|---|")
            for u in wrong3[:20]:
                L.append(f"| {u} | {truth[u]['addr'] or '-'} | "
                         f"{preds[u]['C3']} | "
                         f"{preds[u]['why'].replace('|', '/')[:110]} |")
            L.append("")

    # ---- reading ---------------------------------------------------------
    L.append("## Reading\n")
    if "core" in results and "c3_plain" in results:
        L.append(f"- Asking C3 on its own moved kappa by "
                 f"**{results['c3_plain'][1] - results['core'][1]:+.3f}**.")
    if "c3_plain" in results and "c3_open" in results:
        d = results["c3_open"][1] - results["c3_plain"][1]
        r0 = results["c3_plain"][2]["3"]["recall"]
        r1 = results["c3_open"][2]["3"]["recall"]
        L.append(f"- Permitting brand knowledge moved kappa by **{d:+.3f}** and "
                 f"recall on the regional/franchise grade from {r0:.2f} to "
                 f"{r1:.2f}.")
        L.append("")
        if d >= 0.15:
            L.append("  The photos-only rule is what was binding. C3 is "
                     "answerable, but not from a photograph, and the codebook "
                     "asks for it from a photograph.")
        elif d >= 0.05:
            L.append("  Brand knowledge helps but does not close the gap. The "
                     "evidence rule is part of the problem and the category "
                     "definition is the rest.")
        else:
            L.append("  Lifting the evidence rule changes little. The "
                     "independent/regional boundary is not recoverable even "
                     "with brand knowledge, which points at the category rather "
                     "than at the constraint.")
    L.append("")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(L), encoding="utf-8")

    print(f"\nScored {len(units)} units in every condition.\n")
    print(f"{'condition':<12}{'agree':>9}{'kappa':>9}{'ceiling%':>10}"
          f"{'collapsed':>11}{'reg/fran recall':>17}")
    print("-" * 68)
    for name, _, _ in loaded:
        if name not in results:
            continue
        pairs, k, st, acc, ck = results[name]
        print(f"{name:<12}{acc:>8.1%}{k:>9.3f}{k / HUMAN_CEILING:>9.0%}"
              f"{ck:>11.3f}{st['3']['recall']:>17.2f}")
    print(f"\nReport: {REPORT}")


if __name__ == "__main__":
    main()
