#!/usr/bin/env python3
"""
HVCI ground-truth correction — revision R2
==========================================

Derives corrections to the human codes from the blind adjudication, applying
one mechanical rule:

    For a unit not flagged as a wrong crop, and for each of C1, C2 and C3:
    if the blind re-code differs from the original code AND lands on exactly
    the code the model produced, the original code is corrected to that value.

Everything else stands. Where the blind re-code upheld the original, the model
was wrong. Where the model matched the original and the re-code moved away,
that is coder drift and the original stands. Where all three differ, the
codebook does not determine an answer and no correction is possible.

The rule was written after the adjudication was complete, not pre-registered.
It is therefore applied mechanically, logged in full, and BOTH the corrected
and uncorrected agreement figures must be reported. To do that:

    python hvci_agreement.py                  # pre-correction
    python hvci_agreement.py --corrections    # post-correction

By default nothing is written to the master workbook. Corrections live in an
overlay file that the analysis scripts read, so the coding sheet stays exactly
as it was and the correction can be withdrawn by deleting one file. Use
--write-workbook if a single consolidated file is wanted for the appendix; it
emits a new v5 rather than editing v4 in place, and archives every original
value in a parallel column, as revision R1 did for C6.

Usage
-----
    python hvci_apply_corrections.py                    # show what would change
    python hvci_apply_corrections.py --apply            # write the overlay
    python hvci_apply_corrections.py --apply --write-workbook
"""

from __future__ import annotations

import argparse
import csv
import datetime as _dt
import shutil
import sys
from pathlib import Path

try:
    import openpyxl
except ImportError:
    sys.exit("Missing dependency: openpyxl.  Run:  pip install openpyxl")

HERE = Path(__file__).resolve().parent
WORKBOOK = HERE / "HVCI_shopfront_coding_sheet_v4_EN.xlsx"
WORKBOOK_OUT = HERE / "HVCI_shopfront_coding_sheet_v5_EN.xlsx"
ADJ_CSV = HERE / "adjudication" / "adjudication.csv"
PRED_CSV = HERE / "zeroshot" / "predictions.csv"
OUT_DIR = HERE / "adjudication"
OVERLAY = OUT_DIR / "corrections.csv"
LOG_MD = OUT_DIR / "correction_log_R2.md"

COLUMNS = {"C1": "C1_occupancy", "C2": "C2_category", "C3": "C3_ownership"}
OVERLAY_FIELDS = ["unit_id", "variable", "column", "original", "corrected",
                  "model", "rule", "timestamp"]


def code_of(value) -> str:
    if value is None:
        return ""
    s = str(value).strip()
    return s.split()[0] if s else ""


def label_of(value) -> str:
    """'03 cafe/coffee' -> 'cafe/coffee'; used to rebuild a full cell value."""
    if value is None:
        return ""
    parts = str(value).strip().split(None, 1)
    return parts[1] if len(parts) > 1 else ""


def load_rows() -> tuple[dict, dict, list]:
    """Return (original codes, full cell values, header)."""
    wb = openpyxl.load_workbook(WORKBOOK, read_only=True, data_only=True)
    it = wb["coding"].iter_rows(values_only=True)
    header = list(next(it))
    idx = {n: i for i, n in enumerate(header) if n}
    orig, full = {}, {}
    for row in it:
        i = idx.get("unit_id")
        if i is None or i >= len(row) or not row[i]:
            continue
        uid = str(row[i]).strip().replace("-", "_")
        orig[uid] = {v: code_of(row[idx[c]]) for v, c in COLUMNS.items()
                     if c in idx}
        full[uid] = {v: row[idx[c]] for v, c in COLUMNS.items() if c in idx}
    return orig, full, header


def load_csv(path: Path, key: str = "unit_id") -> dict[str, dict]:
    if not path.exists():
        sys.exit(f"Required file missing: {path}")
    with path.open(newline="", encoding="utf-8-sig") as fh:
        return {r[key]: r for r in csv.DictReader(fh) if r.get(key)}


def derive(orig, adj, preds) -> tuple[list[dict], dict]:
    """Apply the rule. Returns (corrections, tally of all other outcomes)."""
    corrections, tally = [], {
        "original wrong (re-code matched model)": 0,
        "model wrong (re-code upheld original)": 0,
        "coder drift (model matched original)": 0,
        "undetermined (three different codes)": 0,
        "all three agree": 0,
        "skipped: wrong crop": 0,
    }
    stamp = _dt.datetime.now().isoformat(timespec="seconds")

    for uid, a in adj.items():
        if str(a.get("wrong_crop", "0")) in ("1", "True", "true"):
            tally["skipped: wrong crop"] += 1
            continue
        if uid not in orig or uid not in preds:
            continue
        for var, col in COLUMNS.items():
            o = orig[uid].get(var, "")
            r = (a.get(f"{var}_adj") or "").strip()
            m = (preds[uid].get(f"{var}_pred") or "").strip()
            if not (o and r and m):
                continue
            if o == r == m:
                tally["all three agree"] += 1
            elif r == m and r != o:
                tally["original wrong (re-code matched model)"] += 1
                corrections.append({
                    "unit_id": uid, "variable": var, "column": col,
                    "original": o, "corrected": r, "model": m,
                    "rule": "blind re-code independently matched the model",
                    "timestamp": stamp,
                })
            elif r == o and o != m:
                tally["model wrong (re-code upheld original)"] += 1
            elif o == m and r != o:
                tally["coder drift (model matched original)"] += 1
            else:
                tally["undetermined (three different codes)"] += 1
    corrections.sort(key=lambda c: (c["unit_id"], c["variable"]))
    return corrections, tally


