#!/usr/bin/env python3
"""
HVCI shopfront crop tool
========================

Draws one loose bounding box per coded unit so that each of the 310 units in
HVCI_shopfront_coding_sheet_v4_EN.xlsx gets its own image crop, suitable for
per-unit model inference.

Why a human draws the boxes
---------------------------
285 of the fieldwork photographs contain more than one shopfront. Deciding which
frontage in the frame corresponds to unit FRA_032 requires the address and the
walking-order position -- the same information that had to be supplied to fix the
referent-ambiguity problem in the C6 re-code. The tool therefore shows address,
position on the street, and neighbouring addresses, but keeps the assigned codes
hidden behind a keypress so that box placement is not driven by the code being
validated. Whether the hint was revealed is recorded per unit.

Usage
-----
    python hvci_crop_tool.py --check          # verify paths, no GUI
    python hvci_crop_tool.py --pilot 30       # stratified pilot sample
    python hvci_crop_tool.py                  # all 310 units
    python hvci_crop_tool.py --street 04      # one street only
    python hvci_crop_tool.py --redo FRA_032   # re-crop specific units

Controls
--------
    drag left mouse      draw box
    Enter / Space        save crop, next unit
    r                    clear box
    n / p                next / previous photo for this unit
    j / k                next / previous unit (without saving)
    h                    toggle hint (reveals C2 category and M2 notes)
    s                    skip this unit (prompts for a reason)
    mouse wheel          zoom about cursor
    middle-drag          pan
    f                    fit image to window
    q or Esc             save progress and quit

Requires: openpyxl, Pillow  (pip install openpyxl Pillow)
"""

from __future__ import annotations

import argparse
import csv
import datetime as _dt
import math
import os
import random
import sys
from pathlib import Path

try:
    import openpyxl
except ImportError:
    sys.exit("Missing dependency: openpyxl.  Run:  pip install openpyxl")

# ----------------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------------

HERE = Path(__file__).resolve().parent

WORKBOOK = HERE / "HVCI_shopfront_coding_sheet_v4_EN.xlsx"
SHEET = "coding"
PHOTO_ROOT = HERE / "fieldwork_photos"
PHOTO_SUBDIR = "A_shopfront"          # Type A frontal photographs
OUT_DIR = HERE / "crops"
MANIFEST = OUT_DIR / "crop_manifest.csv"

DEFAULT_SEED = 20260806
JPEG_QUALITY = 95
MIN_BOX_PX = 24                        # reject accidental micro-boxes

# The fieldwork photographs are ~50 MP (8160 x 6120). Decoding and rescaling
# those on every mouse-move makes the canvas unusable, and a 50 MP crop is far
# more resolution than any classifier needs. Each photo is therefore decoded at
# a reduced scale (libjpeg does this natively via draft(), so it is fast) and
# all interaction happens in that "working" space. Bounding boxes are still
# recorded in ORIGINAL photograph coordinates so the manifest stays auditable
# and any crop can be regenerated at full resolution later.
DISPLAY_MAX = 2400                     # longest edge of the working image

MANIFEST_FIELDS = [
    "unit_id", "street", "address_visible", "status",
    "source_photo", "photo_index", "n_photos",
    "x0", "y0", "x1", "y1", "img_w", "img_h",
    "work_w", "work_h", "crop_w", "crop_h",
    "hint_used", "skip_reason", "crop_path", "timestamp",
]


# ----------------------------------------------------------------------------
# Data loading
# ----------------------------------------------------------------------------

class Unit:
    __slots__ = ("unit_id", "street", "address", "photos", "category",
                 "notes", "index_on_street", "n_on_street",
                 "prev_address", "next_address")

    def __init__(self, unit_id, street, address, photos, category, notes):
        self.unit_id = unit_id
        self.street = street
        self.address = address or "(no visible address)"
        self.photos = photos
        self.category = category or ""
        self.notes = notes or ""
        self.index_on_street = 0
        self.n_on_street = 0
        self.prev_address = ""
        self.next_address = ""

    @property
    def street_label(self) -> str:
        parts = self.street.split("_", 1)
        return parts[1].replace("_", " ").title() if len(parts) > 1 else self.street


