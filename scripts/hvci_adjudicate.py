#!/usr/bin/env python3
"""
HVCI blind adjudication of the pilot crops
==========================================

The zero-shot run disagreed with the human codes on 11 of 28 pilot units. Some
of those disagreements are genuine boundary judgements, some look like human
coding slips, and at least one looks like the crop having captured the wrong
frontage. They have to be told apart before the ground truth can carry any
weight -- but adjudicating ONLY the units the model flagged would guarantee
that every correction moves towards the model, inflating agreement by
construction.

So all 28 units are re-coded, in randomised order, with the unit identifier,
the address, the original codes and the model's codes all withheld. The units
the model agreed with act as controls: whatever rate of change they show is the
coder's own instability, and only the excess above that rate can be attributed
to errors the model caught.

C6 is deliberately NOT re-coded here. The C6 result -- the model abandoning the
middle category in the same lenient direction as the coder's own re-code drift
-- is a finding about the construct. Revising C6 codes in the light of a
disagreement with the model would destroy it.

Because the crop alone identifies the unit, this pass also removes the referent
ambiguity that depressed the original blind re-code, and so doubles as a
cleaner intra-rater check on C1/C2/C3.

Usage
-----
    python hvci_adjudicate.py              # code the 28 crops, blind
    python hvci_adjudicate.py --compare    # analyse the results
    python hvci_adjudicate.py --seed 123   # different display order

Requires: openpyxl, Pillow
"""

from __future__ import annotations

import argparse
import csv
import datetime as _dt
import random
import sys
from collections import Counter
from pathlib import Path

try:
    import openpyxl
except ImportError:
    sys.exit("Missing dependency: openpyxl.  Run:  pip install openpyxl")

HERE = Path(__file__).resolve().parent
WORKBOOK = HERE / "HVCI_shopfront_coding_sheet_v4_EN.xlsx"
CROP_MANIFEST = HERE / "crops" / "crop_manifest.csv"
PRED_CSV = HERE / "zeroshot" / "predictions.csv"
OUT_DIR = HERE / "adjudication"
ADJ_CSV = OUT_DIR / "adjudication.csv"
REPORT = OUT_DIR / "adjudication_report.md"

DEFAULT_SEED = 20260807

C1_VALUES = {"1": "occupied, trading evident",
             "2": "vacant (to-let board or stripped interior)",
             "3": "under refurbishment",
             "4": "shuttered at capture but occupied (branding present)",
             "9": "unclear"}

C2_VALUES = {"01": "convenience/grocery (incl. butcher, baker, off-licence)",
             "02": "supermarket (chain required)", "03": "cafe/coffee",
             "04": "restaurant", "05": "takeaway/fast food", "06": "pub/bar",
             "07": "personal services (hair, nails, laundry, repair)",
             "08": "health & beauty", "09": "professional services",
             "10": "comparison retail", "11": "community/religious/institutional",
             "12": "betting/pawn/money", "13": "charity/second-hand",
             "14": "auto services", "15": "other", "99": "not codable"}

C3_VALUES = {"1": "independent (single-site branding)",
             "2": "national/international chain",
             "3": "regional chain or franchise", "9": "unclear"}

ADJ_FIELDS = ["display_order", "unit_id", "C1_adj", "C2_adj", "C3_adj",
              "wrong_crop", "notes", "timestamp"]


# ---------------------------------------------------------------------------

def code_of(value) -> str:
    if value is None:
        return ""
    s = str(value).strip()
    return s.split()[0] if s else ""


def load_original() -> dict[str, dict]:
    wb = openpyxl.load_workbook(WORKBOOK, read_only=True, data_only=True)
    rows = wb["coding"].iter_rows(values_only=True)
    header = next(rows)
    idx = {n: i for i, n in enumerate(header) if n}
    out = {}
    for row in rows:
        i = idx.get("unit_id")
        if i is None or i >= len(row) or not row[i]:
            continue
        uid = str(row[i]).strip().replace("-", "_")
        out[uid] = {
            "address": (str(row[idx["address_visible"]]).strip()
                        if idx.get("address_visible") is not None
                        and row[idx["address_visible"]] else ""),
            "C1": code_of(row[idx["C1_occupancy"]]),
            "C2": code_of(row[idx["C2_category"]]),
            "C3": code_of(row[idx["C3_ownership"]]),
        }
    return out


def load_crops() -> list[dict]:
    if not CROP_MANIFEST.exists():
        sys.exit(f"No crop manifest at {CROP_MANIFEST}")
    with CROP_MANIFEST.open(newline="", encoding="utf-8-sig") as fh:
        return [r for r in csv.DictReader(fh) if r.get("status") == "cropped"]