def write_workbook(corrections: list[dict]) -> None:
    """Emit v5 with the corrections applied and originals archived."""
    shutil.copyfile(WORKBOOK, WORKBOOK_OUT)
    wb = openpyxl.load_workbook(WORKBOOK_OUT)
    ws = wb["coding"]

    header = [c.value for c in ws[1]]
    idx = {n: i + 1 for i, n in enumerate(header) if n}
    if "unit_id" not in idx:
        sys.exit("unit_id column not found in the coding sheet.")

    # archive columns, mirroring C6_condition_v1_0 from revision R1
    next_col = ws.max_column + 1
    archive = {}
    for var, col in COLUMNS.items():
        name = f"{col}_pre_R2"
        if name in idx:
            archive[var] = idx[name]
            continue
        ws.cell(row=1, column=next_col, value=name)
        archive[var] = next_col
        next_col += 1

    rows_by_uid = {}
    for r in range(2, ws.max_row + 1):
        v = ws.cell(row=r, column=idx["unit_id"]).value
        if v:
            rows_by_uid[str(v).strip().replace("-", "_")] = r

    # archive every current value in the three columns, then overwrite the
    # corrected cells and highlight them
    for var, col in COLUMNS.items():
        if col not in idx:
            continue
        for r in rows_by_uid.values():
            ws.cell(row=r, column=archive[var],
                    value=ws.cell(row=r, column=idx[col]).value)

    from openpyxl.styles import PatternFill
    fill = PatternFill("solid", fgColor="FFF2CC")
    applied = 0
    for c in corrections:
        r = rows_by_uid.get(c["unit_id"])
        col = idx.get(c["column"])
        if not r or not col:
            print(f"  ! could not locate {c['unit_id']} / {c['column']}")
            continue
        old = ws.cell(row=r, column=col).value
        label = label_of(old)
        # keep the sheet's "code label" cell format where one was in use
        ws.cell(row=r, column=col,
                value=f"{c['corrected']} {label}".strip() if label else c["corrected"])
        ws.cell(row=r, column=col).fill = fill
        applied += 1

    wb.save(WORKBOOK_OUT)
    print(f"\nWrote {WORKBOOK_OUT.name} with {applied} corrected cells "
          f"(originals archived in *_pre_R2 columns, changed cells highlighted).")
    print("  NOTE: openpyxl rewrites the file. Check the dropdowns and the "
          "other tabs before using v5 as the master.")


def main() -> None:
    ap = argparse.ArgumentParser(description="HVCI ground-truth correction R2")
    ap.add_argument("--apply", action="store_true",
                    help="write the correction overlay (default is a preview)")
    ap.add_argument("--write-workbook", action="store_true",
                    help="also emit HVCI_shopfront_coding_sheet_v5_EN.xlsx")
    args = ap.parse_args()

    orig, _, _ = load_rows()
    adj = load_csv(ADJ_CSV)
    preds = {u: r for u, r in load_csv(PRED_CSV).items() if r.get("parse_ok") == "1"}

    corrections, tally = derive(orig, adj, preds)

    print(f"Adjudicated units: {len(adj)}   with predictions: {len(preds)}\n")
    print("Outcome tally across C1, C2, C3:")
    for k, v in tally.items():
        print(f"  {v:>4}  {k}")

    print(f"\nCorrections implied by the rule: {len(corrections)}\n")
    if corrections:
        print(f"  {'unit':<10}{'var':<5}{'original':<10}{'corrected':<11}model")
        print("  " + "-" * 46)
        for c in corrections:
            print(f"  {c['unit_id']:<10}{c['variable']:<5}"
                  f"{c['original']:<10}{c['corrected']:<11}{c['model']}")

    if not args.apply:
        print("\nPreview only. Re-run with --apply to write the overlay.")
        return

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with OVERLAY.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=OVERLAY_FIELDS)
        w.writeheader()
        w.writerows(corrections)

    L = ["# Codebook revision R2 — ground-truth correction log\n",
         f"Generated {_dt.datetime.now().isoformat(timespec='seconds')}.\n",
         "## Rule\n",
         "For a unit not flagged as a wrong crop, and for each of C1, C2 and C3: "
         "if the blind re-code differs from the original code and lands on exactly "
         "the code the model produced, the original is corrected to that value. "
         "No other outcome yields a correction.\n",
         "The rule was formulated after the adjudication was complete and is not "
         "pre-registered. It is applied mechanically and both corrected and "
         "uncorrected agreement figures are reported.\n",
         "## Outcomes across C1, C2, C3\n",
         "| Outcome | Instances |", "|---|---:|"]
    L += [f"| {k} | {v} |" for k, v in tally.items()]
    L += ["", f"## Corrections applied ({len(corrections)})\n",
          "| Unit | Variable | Original | Corrected | Model |", "|---|---|---|---|---|"]
    L += [f"| {c['unit_id']} | {c['variable']} | {c['original']} | "
          f"{c['corrected']} | {c['model']} |" for c in corrections]
    L += ["", "## Reproducing the two figures\n",
          "```\npython hvci_agreement.py                # pre-correction\n"
          "python hvci_agreement.py --corrections  # post-correction\n```\n"]
    LOG_MD.write_text("\n".join(L), encoding="utf-8")

    print(f"\nOverlay : {OVERLAY}")
    print(f"Log     : {LOG_MD}")
    print("\nThe master workbook was NOT modified.")

    if args.write_workbook:
        write_workbook(corrections)

    print("\nNext:")
    print("  python hvci_agreement.py                # pre-correction")
    print("  python hvci_agreement.py --corrections  # post-correction")


if __name__ == "__main__":
    main()