def resolve_photo(street: str, stem: str) -> Path:
    """`beulah_A_009` -> fieldwork_photos/08_.../A_shopfront/beulah_A_009.jpg"""
    base = PHOTO_ROOT / street / PHOTO_SUBDIR
    for ext in (".jpg", ".JPG", ".jpeg", ".JPEG", ".png", ".PNG"):
        p = base / (stem + ext)
        if p.exists():
            return p
    return base / (stem + ".jpg")          # non-existent; reported by --check


def load_units() -> list[Unit]:
    if not WORKBOOK.exists():
        sys.exit(f"Workbook not found: {WORKBOOK}")

    wb = openpyxl.load_workbook(WORKBOOK, read_only=True, data_only=True)
    if SHEET not in wb.sheetnames:
        sys.exit(f"Sheet '{SHEET}' not found. Sheets: {wb.sheetnames}")

    rows = wb[SHEET].iter_rows(values_only=True)
    header = next(rows)
    idx = {name: i for i, name in enumerate(header) if name}

    required = ["unit_id", "street", "photo_files"]
    for col in required:
        if col not in idx:
            sys.exit(f"Column '{col}' missing from sheet '{SHEET}'.")

    def cell(row, name):
        i = idx.get(name)
        if i is None or i >= len(row):
            return None
        v = row[i]
        return None if v is None else str(v).strip()

    units: list[Unit] = []
    for row in rows:
        uid = cell(row, "unit_id")
        if not uid:
            continue
        if uid.upper().replace("-", "_").endswith("_000"):
            continue                       # greyed BOU-000 example row
        street = cell(row, "street") or ""
        raw = cell(row, "photo_files") or ""
        stems = [s.strip() for s in raw.split(",") if s.strip()]
        photos = [resolve_photo(street, s) for s in stems]
        units.append(Unit(
            unit_id=uid.replace("-", "_"),
            street=street,
            address=cell(row, "address_visible"),
            photos=photos,
            category=cell(row, "C2_category"),
            notes=cell(row, "M2_notes"),
        ))

    # walking-order position and neighbouring addresses, per street
    by_street: dict[str, list[Unit]] = {}
    for u in units:
        by_street.setdefault(u.street, []).append(u)
    for street_units in by_street.values():
        n = len(street_units)
        for i, u in enumerate(street_units):
            u.index_on_street = i + 1
            u.n_on_street = n
            u.prev_address = street_units[i - 1].address if i > 0 else "-- start of street --"
            u.next_address = street_units[i + 1].address if i < n - 1 else "-- end of street --"
    return units


def stratified_sample(units: list[Unit], n: int, seed: int) -> list[Unit]:
    """Largest-remainder allocation across streets, then random draw within each."""
    by_street: dict[str, list[Unit]] = {}
    for u in units:
        by_street.setdefault(u.street, []).append(u)

    total = len(units)
    quotas, remainders = {}, {}
    for street, group in by_street.items():
        exact = len(group) * n / total
        quotas[street] = int(math.floor(exact))
        remainders[street] = exact - quotas[street]

    shortfall = n - sum(quotas.values())
    for street in sorted(remainders, key=lambda s: (-remainders[s], s))[:shortfall]:
        quotas[street] += 1

    rng = random.Random(seed)
    picked: list[Unit] = []
    for street in sorted(by_street):
        group = by_street[street]
        k = min(quotas[street], len(group))
        picked.extend(rng.sample(group, k))
    picked.sort(key=lambda u: (u.street, u.index_on_street))
    return picked


# ----------------------------------------------------------------------------
# Manifest
# ----------------------------------------------------------------------------

def read_manifest() -> dict[str, dict]:
    if not MANIFEST.exists():
        return {}
    with MANIFEST.open(newline="", encoding="utf-8-sig") as fh:
        return {r["unit_id"]: r for r in csv.DictReader(fh) if r.get("unit_id")}


def write_manifest(records: dict[str, dict]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tmp = MANIFEST.with_suffix(".csv.tmp")
    with tmp.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=MANIFEST_FIELDS, extrasaction="ignore")
        w.writeheader()
        for uid in sorted(records):
            w.writerow(records[uid])
    tmp.replace(MANIFEST)


# ----------------------------------------------------------------------------
# --check
# ----------------------------------------------------------------------------

