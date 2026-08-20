#!/usr/bin/env python3
"""
HVCI agreement analysis: model predictions against human codes
==============================================================

Joins zeroshot/predictions.csv to the human codes in
HVCI_shopfront_coding_sheet_v4_EN.xlsx and reports, per variable:

    n, percentage agreement, Cohen's kappa, PABAK, macro-F1,
    per-class precision/recall/F1, and the full confusion matrix.

Each model coefficient is placed against the coder's own test-retest value for
the same variable, established by the blind re-code. That is a repeatability
benchmark, not a ceiling: it measures self-consistency rather than correctness,
and a model can exceed it. C6 is ordinal and uses linearly weighted kappa.

Unit set: all units with a parsed prediction. The six C6 anchor units are NOT
excluded here -- they are only relevant to the C6 anchoring experiment, which
scores its three conditions on the 302 units common to all of them.

Also reported:
  * a collapsed six-group version of C2, to separate "wrong shop type" from
    "wrong shade of shop type"
  * agreement broken down by the model's own stated confidence, which tests
    whether the model knows when it is unreliable
  * agreement by street

Statistics are implemented directly rather than via scikit-learn, so the script
has no dependency beyond openpyxl.

Usage
-----
    python hvci_agreement.py
    python hvci_agreement.py --exclude-uncodable
"""

from __future__ import annotations

import argparse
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
SHEET = "coding"
PRED_CSV = ROOT / "model" / "predictions.csv"
CORRECTIONS = ROOT / "reliability" / "adjudication" / "corrections.csv"
OUT_DIR = ROOT / "model"
REPORT = OUT_DIR / "agreement_report.md"
SUMMARY_CSV = OUT_DIR / "agreement_summary.csv"

# variable -> (sheet column, prediction column, coder's own test-retest value,
#              measurement level)
# C6 is ordinal, so linearly weighted kappa is the primary statistic for it and
# the benchmark is the coder's weighted figure; the rest are nominal.
VARIABLES = {
    "C1 occupancy": ("C1_occupancy", "C1_pred", 0.810, "nominal"),
    "C2 category": ("C2_category", "C2_pred", 0.691, "nominal"),
    "C3 ownership": ("C3_ownership", "C3_pred", 0.672, "nominal"),
    "C6 condition": ("C6_condition", "C6_pred", 0.823, "ordinal"),
}
C6_ORDER = ["1", "2", "3"]

# "not codable" / "unclear" values, optionally excluded
UNCODABLE = {"C1 occupancy": {"9"}, "C2 category": {"99"},
             "C3 ownership": {"9"}, "C6 condition": set()}

C2_GROUPS = {
    "food & drink": {"03", "04", "05", "06"},
    "convenience & grocery": {"01", "02"},
    "personal & health services": {"07", "08"},
    "professional & financial": {"09", "12"},
    "comparison & second-hand": {"10", "13"},
    "community & other": {"11", "14", "15"},
}
C2_TO_GROUP = {c: g for g, codes in C2_GROUPS.items() for c in codes}


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------