def load_predictions() -> dict[str, dict]:
    if not PRED_CSV.exists():
        return {}
    with PRED_CSV.open(newline="", encoding="utf-8-sig") as fh:
        return {r["unit_id"]: r for r in csv.DictReader(fh)
                if r.get("parse_ok") == "1"}


def read_adj() -> dict[str, dict]:
    if not ADJ_CSV.exists():
        return {}
    with ADJ_CSV.open(newline="", encoding="utf-8-sig") as fh:
        return {r["unit_id"]: r for r in csv.DictReader(fh) if r.get("unit_id")}


def write_adj(recs: dict[str, dict]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tmp = ADJ_CSV.with_suffix(".csv.tmp")
    with tmp.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=ADJ_FIELDS, extrasaction="ignore")
        w.writeheader()
        for uid in sorted(recs, key=lambda u: int(recs[u].get("display_order", 0))):
            w.writerow(recs[uid])
    tmp.replace(ADJ_CSV)


# ---------------------------------------------------------------------------
# Coding GUI
# ---------------------------------------------------------------------------

def run_gui(order: list[dict], seed: int) -> None:
    import tkinter as tk
    from tkinter import messagebox
    try:
        from PIL import Image, ImageTk
    except ImportError:
        sys.exit("Missing dependency: Pillow.  Run:  pip install Pillow")

    recs = read_adj()
    todo = [(i, r) for i, r in enumerate(order, 1) if r["unit_id"] not in recs]
    if not todo:
        print("All units already adjudicated. Run with --compare, "
              "or delete adjudication/adjudication.csv to start over.")
        return
    if len(todo) < len(order):
        print(f"Resuming: {len(order) - len(todo)} done, {len(todo)} to go.")

    root = tk.Tk()
    root.title("HVCI blind adjudication")
    root.geometry("1500x950")

    head = tk.Label(root, anchor="w", font=("Segoe UI", 13, "bold"),
                    bg="#1f2933", fg="#ffffff", padx=12, pady=8)
    head.pack(fill="x")

    body = tk.Frame(root)
    body.pack(fill="both", expand=True)

    canvas = tk.Canvas(body, bg="#12181d", highlightthickness=0)
    canvas.pack(side="left", fill="both", expand=True)

    side = tk.Frame(body, bg="#f5f7fa", padx=16, pady=12, width=430)
    side.pack(side="right", fill="y")
    side.pack_propagate(False)

    st = {"k": 0, "img": None, "tk": None}

    def ref_block(parent, title, values):
        tk.Label(parent, text=title, font=("Segoe UI", 11, "bold"),
                 bg="#f5f7fa", anchor="w").pack(fill="x", pady=(10, 2))
        txt = "\n".join(f"  {k} = {v}" for k, v in values.items())
        tk.Label(parent, text=txt, font=("Consolas", 8), bg="#f5f7fa",
                 justify="left", anchor="w").pack(fill="x")

    entries = {}
    for var, values in (("C1", C1_VALUES), ("C2", C2_VALUES), ("C3", C3_VALUES)):
        ref_block(side, f"{var}", values)
        e = tk.Entry(side, font=("Consolas", 15), width=8)
        e.pack(anchor="w", pady=(3, 0))
        entries[var] = e

    wrong = tk.IntVar()
    tk.Checkbutton(side, text="crop shows the wrong unit / unusable",
                   variable=wrong, bg="#f5f7fa",
                   font=("Segoe UI", 10)).pack(anchor="w", pady=(14, 2))

    tk.Label(side, text="notes", bg="#f5f7fa", anchor="w",
             font=("Segoe UI", 10)).pack(fill="x", pady=(8, 2))
    notes = tk.Entry(side, font=("Segoe UI", 10), width=44)
    notes.pack(anchor="w")

    msg = tk.Label(side, text="", bg="#f5f7fa", fg="#c0392b",
                   font=("Segoe UI", 9), wraplength=390, justify="left")
    msg.pack(anchor="w", pady=(10, 0))

    tk.Label(side, text="Enter = save and next   |   Esc = save progress and quit",
             bg="#f5f7fa", fg="#616e7c", font=("Segoe UI", 9)).pack(
        side="bottom", anchor="w", pady=8)

    def show():
        i, row = todo[st["k"]]
        head.config(text=f"{st['k'] + 1} of {len(todo)}    "
                         f"(display order {i} of {len(order)})    "
                         f"identifier, address, original codes and model codes "
                         f"are withheld")
        path = HERE / row["crop_path"]
        try:
            im = Image.open(path).convert("RGB")
        except Exception as exc:                             # noqa: BLE001
            st["img"] = None
            msg.config(text=f"cannot open crop: {exc}")
        else:
            cw = max(canvas.winfo_width(), 600)
            ch = max(canvas.winfo_height(), 600)
            im.thumbnail((cw - 20, ch - 20), Image.LANCZOS)
            st["img"] = im
        canvas.delete("all")
        if st["img"] is not None:
            st["tk"] = ImageTk.PhotoImage(st["img"])
            canvas.create_image(canvas.winfo_width() // 2,
                                canvas.winfo_height() // 2,
                                image=st["tk"], anchor="center")
        for e in entries.values():
            e.delete(0, "end")
        wrong.set(0)
        notes.delete(0, "end")
        msg.config(text="")
        entries["C1"].focus_set()

    def save(_ev=None):
        vals = {v: entries[v].get().strip() for v in entries}
        if vals["C2"] and len(vals["C2"]) == 1 and vals["C2"].isdigit():
            vals["C2"] = "0" + vals["C2"]
        if not wrong.get():
            bad = [v for v, allowed in (("C1", C1_VALUES), ("C2", C2_VALUES),
                                        ("C3", C3_VALUES))
                   if vals[v] not in allowed]
            if bad:
                msg.config(text="invalid or empty: " + ", ".join(bad)
                                + "  (or tick 'wrong unit' to skip)")
                return
        i, row = todo[st["k"]]
        recs[row["unit_id"]] = {
            "display_order": i, "unit_id": row["unit_id"],
            "C1_adj": vals["C1"], "C2_adj": vals["C2"], "C3_adj": vals["C3"],
            "wrong_crop": wrong.get(), "notes": notes.get().strip(),
            "timestamp": _dt.datetime.now().isoformat(timespec="seconds"),
        }
        write_adj(recs)
        st["k"] += 1
        if st["k"] >= len(todo):
            messagebox.showinfo("Done", f"All {len(todo)} units adjudicated.\n\n"
                                        f"Next:  python hvci_adjudicate.py --compare")
            root.destroy()
            return
        show()

    def quit_app(_ev=None):
        write_adj(recs)
        root.destroy()

    root.bind("<Return>", save)
    root.bind("<Escape>", quit_app)
    root.protocol("WM_DELETE_WINDOW", quit_app)
    canvas.bind("<Configure>", lambda e: show() if st["img"] is None else None)

    root.update_idletasks()
    show()
    root.mainloop()