def run_check(units: list[Unit]) -> int:
    print(f"Workbook   : {WORKBOOK}")
    print(f"Photo root : {PHOTO_ROOT}")
    print(f"Output dir : {OUT_DIR}")
    print(f"Units      : {len(units)}")

    by_street: dict[str, int] = {}
    for u in units:
        by_street[u.street] = by_street.get(u.street, 0) + 1
    print("\nUnits per street")
    for s in sorted(by_street):
        print(f"  {s:<38} {by_street[s]:>4}")

    missing, no_photo, multi = [], [], 0
    for u in units:
        if not u.photos:
            no_photo.append(u.unit_id)
        if len(u.photos) > 1:
            multi += 1
        for p in u.photos:
            if not p.exists():
                missing.append((u.unit_id, str(p)))

    print(f"\nUnits with >1 photo : {multi} ({multi / max(len(units), 1):.1%})")
    print(f"Units with no photo : {len(no_photo)}")
    if no_photo:
        print("  " + ", ".join(no_photo))
    print(f"Unresolved files    : {len(missing)}")
    for uid, path in missing[:20]:
        print(f"  {uid}: {path}")
    if len(missing) > 20:
        print(f"  ... and {len(missing) - 20} more")

    done = read_manifest()
    if done:
        cropped = sum(1 for r in done.values() if r.get("status") == "cropped")
        print(f"\nManifest: {len(done)} rows ({cropped} cropped, "
              f"{len(done) - cropped} skipped)")

    try:
        import PIL  # noqa: F401
        print("\nPillow: OK")
    except ImportError:
        print("\nPillow: MISSING  ->  pip install Pillow")
        return 1
    return 1 if (missing or no_photo) else 0


# ----------------------------------------------------------------------------
# GUI
# ----------------------------------------------------------------------------