def weighted_kappa(pairs, cats) -> float | None:
    """Linearly weighted Cohen's kappa, for ordinal scales.

    Unweighted kappa treats a good-to-poor disagreement as no worse than a
    good-to-fair one. On a three-point ordinal scale linear weights give
    adjacent disagreements half credit (1 / 0.5 / 0), which is the right
    treatment for C6 and materially changes the figure, because essentially
    all of the disagreement there is between adjacent grades.
    """
    n = len(pairs)
    if not n:
        return None
    k = len(cats)
    ix = {c: i for i, c in enumerate(cats)}
    if any(a not in ix or b not in ix for a, b in pairs):
        return None
    w = lambda a, b: 1 - abs(ix[a] - ix[b]) / (k - 1)
    po = sum(w(a, b) for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(w(x, y) * ca[x] * cb[y] for x in cats for y in cats) / (n * n)
    return None if abs(1 - pe) < 1e-12 else (po - pe) / (1 - pe)


def cohens_kappa(pairs: list[tuple[str, str]]) -> float | None:
    n = len(pairs)
    if n == 0:
        return None
    po = sum(1 for a, b in pairs if a == b) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    if abs(1 - pe) < 1e-12:
        return None                      # undefined: both raters used one class
    return (po - pe) / (1 - pe)


def pabak(pairs: list[tuple[str, str]]) -> float | None:
    if not pairs:
        return None
    po = sum(1 for a, b in pairs if a == b) / len(pairs)
    return 2 * po - 1


def per_class(pairs: list[tuple[str, str]]) -> dict[str, dict]:
    labels = sorted({a for a, _ in pairs} | {b for _, b in pairs})
    out = {}
    for lab in labels:
        tp = sum(1 for a, b in pairs if a == lab and b == lab)
        fp = sum(1 for a, b in pairs if a != lab and b == lab)
        fn = sum(1 for a, b in pairs if a == lab and b != lab)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        out[lab] = {"support": tp + fn, "predicted": tp + fp,
                    "precision": prec, "recall": rec, "f1": f1}
    return out


def macro_f1(pairs: list[tuple[str, str]]) -> float | None:
    """Averaged over classes the human actually used."""
    stats = per_class(pairs)
    used = [s["f1"] for lab, s in stats.items() if s["support"] > 0]
    return sum(used) / len(used) if used else None


def confusion(pairs: list[tuple[str, str]]) -> tuple[list[str], dict]:
    labels = sorted({a for a, _ in pairs} | {b for _, b in pairs})
    m = defaultdict(int)
    for a, b in pairs:
        m[(a, b)] += 1
    return labels, m


def fmt(v, nd=3):
    return "n/a" if v is None else f"{v:.{nd}f}"


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

def code_of(value) -> str:
    """'03 cafe/coffee' -> '03';  '1 good' -> '1'."""
    if value is None:
        return ""
    s = str(value).strip()
    return s.split()[0] if s else ""


def load_truth() -> dict[str, dict]:
    if not WORKBOOK.exists():
        sys.exit(f"Workbook not found: {WORKBOOK}")
    wb = openpyxl.load_workbook(WORKBOOK, read_only=True, data_only=True)
    rows = wb[SHEET].iter_rows(values_only=True)
    header = next(rows)
    idx = {name: i for i, name in enumerate(header) if name}

    truth = {}
    for row in rows:
        i = idx.get("unit_id")
        if i is None or i >= len(row) or not row[i]:
            continue
        uid = str(row[i]).strip().replace("-", "_")
        if uid.upper().endswith("_000"):
            continue
        rec = {"street": code_of(row[idx["street"]]) if "street" in idx else ""}
        rec["street_full"] = (str(row[idx["street"]]).strip()
                              if "street" in idx and row[idx["street"]] else "")
        for label, (col, _, _, _) in VARIABLES.items():
            j = idx.get(col)
            rec[label] = code_of(row[j]) if j is not None and j < len(row) else ""
        truth[uid] = rec
    return truth


def load_preds() -> dict[str, dict]:
    if not PRED_CSV.exists():
        sys.exit(f"No predictions at {PRED_CSV}. Run hvci_zeroshot.py first.")
    with PRED_CSV.open(newline="", encoding="utf-8-sig") as fh:
        return {r["unit_id"]: r for r in csv.DictReader(fh)
                if r.get("unit_id") and r.get("parse_ok") == "1"}


# ---------------------------------------------------------------------------

def apply_corrections(truth: dict[str, dict]) -> int:
    """Overlay the R2 ground-truth corrections. Returns how many were applied."""
    if not CORRECTIONS.exists():
        sys.exit(f"No correction overlay at {CORRECTIONS}.\n"
                 f"Run:  python hvci_apply_corrections.py --apply")
    var_to_label = {"C1": "C1 occupancy", "C2": "C2 category",
                    "C3": "C3 ownership", "C6": "C6 condition"}
    n = 0
    with CORRECTIONS.open(newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            uid, label = row["unit_id"], var_to_label.get(row["variable"])
            if label and uid in truth:
                truth[uid][label] = row["corrected"]
                n += 1
    return n


def main() -> None:
    ap = argparse.ArgumentParser(description="HVCI model-vs-human agreement")
    ap.add_argument("--exclude-uncodable", action="store_true",
                    help="drop units the human coded as unclear / not codable")
    ap.add_argument("--corrections", action="store_true",
                    help="apply the R2 ground-truth correction overlay")
    args = ap.parse_args()

    truth, preds = load_truth(), load_preds()
    n_corrected = apply_corrections(truth) if args.corrections else 0
    matched = sorted(set(truth) & set(preds))
    if not matched:
        sys.exit("No units matched between predictions and the coding sheet.")

    model = next(iter(preds.values())).get("model", "unknown")
    prompt_sha = next(iter(preds.values())).get("prompt_sha256", "")[:16]

    L = []
    L.append("# HVCI zero-shot agreement report\n")
    L.append(f"- Model: `{model}`")
    L.append(f"- Prompt sha256 (first 16): `{prompt_sha}`")
    L.append(f"- Units with a parsed prediction: **{len(preds)}**")
    L.append(f"- Units matched to a human code: **{len(matched)}**")
    if args.exclude_uncodable:
        L.append("- Units the human marked unclear / not codable are **excluded**.")
    L.append(f"- Ground truth: **{'post-correction (R2, ' + str(n_corrected) + ' cells)' if args.corrections else 'as originally coded (pre-correction)'}**")
    L.append("")
    L.append("The right-hand benchmark is the coder's own test-retest agreement, "
             "not a ceiling: it measures self-consistency rather than correctness, "
             "and a model can exceed it. C6 is ordinal, so its coefficient and its "
             "benchmark are both linearly weighted; the unweighted value is given "
             "in brackets for comparison.\n")

    summary_rows = []

    # ---- headline table --------------------------------------------------
    L.append("## Headline\n")
    L.append("| Variable | n | Agreement | Model kappa | Coder's own test-retest "
             "| ratio | PABAK | Macro-F1 |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|")

    pair_store = {}
    for label, (_, pred_col, human_k, level) in VARIABLES.items():
        pairs = []
        for uid in matched:
            t, p = truth[uid].get(label, ""), preds[uid].get(pred_col, "").strip()
            if not t or not p:
                continue
            if args.exclude_uncodable and t in UNCODABLE[label]:
                continue
            pairs.append((t, p))
        pair_store[label] = pairs
        if not pairs:
            L.append(f"| {label} | 0 | n/a | n/a | {human_k:.3f} | n/a | n/a | n/a |")
            continue

        acc = sum(1 for a, b in pairs if a == b) / len(pairs)
        unw = cohens_kappa(pairs)
        if level == "ordinal":
            k = weighted_kappa(pairs, C6_ORDER)
            note = f" (weighted; unweighted {fmt(unw)})"
        else:
            k = unw
            note = ""
        ratio = f"{k / human_k:.2f}" if k is not None and human_k else "n/a"
        L.append(f"| {label}{note} | {len(pairs)} | {acc:.1%} | **{fmt(k)}** | "
                 f"{human_k:.3f} | {ratio} | {fmt(pabak(pairs))} | "
                 f"{fmt(macro_f1(pairs))} |")
        summary_rows.append({
            "variable": label, "n": len(pairs), "agreement": round(acc, 4),
            "measurement_level": level,
            "model_kappa": None if k is None else round(k, 4),
            "model_kappa_unweighted": None if unw is None else round(unw, 4),
            "coder_test_retest": human_k,
            "pabak": None if pabak(pairs) is None else round(pabak(pairs), 4),
            "macro_f1": None if macro_f1(pairs) is None else round(macro_f1(pairs), 4),
        })

    # ---- collapsed C2 ----------------------------------------------------
    c2 = pair_store.get("C2 category", [])
    grouped = [(C2_TO_GROUP.get(a, "uncoded"), C2_TO_GROUP.get(b, "uncoded"))
               for a, b in c2 if a in C2_TO_GROUP or b in C2_TO_GROUP]
    if grouped:
        acc = sum(1 for a, b in grouped if a == b) / len(grouped)
        k = cohens_kappa(grouped)
        L.append(f"| C2 collapsed (6 groups) | {len(grouped)} | {acc:.1%} | "
                 f"**{fmt(k)}** | - | - | {fmt(pabak(grouped))} | "
                 f"{fmt(macro_f1(grouped))} |")
        summary_rows.append({
            "variable": "C2 collapsed (6 groups)", "n": len(grouped),
            "agreement": round(acc, 4),
            "model_kappa": None if k is None else round(k, 4),
            "measurement_level": "nominal", "model_kappa_unweighted": "",
            "coder_test_retest": "", "pabak": round(pabak(grouped), 4),
            "macro_f1": None if macro_f1(grouped) is None else round(macro_f1(grouped), 4),
        })
    L.append("")

    # ---- per variable detail ---------------------------------------------
    for label, pairs in pair_store.items():
        L.append(f"## {label}\n")
        if not pairs:
            L.append("_No comparable pairs._\n")
            continue

        labels, m = confusion(pairs)
        L.append("Confusion matrix — rows are the human code, columns the model.\n")
        L.append("| human \\ model | " + " | ".join(labels) + " | total |")
        L.append("|---" * (len(labels) + 2) + "|")
        for a in labels:
            row_total = sum(m[(a, b)] for b in labels)
            if row_total == 0:
                continue
            cells = []
            for b in labels:
                v = m[(a, b)]
                cells.append(f"**{v}**" if a == b and v else (str(v) if v else "."))
            L.append(f"| **{a}** | " + " | ".join(cells) + f" | {row_total} |")
        L.append("")

        L.append("| Class | Human n | Model n | Precision | Recall | F1 |")
        L.append("|---|---:|---:|---:|---:|---:|")
        for lab, s in sorted(per_class(pairs).items()):
            L.append(f"| {lab} | {s['support']} | {s['predicted']} | "
                     f"{s['precision']:.2f} | {s['recall']:.2f} | {s['f1']:.2f} |")
        L.append("")

        errs = [(a, b) for a, b in pairs if a != b]
        if errs:
            L.append("Most frequent disagreements: " + ", ".join(
                f"human {a} -> model {b} ({n})"
                for (a, b), n in Counter(errs).most_common(5)) + "\n")

    # ---- confidence calibration ------------------------------------------
    L.append("## Does the model know when it is wrong?\n")
    L.append("Agreement by the model's own stated confidence, pooled over the "
             "four variables.\n")
    L.append("| Stated confidence | Comparisons | Agreement |")
    L.append("|---|---:|---:|")
    by_conf = defaultdict(lambda: [0, 0])
    for uid in matched:
        conf = (preds[uid].get("model_confidence") or "unstated").lower()
        for label, (_, pred_col, _, _) in VARIABLES.items():
            t, p = truth[uid].get(label, ""), preds[uid].get(pred_col, "").strip()
            if not t or not p:
                continue
            if args.exclude_uncodable and t in UNCODABLE[label]:
                continue
            by_conf[conf][1] += 1
            if t == p:
                by_conf[conf][0] += 1
    for conf in ("high", "medium", "low", "unstated"):
        if conf in by_conf:
            hit, tot = by_conf[conf]
            L.append(f"| {conf} | {tot} | {hit / tot:.1%} |")
    L.append("")

    # ---- by street -------------------------------------------------------
    L.append("## Agreement by street\n")
    L.append("| Street | Units | " + " | ".join(VARIABLES) + " |")
    L.append("|---|---:" + "|---:" * len(VARIABLES) + "|")
    by_street = defaultdict(list)
    for uid in matched:
        by_street[truth[uid].get("street_full") or "?"].append(uid)
    for street in sorted(by_street):
        uids = by_street[street]
        cells = []
        for label, (_, pred_col, _, _) in VARIABLES.items():
            ps = [(truth[u][label], preds[u].get(pred_col, "").strip())
                  for u in uids
                  if truth[u].get(label) and preds[u].get(pred_col, "").strip()
                  and not (args.exclude_uncodable and truth[u][label] in UNCODABLE[label])]
            cells.append(f"{sum(1 for a, b in ps if a == b) / len(ps):.0%}" if ps else "-")
        L.append(f"| {street} | {len(uids)} | " + " | ".join(cells) + " |")
    L.append("")

    # ---- unit-level disagreements ----------------------------------------
    L.append("## Unit-level disagreements\n")
    L.append("| Unit | Address | Variable | Human | Model | Model reasoning |")
    L.append("|---|---|---|---|---|---|")
    for uid in matched:
        for label, (_, pred_col, _, _) in VARIABLES.items():
            t, p = truth[uid].get(label, ""), preds[uid].get(pred_col, "").strip()
            if not t or not p or t == p:
                continue
            if args.exclude_uncodable and t in UNCODABLE[label]:
                continue
            reason = (preds[uid].get("model_reasoning") or "").replace("|", "/")[:120]
            L.append(f"| {uid} | {preds[uid].get('address_visible', '')} | "
                     f"{label} | {t} | {p} | {reason} |")
    L.append("")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    suffix = "_corrected" if args.corrections else ""
    report = REPORT.with_name(f"agreement_report{suffix}.md")
    summary = SUMMARY_CSV.with_name(f"agreement_summary{suffix}.csv")
    report.write_text("\n".join(L), encoding="utf-8")

    with summary.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["variable", "n", "measurement_level",
                                           "agreement", "model_kappa",
                                           "model_kappa_unweighted",
                                           "coder_test_retest", "pabak", "macro_f1"],
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(summary_rows)

    # ---- console ---------------------------------------------------------
    print(f"\nMatched {len(matched)} units.  Model: {model}")
    print(f"Ground truth: "
          f"{'POST-correction (R2, %d cells)' % n_corrected if args.corrections else 'PRE-correction'}\n")
    print(f"{'Variable':<34}{'n':>5}{'agree':>9}{'kappa':>9}{'bench':>9}{'ratio':>8}")
    print("-" * 72)
    for r in summary_rows:
        ceil = r["coder_test_retest"]
        pct = (f"{r['model_kappa'] / ceil:.2f}"
               if r["model_kappa"] is not None and isinstance(ceil, float) else "-")
        print(f"{r['variable']:<34}{r['n']:>5}{r['agreement']:>8.1%}"
              f"{(r['model_kappa'] if r['model_kappa'] is not None else float('nan')):>9.3f}"
              f"{(ceil if isinstance(ceil, float) else float('nan')):>9.3f}{pct:>8}")
    print(f"\nReport : {report}")
    print(f"Summary: {summary}")


if __name__ == "__main__":
    main()