# ---------------------------------------------------------------------------
# Comparison
# ---------------------------------------------------------------------------

def run_compare() -> None:
    adj = read_adj()
    if not adj:
        sys.exit("No adjudication data yet. Run without --compare first.")
    orig, preds = load_original(), load_predictions()

    L = ["# HVCI blind adjudication report\n",
         f"- Units re-coded blind: **{len(adj)}**",
         "- Withheld during re-coding: unit identifier, address, original codes, "
         "model codes.",
         "- C6 was not re-coded (see the script docstring).",
         ""]

    wrong_crops = [u for u, r in adj.items() if r.get("wrong_crop") in ("1", 1)]
    if wrong_crops:
        L.append(f"## Crops flagged as showing the wrong unit ({len(wrong_crops)})\n")
        for u in sorted(wrong_crops):
            L.append(f"- `{u}` — {adj[u].get('notes', '')}")
        L.append("\nThese are excluded from the tables below: the disagreement is "
                 "a referent error in the crop, not a coding error.\n")

    usable = [u for u in adj if u not in wrong_crops and u in orig and u in preds]

    L.append("## Did the original code survive a blind second look?\n")
    L.append("Split by whether the model had agreed with the original code. The "
             "'model agreed' group is the control: its change rate is the coder's "
             "own instability, independent of anything the model did.\n")
    L.append("| Variable | Group | Units | Original upheld | Changed |")
    L.append("|---|---|---:|---:|---:|")

    summary = {}
    for var in ("C1", "C2", "C3"):
        groups = {"model agreed": [], "model disagreed": []}
        for u in usable:
            o, a = orig[u][var], adj[u][f"{var}_adj"]
            m = preds[u].get(f"{var}_pred", "").strip()
            if not o or not a or not m:
                continue
            groups["model agreed" if o == m else "model disagreed"].append((u, o, a, m))
        summary[var] = groups
        for gname, items in groups.items():
            if not items:
                L.append(f"| {var} | {gname} | 0 | - | - |")
                continue
            upheld = sum(1 for _, o, a, _ in items if o == a)
            L.append(f"| {var} | {gname} | {len(items)} | "
                     f"{upheld} ({upheld / len(items):.0%}) | "
                     f"{len(items) - upheld} ({1 - upheld / len(items):.0%}) |")
    L.append("")

    L.append("## Where the model disagreed, who did the second look side with?\n")
    L.append("| Variable | Sided with model | Upheld original | Chose a third code |")
    L.append("|---|---:|---:|---:|")
    for var in ("C1", "C2", "C3"):
        items = summary[var]["model disagreed"]
        if not items:
            L.append(f"| {var} | - | - | - |")
            continue
        to_model = sum(1 for _, o, a, m in items if a == m and a != o)
        upheld = sum(1 for _, o, a, _ in items if a == o)
        third = len(items) - to_model - upheld
        L.append(f"| {var} | {to_model}/{len(items)} | {upheld}/{len(items)} "
                 f"| {third}/{len(items)} |")
    L.append("")
    L.append("A second look that lands on the model's code, without ever having "
             "seen it, is independent evidence that the original code was wrong. "
             "A second look that upholds the original says the model was wrong.\n")

    L.append("## Unit by unit, where anything moved\n")
    L.append("| Unit | Address | Var | Original | Blind re-code | Model | Verdict |")
    L.append("|---|---|---|---|---|---|---|")
    verdicts = Counter()
    for var in ("C1", "C2", "C3"):
        for gname, items in summary[var].items():
            for u, o, a, m in items:
                if o == a == m:
                    continue
                if a == m and a != o:
                    # blind re-code independently landed on the model's code
                    v = "original wrong (re-code matched model)"
                elif a == o and o != m:
                    v = "model wrong (re-code upheld original)"
                elif o == m and a != o:
                    # two independent judgements agree; the second look drifted
                    v = "coder drift (model matched original)"
                else:
                    v = "undetermined (three different codes)"
                verdicts[v] += 1
                L.append(f"| {u} | {orig[u]['address'] or '-'} | {var} | {o} | "
                         f"{a} | {m} | {v} |")
    L.append("")
    if verdicts:
        L.append("### Ledger\n")
        L.append("| Verdict | Instances | Reading |")
        L.append("|---|---:|---|")
        reading = {
            "original wrong (re-code matched model)":
                "Two independent judgements against the original. Correctable.",
            "coder drift (model matched original)":
                "Two independent judgements agree and the second look moved away. "
                "The model tracked the original better than the coder did.",
            "model wrong (re-code upheld original)":
                "The original survived an independent second look. The model erred.",
            "undetermined (three different codes)":
                "The codebook does not determine an answer. Not correctable.",
        }
        for k, v in verdicts.most_common():
            L.append(f"| {k} | {v} | {reading.get(k, '')} |")
        pro = (verdicts["original wrong (re-code matched model)"]
               + verdicts["coder drift (model matched original)"])
        con = verdicts["model wrong (re-code upheld original)"]
        L.append("")
        L.append(f"Instances where the model's code was corroborated by an "
                 f"independent judgement: **{pro}**. Instances where it was "
                 f"contradicted: **{con}**. Undetermined: "
                 f"**{verdicts['undetermined (three different codes)']}**.\n")

    L.append("## Intra-rater agreement, coding from crops\n")
    L.append("Original codes against the blind re-code, all usable units. Because "
             "the crop identifies the unit, the referent ambiguity that depressed "
             "the original 50-unit blind re-code does not apply here.\n")
    L.append("| Variable | n | Agreement |")
    L.append("|---|---:|---:|")
    for var in ("C1", "C2", "C3"):
        pairs = [(o, a) for g in summary[var].values() for _, o, a, _ in g]
        if pairs:
            hit = sum(1 for o, a in pairs if o == a)
            L.append(f"| {var} | {len(pairs)} | {hit / len(pairs):.1%} |")
    L.append("")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(L), encoding="utf-8")

    print(f"\nAdjudicated {len(adj)} units "
          f"({len(wrong_crops)} flagged as wrong crop).\n")
    for var in ("C1", "C2", "C3"):
        items = summary[var]["model disagreed"]
        ctrl = summary[var]["model agreed"]
        if items:
            to_model = sum(1 for _, o, a, m in items if a == m and a != o)
            print(f"{var}: model disagreed on {len(items)} — "
                  f"blind re-code sided with the model on {to_model}")
        if ctrl:
            changed = sum(1 for _, o, a, _ in ctrl if o != a)
            print(f"    control ({len(ctrl)} units the model agreed with): "
                  f"{changed} changed on second look")
    print(f"\nReport: {REPORT}")


# ---------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description="HVCI blind adjudication")
    ap.add_argument("--compare", action="store_true", help="analyse the results")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = ap.parse_args()

    if args.compare:
        run_compare()
        return

    crops = load_crops()
    if not crops:
        sys.exit("No cropped units found.")
    rng = random.Random(args.seed)
    order = crops[:]
    rng.shuffle(order)

    print(f"Blind adjudication of {len(order)} crops (seed {args.seed}).")
    print("Identifier, address, original codes and model codes are withheld.")
    run_gui(order, args.seed)


if __name__ == "__main__":
    main()