def run_gui(units: list[Unit]) -> None:
    import tkinter as tk
    from tkinter import simpledialog, messagebox
    try:
        from PIL import Image, ImageTk
    except ImportError:
        sys.exit("Missing dependency: Pillow.  Run:  pip install Pillow")

    records = read_manifest()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    root = tk.Tk()
    root.title("HVCI shopfront crop tool")
    root.geometry("1400x900")

    header = tk.Label(root, anchor="w", justify="left", font=("Segoe UI", 12, "bold"),
                      bg="#1f2933", fg="#ffffff", padx=10, pady=6)
    header.pack(fill="x")

    context = tk.Label(root, anchor="w", justify="left", font=("Segoe UI", 10),
                       bg="#323f4b", fg="#cbd2d9", padx=10, pady=4)
    context.pack(fill="x")

    canvas = tk.Canvas(root, bg="#12181d", highlightthickness=0, cursor="crosshair")
    canvas.pack(fill="both", expand=True)

    status = tk.Label(root, anchor="w", justify="left", font=("Consolas", 9),
                      bg="#1f2933", fg="#9aa5b1", padx=10, pady=4)
    status.pack(fill="x")

    def load_working_image(path):
        """Decode at reduced scale. Returns (work_image, orig_w, orig_h, ratio)."""
        probe = Image.open(path)
        ow, oh = probe.size
        probe.draft("RGB", (DISPLAY_MAX, DISPLAY_MAX))   # fast libjpeg downscale
        im = probe.convert("RGB")
        if max(im.size) > DISPLAY_MAX:                   # non-JPEG fallback
            im.thumbnail((DISPLAY_MAX, DISPLAY_MAX), Image.LANCZOS)
        return im, ow, oh, (ow / im.width if im.width else 1.0)

    st = {
        "i": 0,
        "photo_i": 0,
        "img": None,          # working (reduced) PIL image; box coords live here
        "orig_w": 0,          # original photograph dimensions
        "orig_h": 0,
        "ratio": 1.0,         # original / working
        "tk_img": None,
        "scale": 1.0,
        "offx": 0.0,
        "offy": 0.0,
        "box": None,          # (x0, y0, x1, y1) in image coords
        "drag": None,
        "pan": None,
        "hint": False,
        "hint_used": False,
        "msg": "",
    }

    # -- coordinate helpers --------------------------------------------------
    def to_canvas(x, y):
        return x * st["scale"] + st["offx"], y * st["scale"] + st["offy"]

    def to_image(cx, cy):
        return (cx - st["offx"]) / st["scale"], (cy - st["offy"]) / st["scale"]

    def current():
        return units[st["i"]]

    def current_photo():
        u = current()
        if not u.photos:
            return None
        return u.photos[min(st["photo_i"], len(u.photos) - 1)]

    # -- rendering -----------------------------------------------------------
    def fit():
        img = st["img"]
        if img is None:
            return
        cw = max(canvas.winfo_width(), 1)
        ch = max(canvas.winfo_height(), 1)
        st["scale"] = min(cw / img.width, ch / img.height)
        st["offx"] = (cw - img.width * st["scale"]) / 2
        st["offy"] = (ch - img.height * st["scale"]) / 2

    def redraw():
        canvas.delete("all")
        img = st["img"]
        if img is None:
            canvas.create_text(canvas.winfo_width() // 2, canvas.winfo_height() // 2,
                               text=st["msg"] or "no image", fill="#e8564b",
                               font=("Segoe UI", 16))
            return
        w = max(int(img.width * st["scale"]), 1)
        h = max(int(img.height * st["scale"]), 1)
        resample = Image.LANCZOS if st["scale"] < 1 else Image.NEAREST
        st["tk_img"] = ImageTk.PhotoImage(img.resize((w, h), resample))
        canvas.create_image(st["offx"], st["offy"], image=st["tk_img"],
                            anchor="nw", tags="img")
        draw_box()

    def draw_box():
        """Redraw only the rectangle. Called on every mouse-move during a drag,
        so it must not touch the (expensive) image item."""
        canvas.delete("box")
        if not st["box"] or st["img"] is None:
            return
        x0, y0, x1, y1 = st["box"]
        cx0, cy0 = to_canvas(x0, y0)
        cx1, cy1 = to_canvas(x1, y1)
        canvas.create_rectangle(cx0, cy0, cx1, cy1,
                                outline="#31c48d", width=3, tags="box")
        canvas.create_text(cx0 + 4, cy0 - 12, anchor="w",
                           text=f"{int(x1 - x0)} x {int(y1 - y0)} px "
                                f"(orig {int((x1 - x0) * st['ratio'])} x "
                                f"{int((y1 - y0) * st['ratio'])})",
                           fill="#31c48d", font=("Consolas", 10, "bold"), tags="box")

    def refresh_labels():
        u = current()
        done = records.get(u.unit_id, {})
        mark = ""
        if done.get("status") == "cropped":
            mark = "   [already cropped -- Enter overwrites]"
        elif done.get("status") == "skipped":
            mark = "   [previously skipped]"

        n_ph = len(u.photos)
        header.config(text=(
            f"{st['i'] + 1}/{len(units)}   {u.unit_id}   |   {u.address}"
            f"   |   {u.street_label}   unit {u.index_on_street} of {u.n_on_street}"
            f"   |   photo {st['photo_i'] + 1}/{max(n_ph, 1)}{mark}"
        ))

        left = f"prev: {u.prev_address}      next: {u.next_address}"
        if st["hint"]:
            hint = f"      HINT  C2={u.category}"
            if u.notes:
                hint += f"   M2={u.notes[:110]}"
            left += hint
        context.config(text=left)

        cropped = sum(1 for r in records.values() if r.get("status") == "cropped")
        photo = current_photo()
        status.config(text=(
            f"[Enter] save+next  [r] clear  [n/p] photo  [j/k] unit  [h] hint  "
            f"[s] skip  [f] fit  [wheel] zoom  [q] quit     "
            f"cropped {cropped}/{len(units)}     "
            f"{photo.name if photo else '-'}     {st['msg']}"
        ))

    def load_unit(reset_photo=True):
        u = current()
        if reset_photo:
            st["photo_i"] = 0
        st["box"] = None
        st["hint"] = False
        st["hint_used"] = False
        st["msg"] = ""

        path = current_photo()
        if path is None:
            st["img"] = None
            st["msg"] = "no photo listed for this unit"
        elif not path.exists():
            st["img"] = None
            st["msg"] = f"file not found: {path.name}"
        else:
            try:
                im, ow, oh, ratio = load_working_image(path)
                st["img"], st["orig_w"], st["orig_h"], st["ratio"] = im, ow, oh, ratio
            except Exception as exc:                     # noqa: BLE001
                st["img"] = None
                st["msg"] = f"cannot open {path.name}: {exc}"

        # pre-fill a previously saved box (stored in original coords)
        prev = records.get(u.unit_id)
        if prev and prev.get("status") == "cropped" and st["img"] is not None \
                and path is not None and prev.get("source_photo") == path.name:
            try:
                r = st["ratio"] or 1.0
                st["box"] = (float(prev["x0"]) / r, float(prev["y0"]) / r,
                             float(prev["x1"]) / r, float(prev["y1"]) / r)
            except (KeyError, ValueError, TypeError, ZeroDivisionError):
                pass

        fit()
        redraw()
        refresh_labels()

    # -- mouse ---------------------------------------------------------------
    def on_press(ev):
        if st["img"] is None:
            return
        st["drag"] = to_image(ev.x, ev.y)

    def on_move(ev):
        if st["drag"] is None or st["img"] is None:
            return
        x0, y0 = st["drag"]
        x1, y1 = to_image(ev.x, ev.y)
        img = st["img"]
        x0, x1 = sorted((max(0, min(x0, img.width)), max(0, min(x1, img.width))))
        y0, y1 = sorted((max(0, min(y0, img.height)), max(0, min(y1, img.height))))
        st["box"] = (x0, y0, x1, y1)
        draw_box()

    def on_release(_ev):
        st["drag"] = None
        refresh_labels()

    def on_pan_press(ev):
        st["pan"] = (ev.x, ev.y, st["offx"], st["offy"])

    def on_pan_move(ev):
        if st["pan"] is None:
            return
        sx, sy, ox, oy = st["pan"]
        st["offx"] = ox + (ev.x - sx)
        st["offy"] = oy + (ev.y - sy)
        redraw()

    def on_pan_release(_ev):
        st["pan"] = None

    def on_wheel(ev):
        if st["img"] is None:
            return
        delta = ev.delta if hasattr(ev, "delta") and ev.delta else (120 if ev.num == 4 else -120)
        factor = 1.15 if delta > 0 else 1 / 1.15
        ix, iy = to_image(ev.x, ev.y)
        st["scale"] = max(0.05, min(8.0, st["scale"] * factor))
        st["offx"] = ev.x - ix * st["scale"]
        st["offy"] = ev.y - iy * st["scale"]
        redraw()

    # -- actions -------------------------------------------------------------
    def save_and_next(_ev=None):
        u = current()
        box = st["box"]
        if st["img"] is None:
            st["msg"] = "no image -- use [s] to skip"
            refresh_labels()
            return
        if not box:
            st["msg"] = "draw a box first"
            refresh_labels()
            return
        x0, y0, x1, y1 = (int(round(v)) for v in box)
        if (x1 - x0) < MIN_BOX_PX or (y1 - y0) < MIN_BOX_PX:
            st["msg"] = f"box too small (min {MIN_BOX_PX}px)"
            refresh_labels()
            return

        path = current_photo()
        crop = st["img"].crop((x0, y0, x1, y1))          # crop in working space
        out = OUT_DIR / f"{u.unit_id}.jpg"
        crop.save(out, "JPEG", quality=JPEG_QUALITY)

        r = st["ratio"] or 1.0                            # record in original space
        ox0, oy0, ox1, oy1 = (int(round(v * r)) for v in (x0, y0, x1, y1))

        records[u.unit_id] = {
            "unit_id": u.unit_id,
            "street": u.street,
            "address_visible": u.address,
            "status": "cropped",
            "source_photo": path.name,
            "photo_index": st["photo_i"] + 1,
            "n_photos": len(u.photos),
            "x0": ox0, "y0": oy0, "x1": ox1, "y1": oy1,
            "img_w": st["orig_w"], "img_h": st["orig_h"],
            "work_w": st["img"].width, "work_h": st["img"].height,
            "crop_w": x1 - x0, "crop_h": y1 - y0,
            "hint_used": int(st["hint_used"]),
            "skip_reason": "",
            "crop_path": str(out.relative_to(HERE)),
            "timestamp": _dt.datetime.now().isoformat(timespec="seconds"),
        }
        write_manifest(records)
        advance(+1)

    def skip(_ev=None):
        u = current()
        reason = simpledialog.askstring("Skip unit",
                                        f"Reason for skipping {u.unit_id}:",
                                        parent=root) or "unspecified"
        records[u.unit_id] = {
            "unit_id": u.unit_id, "street": u.street, "address_visible": u.address,
            "status": "skipped",
            "source_photo": current_photo().name if current_photo() else "",
            "photo_index": st["photo_i"] + 1, "n_photos": len(u.photos),
            "x0": "", "y0": "", "x1": "", "y1": "",
            "img_w": "", "img_h": "", "work_w": "", "work_h": "",
            "crop_w": "", "crop_h": "",
            "hint_used": int(st["hint_used"]), "skip_reason": reason,
            "crop_path": "",
            "timestamp": _dt.datetime.now().isoformat(timespec="seconds"),
        }
        write_manifest(records)
        advance(+1)

    def advance(step):
        nxt = st["i"] + step
        if nxt >= len(units):
            cropped = sum(1 for r in records.values() if r.get("status") == "cropped")
            messagebox.showinfo("Done",
                                f"Reached the end.\n\n{cropped} crops written to:\n{OUT_DIR}")
            st["i"] = len(units) - 1
        else:
            st["i"] = max(0, nxt)
        load_unit()

    def clear_box(_ev=None):
        st["box"] = None
        st["msg"] = ""
        draw_box()
        refresh_labels()

    def next_photo(_ev=None):
        u = current()
        if len(u.photos) > 1:
            st["photo_i"] = (st["photo_i"] + 1) % len(u.photos)
            load_unit(reset_photo=False)

    def prev_photo(_ev=None):
        u = current()
        if len(u.photos) > 1:
            st["photo_i"] = (st["photo_i"] - 1) % len(u.photos)
            load_unit(reset_photo=False)

    def toggle_hint(_ev=None):
        st["hint"] = not st["hint"]
        if st["hint"]:
            st["hint_used"] = True
        refresh_labels()

    def quit_app(_ev=None):
        write_manifest(records)
        root.destroy()

    canvas.bind("<ButtonPress-1>", on_press)
    canvas.bind("<B1-Motion>", on_move)
    canvas.bind("<ButtonRelease-1>", on_release)
    canvas.bind("<ButtonPress-2>", on_pan_press)
    canvas.bind("<B2-Motion>", on_pan_move)
    canvas.bind("<ButtonRelease-2>", on_pan_release)
    canvas.bind("<MouseWheel>", on_wheel)
    canvas.bind("<Button-4>", on_wheel)
    canvas.bind("<Button-5>", on_wheel)
    canvas.bind("<Configure>", lambda e: (fit(), redraw()))

    root.bind("<Return>", save_and_next)
    root.bind("<space>", save_and_next)
    root.bind("r", clear_box)
    root.bind("n", next_photo)
    root.bind("p", prev_photo)
    root.bind("j", lambda e: advance(+1))
    root.bind("k", lambda e: advance(-1))
    root.bind("h", toggle_hint)
    root.bind("s", skip)
    root.bind("f", lambda e: (fit(), redraw()))
    root.bind("q", quit_app)
    root.bind("<Escape>", quit_app)
    root.protocol("WM_DELETE_WINDOW", quit_app)

    root.update_idletasks()
    load_unit()
    root.mainloop()


# ----------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description="HVCI shopfront crop tool")
    ap.add_argument("--check", action="store_true",
                    help="verify workbook, photo paths and dependencies, then exit")
    ap.add_argument("--pilot", type=int, metavar="N",
                    help="work on a stratified random sample of N units")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED,
                    help=f"random seed for --pilot (default {DEFAULT_SEED})")
    ap.add_argument("--street", metavar="PREFIX",
                    help="restrict to streets whose folder name starts with PREFIX, e.g. 04")
    ap.add_argument("--redo", nargs="+", metavar="UNIT_ID",
                    help="work only on the named units")
    ap.add_argument("--all", action="store_true",
                    help="include units already present in the manifest")
    args = ap.parse_args()

    units = load_units()

    if args.street:
        units = [u for u in units if u.street.startswith(args.street)]
    if args.redo:
        wanted = {u.replace("-", "_").upper() for u in args.redo}
        units = [u for u in units if u.unit_id.upper() in wanted]
    if args.pilot:
        units = stratified_sample(units, min(args.pilot, len(units)), args.seed)

    if args.check:
        sys.exit(run_check(units))

    if not args.all and not args.redo:
        done = {uid for uid, r in read_manifest().items() if r.get("status")}
        remaining = [u for u in units if u.unit_id not in done]
        if remaining:
            skipped = len(units) - len(remaining)
            if skipped:
                print(f"Resuming: {skipped} units already recorded, {len(remaining)} to go.")
            units = remaining
        else:
            print("All selected units already recorded. Use --all or --redo to revisit.")
            return

    if not units:
        sys.exit("No units selected.")

    print(f"Opening {len(units)} units. Crops -> {OUT_DIR}")
    run_gui(units)


if __name__ == "__main__":
    main()
