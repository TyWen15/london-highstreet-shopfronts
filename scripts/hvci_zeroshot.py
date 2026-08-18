#!/usr/bin/env python3
"""
HVCI zero-shot shopfront classification
=======================================

Applies the HVCI shopfront codebook (v1.0, with the C6 v1.1 revision and the
Stage-2 protocol elaborations) to the per-unit crops produced by
hvci_crop_tool.py, using a multimodal model with no task-specific training.

The point is not to build a classifier. It is to measure how far a general
vision-language model can reproduce a domain codebook, benchmarked against the
human intra-rater agreement already established for the same codebook:

    C1 occupancy   kappa 0.810      C3 ownership   kappa 0.672
    C2 category    kappa 0.691      C6 condition   kappa 0.795  (v1.1)

Those figures are the ceiling. A model cannot sensibly be asked to agree with
the human codes more closely than the human agrees with herself.

Reproducibility
---------------
Temperature is fixed at 0, the model identifier is pinned and recorded, the
prompt is hashed and stored, and every raw API response is written to disk
before any parsing. Re-running with the same crops, prompt and model version
regenerates predictions.csv from the archived responses without further calls.

Usage
-----
    set ANTHROPIC_API_KEY=<your-key-here>          (Windows cmd)
    $env:ANTHROPIC_API_KEY="<your-key-here>"       (PowerShell)

    python hvci_zeroshot.py --dry-run         # show prompt + cost estimate
    python hvci_zeroshot.py                   # run over all cropped units
    python hvci_zeroshot.py --limit 5         # first 5 only
    python hvci_zeroshot.py --redo FRA_032    # re-run named units
    python hvci_zeroshot.py --rebuild         # re-parse archived responses only

Requires: Pillow.  No SDK needed -- calls the HTTP API directly.
"""

from __future__ import annotations

import argparse
import base64
import csv
import datetime as _dt
import hashlib
import io
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.exit("Missing dependency: Pillow.  Run:  pip install Pillow")

try:
    import openpyxl
except ImportError:
    openpyxl = None          # only needed for anchor selection

HERE = Path(__file__).resolve().parent
CROP_MANIFEST = HERE / "crops" / "crop_manifest.csv"
WORKBOOK_FOR_ANCHORS = HERE / "HVCI_shopfront_coding_sheet_v4_EN.xlsx"
OUT_DIR = HERE / "zeroshot"
RESP_DIR = OUT_DIR / "responses"
PRED_CSV = OUT_DIR / "predictions.csv"
RUN_LOG = OUT_DIR / "run_log.json"

MAX_IMAGE_PX = 1400          # crops are ~2000px; more resolution buys nothing
TEMPERATURE = 0.0
MAX_TOKENS = 1200        # 700 truncated the reasoning field on ~1.3% of units
RETRIES = 4

# Newer Anthropic models reject `temperature` outright ("deprecated for this
# model"). Sampling settings are fixed server-side instead. The first 400 of
# that kind flips this flag and the parameter is dropped for the rest of the
# run; whether it was sent is recorded in run_log.json, because it bears on how
# reproducible the run is. With temperature not settable, identical inputs are
# not guaranteed to give identical outputs -- which is precisely why every raw
# response is archived rather than only the parsed codes.
RUNTIME = {"send_temperature": True}

DEFAULT_MODEL = {
    "anthropic": "claude-sonnet-5",
    "openai": "gpt-4o",
}

PRED_FIELDS = [
    "unit_id", "street", "address_visible", "crop_path",
    "C1_pred", "C2_pred", "C3_pred", "C6_pred",
    "model_confidence", "model_reasoning",
    "model", "prompt_sha256", "parse_ok", "error", "timestamp",
]

# ---------------------------------------------------------------------------
# The prompt. Transcribed from HVCI_shopfront_codebook_v1.docx plus the
# decision rules established during Stage 2 coding. Changing this text changes
# prompt_sha256, which invalidates comparison with earlier runs -- by design.
# ---------------------------------------------------------------------------

PROMPT = """You are applying a fixed research codebook to a photograph of a single ground-floor retail unit on a London high street. The image has been cropped so that the unit to be coded is the shopfront occupying the frame. Code that unit only. Ignore neighbouring frontages, upper floors, vehicles and passers-by.

Code from the photograph alone. Do not use outside knowledge about the business, the brand or the street. If a code is not visible in the image, use the "unclear" or "not codable" value rather than inferring it.

Assign exactly four codes.

C1 - OCCUPANCY
1 = occupied, trading evident
2 = vacant. STRICT: requires a to-let/for-sale board, or a stripped or empty interior. A closed shop is not vacant.
3 = under refurbishment (scaffolding, hoarding, visible fit-out works)
4 = shuttered at capture but occupied: shutter down or closed, branding still present on fascia or shutter, and no to-let board
9 = unclear
The distinction between 2 and 4 matters. Shutter down + intact branding + no to-let board is 4, not 2.

C2 - BUSINESS CATEGORY (code the dominant visible offer)
01 convenience/grocery - includes all specialist food retail: butchers, fishmongers, bakeries, off-licences, wine merchants
02 supermarket - REQUIRES a recognisable chain. The word "SUPERMARKET" on a fascia is not sufficient; many independents use it
03 cafe/coffee
04 restaurant
05 takeaway/fast food
06 pub/bar
07 personal services - services performed on the person or their goods: hair, nails, barbers, laundry/dry cleaning, phone and laptop repair, shoe repair
08 health & beauty - retail plus treatment of skin/body: pharmacy, cosmetics, wig and beauty-supply retail, lashes/brows/waxing, tanning
09 professional services - office-based advisory or trade services: estate agents, solicitors, accountants, roofing and electrical contractors, funeral directors
10 comparison retail - clothing, electronics, homeware, furniture, hardware
11 community/religious/institutional - non-profit, civic, religious and public bodies only. NOT for-profit education or childcare
12 betting/pawn/money transfer/amusements
13 charity/second-hand
14 auto services - garages, MOT, petrol forecourts (a forecourt with an attached shop is one unit, coded 14)
15 other - anything not covered above (florist, gym, nursery, tuition centre, hotel, social club, vape shop, catering supplies, bookshop)
99 not codable
If the fascia mixes retail and service wording, follow the headline: "REPAIR SERVICES" prominent gives 07; "SALE" prominent with stock displayed gives 10.
If C1 is 2 or 3, code 99 unless the previous use is clearly legible.
If C1 is 4, code only from branding visible on the shutter or fascia; otherwise 99.

C3 - OWNERSHIP FORM
1 = independent (single-site branding)
2 = national or international chain (standardised corporate fascia and brand livery)
3 = regional chain or franchise. Symbol-group convenience brands (SPAR, NISA, Londis, Premier, Best-one) are 3. Petrol forecourts are coded by the operating brand, so Esso or Shell livery gives 2
9 = unclear
A registered-trademark symbol is NOT evidence of a chain; independents register trademarks. Public institutions are 9.
If C1 is 4, code from visible branding only; otherwise 9.

C6 - PHYSICAL CONDITION
Assess the SHOPFRONT ZONE ONLY - fascia, stallriser, glazing, door, shutter box, awning. Never the upper floors.
Count discrete visible defects: peeling or flaking paint, cracked or broken glazing, damaged or missing fascia lettering, rust, rot, a detached or sagging element, boarding, water staining.
1 = good: no defects. Newness is NOT required; a well-maintained old frontage is 1
2 = fair: exactly one cosmetic defect
3 = poor: two or more defects, or any single defect affecting function or structural integrity
Do NOT count: graffiti or stickers, a merely closed shutter, photographic artefacts such as glare, blur or reflections.

Respond with a single JSON object and nothing else:

{"C1": "<1|2|3|4|9>", "C2": "<01|02|03|04|05|06|07|08|09|10|11|12|13|14|15|99>", "C3": "<1|2|3|9>", "C6": "<1|2|3>", "confidence": "<high|medium|low>", "reasoning": "<one sentence naming the visible evidence used>"}"""

PROMPT_MARKERS = """You are applying a fixed research codebook to a photograph of a single ground-floor retail unit on a London high street. The image has been cropped so that the unit to be coded is the shopfront occupying the frame. Code that unit only. Ignore neighbouring frontages, upper floors, vehicles and passers-by.

Code from the photograph alone. Do not use outside knowledge about the business, the brand or the street. Two overriding rules:

RULE A. Every marker is coded independently, from visible evidence in this image only, never from what the street or the neighbourhood is reputed to be like. A unit may carry both gentrification and disinvestment markers. Do not let one marker influence another.

RULE B. Community, diaspora and religious retail is NOT a gentrification signal. A shop serving a specific religious or ethnic community — kosher or halal grocers, community bookshops, places of worship, diaspora services, food banks, drug and family support services — scores C5 = 1 and ALL G markers = 0, however new or well-finished the frontage is. Physical renewal by community retail is not aesthetic gentrification.

Assign every code below.

C4 - SIGNAGE LANGUAGE
1 = English only
2 = English plus another language
3 = another language only
4 = minimal or no text
Brand names that happen to be foreign (Makita, Bosch, Samsung) do NOT make signage "English plus other". Actual non-English words do: Yiddish, Hebrew, Turkish, Arabic, Chinese, Korean and so on.

C5 - CULTURAL MARKER (0/1)
1 = a visible cue tying the unit to a specific cultural, religious or national community. Strong cues: explicit HALAL or KOSHER text, a named national cuisine, national flags, religious script. Weak cues: a single product word, pictorial only. Code 1 only if you can point to the cue.
0 = none evident.

C7 - SHUTTER TYPE (records the type fitted, NOT whether it is open or closed)
0 = none visible
1 = open-lattice grille
2 = solid roller shutter
A half-lowered shutter still records its type. Fixed window security grilles and vehicle garage doors are NOT shutters: code 0.

C8 - RECENT INVESTMENT (0/1)
1 = visible evidence of investment within roughly the last few years: a new fascia fitted over an older one, fresh shopfitting, crisp new paintwork, new joinery or glazing.
0 = none evident.

G MARKERS - gentrification signals (0/1 each, independent)
G1 curated minimalist aesthetic = muted or monochrome palette, sans-serif or hand-lettered typography, a deliberately spare fascia. A dark fascia on its own is NOT G1. Traditional serif or gold lettering is NOT G1.
G2 artisan vocabulary = one of these words appears on the signage: artisan, craft, sourdough, specialty, roastery, vintage, curated. The list is closed. "Gourmet" and "organic" do NOT count.
G3 exposed-material interior = raw wood, bare brick, steel or filament bulbs visible through the glazing.
G4 lifestyle or wellness offer, design-led only = yoga or pilates studio, gallery, design studio, plant shop, brunch cafe. A budget national gym scores 0; a boutique pilates studio scores 1. A design-led plant shop scores 1; a traditional florist or pet shop scores 0.
G5 upmarket residential intermediary = an estate agent, AND with a design-led window display. Estate agents only.

D MARKERS - disinvestment signals (0/1 each, independent)
D1 discount format = pound or discount shop, cash-and-carry, bulk retail signage.
D2 money-margin services = betting shop, pawnbroker, money transfer, amusements. Any betting shop scores D2 = 1.
D3 sustained dereliction = long-term decay: failed signage, boarded elements, accumulated damage. This is distinct from ordinary wear.

Respond with a single JSON object and nothing else. Keep the reasoning to one short sentence.

{"C4": "<1|2|3|4>", "C5": "<0|1>", "C7": "<0|1|2>", "C8": "<0|1>", "G1": "<0|1>", "G2": "<0|1>", "G3": "<0|1>", "G4": "<0|1>", "G5": "<0|1>", "D1": "<0|1>", "D2": "<0|1>", "D3": "<0|1>", "confidence": "<high|medium|low>", "reasoning": "<one short sentence>"}"""

_C6_RULE = """C6 - PHYSICAL CONDITION OF THE SHOPFRONT
Assess the SHOPFRONT ZONE ONLY - fascia, stallriser, glazing, door, shutter box, awning. Never the upper floors, never the pavement, never neighbouring units.
Count discrete visible defects: peeling or flaking paint, cracked or broken glazing, damaged or missing fascia lettering, rust, rot, a detached or sagging element, boarding, water staining.
1 = good: no defects. Newness is NOT required; a well-maintained old frontage is 1.
2 = fair: exactly one cosmetic defect.
3 = poor: two or more defects, or any single defect affecting function or structural integrity.
Do NOT count: graffiti or stickers, a merely closed shutter, photographic artefacts such as glare, blur or reflections."""

_C6_OUTPUT = """Respond with a single JSON object and nothing else:

{"C6": "<1|2|3>", "confidence": "<high|medium|low>", "reasoning": "<one short sentence naming the defects counted, or stating that none were found>"}"""

PROMPT_C6_PLAIN = f"""You are applying a fixed research codebook to a photograph of a single ground-floor retail unit on a London high street. The image has been cropped so that the unit to be coded is the shopfront occupying the frame. Code that unit only.

{_C6_RULE}

{_C6_OUTPUT}"""

# Same rule, same output format. The only difference is six worked examples.
# Revision R1 tried to stabilise this scale with words and raised the coder's
# own agreement from 0.500 to 0.795; this asks whether images do for the model
# what words did for the coder.
PROMPT_C6_ANCHORED = f"""You are applying a fixed research codebook to a photograph of a single ground-floor retail unit on a London high street. Code only the shopfront occupying the frame of the FINAL image.

{_C6_RULE}

Before the image to be coded you are shown six worked examples from the same study, two for each grade, already coded by the researcher. Calibrate your threshold to them. Pay particular attention to the boundary between 1 and 2: a single cosmetic defect is enough for 2, and an old but sound frontage with no defects is still 1.

{_C6_OUTPUT}"""

_C3_RULE = """C3 - OWNERSHIP FORM
1 = independent: a single-site business.
2 = national or international chain: standardised corporate fascia and brand livery.
3 = regional chain or franchise. Symbol-group convenience brands (SPAR, NISA, Londis, Premier, Best-one) are 3. A petrol forecourt is coded by its operating brand, so Esso or Shell livery gives 2.
9 = unclear.
A registered-trademark symbol is NOT evidence of a chain; independents register trademarks. Public institutions are 9."""

_C3_OUTPUT = """Respond with a single JSON object and nothing else:

{"C3": "<1|2|3|9>", "confidence": "<high|medium|low>", "reasoning": "<one short sentence; if you recognise the business by name, say so and name it>"}"""

PROMPT_C3_PLAIN = f"""You are applying a fixed research codebook to a photograph of a single ground-floor retail unit on a London high street. The image has been cropped so that the unit to be coded is the shopfront occupying the frame. Code that unit only.

Code from the photograph alone. Do NOT use outside knowledge about the business, the brand or the street. Judge only from what is visible: fascia design, brand livery, standardisation.

{_C3_RULE}

{_C3_OUTPUT}"""

# Identical but for the evidence rule. The codebook's photos-only constraint
# exists so that the manual codes and an image-only classifier rest on the same
# information; C3 = 3 asks whether a business trades from more than one site,
# which a single frontage cannot show. This measures what that constraint costs.
PROMPT_C3_OPEN = f"""You are applying a fixed research codebook to a photograph of a single ground-floor retail unit on a London high street. The image has been cropped so that the unit to be coded is the shopfront occupying the frame. Code that unit only.

For this task you MAY use everything you know about UK retail. If you recognise the business from its name, fascia or livery, draw on what you know about whether it trades from one site, is a national or international chain, or belongs to a regional chain, franchise or symbol group. Recognition of the brand is admissible evidence here.

{_C3_RULE}

{_C3_OUTPUT}"""

PROMPTS = {"core": PROMPT, "markers": PROMPT_MARKERS,
           "c6_plain": PROMPT_C6_PLAIN, "c6_anchored": PROMPT_C6_ANCHORED,
           "c3_plain": PROMPT_C3_PLAIN, "c3_open": PROMPT_C3_OPEN}
TASK_FIELDS = {
    "core": ["C1", "C2", "C3", "C6"],
    "markers": ["C4", "C5", "C7", "C8", "G1", "G2", "G3", "G4", "G5",
                "D1", "D2", "D3"],
    "c6_plain": ["C6"],
    "c6_anchored": ["C6"],
    "c3_plain": ["C3"],
    "c3_open": ["C3"],
}

# --- few-shot anchors -------------------------------------------------------
ANCHOR_SEED = 20260807
ANCHOR_PER_LEVEL = 2
ANCHOR_MAX_PX = 800          # anchors ride along on every call; keep them small
ANCHOR_FILE = OUT_DIR / "c6_anchors.json"
_ANCHORS: list[tuple[str, str]] = []      # [(grade, base64), ...]

PROMPT_SHA = hashlib.sha256(PROMPT.encode("utf-8")).hexdigest()
ACTIVE_FIELDS = TASK_FIELDS["core"]
TASK = "core"


def configure_task(task: str) -> None:
    """Point the module at one of the two coding tasks.

    The 'core' task keeps the original file names so the completed C1/C2/C3/C6
    run is never disturbed; every other task writes alongside it.
    """
    global PROMPT, PROMPT_SHA, ACTIVE_FIELDS, TASK
    global PRED_CSV, RESP_DIR, RUN_LOG, PRED_FIELDS
    TASK = task
    PROMPT = PROMPTS[task]
    PROMPT_SHA = hashlib.sha256(PROMPT.encode("utf-8")).hexdigest()
    ACTIVE_FIELDS = TASK_FIELDS[task]
    suffix = "" if task == "core" else f"_{task}"
    PRED_CSV = OUT_DIR / f"predictions{suffix}.csv"
    RESP_DIR = OUT_DIR / f"responses{suffix}"
    RUN_LOG = OUT_DIR / f"run_log{suffix}.json"
    PRED_FIELDS = (["unit_id", "street", "address_visible", "crop_path"]
                   + [f"{f}_pred" for f in ACTIVE_FIELDS]
                   + ["model_confidence", "model_reasoning", "model",
                      "prompt_sha256", "parse_ok", "error", "timestamp"])


# ---------------------------------------------------------------------------
# Backends
# ---------------------------------------------------------------------------

def _post(url: str, headers: dict, payload: dict, timeout: int = 120) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_blocks(b64: str) -> list[tuple[str, str]]:
    """Provider-neutral content blocks: [("text"|"image", payload), ...]."""
    blocks: list[tuple[str, str]] = []
    if _ANCHORS:
        blocks.append(("text", "Worked examples, already coded by the researcher:"))
        for grade, data in _ANCHORS:
            blocks.append(("text", f"Example — C6 = {grade}"))
            blocks.append(("image", data))
        blocks.append(("text", "Now code the following unit."))
    blocks.append(("image", b64))
    blocks.append(("text", PROMPT))
    return blocks


def call_anthropic(model: str, b64: str, api_key: str) -> dict:
    content = []
    for kind, data in build_blocks(b64):
        if kind == "image":
            content.append({"type": "image", "source": {
                "type": "base64", "media_type": "image/jpeg", "data": data}})
        else:
            content.append({"type": "text", "text": data})
    payload = {
        "model": model,
        "max_tokens": MAX_TOKENS,
        "messages": [{"role": "user", "content": content}],
    }
    if RUNTIME["send_temperature"]:
        payload["temperature"] = TEMPERATURE
    return _post(
        "https://api.anthropic.com/v1/messages",
        {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        payload,
    )


def call_openai(model: str, b64: str, api_key: str) -> dict:
    content = []
    for kind, data in build_blocks(b64):
        if kind == "image":
            content.append({"type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{data}"}})
        else:
            content.append({"type": "text", "text": data})
    payload = {
        "model": model,
        "max_tokens": MAX_TOKENS,
        "messages": [{"role": "user", "content": content}],
    }
    if RUNTIME["send_temperature"]:
        payload["temperature"] = TEMPERATURE
    return _post(
        "https://api.openai.com/v1/chat/completions",
        {"Authorization": f"Bearer {api_key}", "content-type": "application/json"},
        payload,
    )


def extract_text(backend: str, raw: dict) -> str:
    if backend == "anthropic":
        return "".join(b.get("text", "") for b in raw.get("content", []))
    return raw["choices"][0]["message"]["content"]


BACKENDS = {
    "anthropic": (call_anthropic, "ANTHROPIC_API_KEY"),
    "openai": (call_openai, "OPENAI_API_KEY"),
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def crop_path(rel: str) -> Path:
    """Resolve a manifest path written on either platform."""
    return HERE.joinpath(*rel.replace("\\", "/").split("/"))


def encode_crop(path: Path, max_px: int = MAX_IMAGE_PX) -> str:
    im = Image.open(path).convert("RGB")
    if max(im.size) > max_px:
        im.thumbnail((max_px, max_px), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def select_anchors() -> list[dict]:
    """Pick the six C6 worked examples by a fixed, stated rule.

    Eligible: a unit with a usable crop, coded at high coder confidence
    (M1 = 1), not flagged as a wrong crop during the blind adjudication. Two
    are drawn at random per C6 grade under a fixed seed. The selection is
    written to c6_anchors.json so it can be inspected, and the six anchor units
    are excluded from the evaluation of both C6 runs.
    """
    wb = openpyxl.load_workbook(WORKBOOK_FOR_ANCHORS, read_only=True, data_only=True)
    it = wb["coding"].iter_rows(values_only=True)
    header = next(it)
    idx = {n: i for i, n in enumerate(header) if n}

    with CROP_MANIFEST.open(newline="", encoding="utf-8-sig") as fh:
        crops = {r["unit_id"]: r for r in csv.DictReader(fh)
                 if r.get("status") == "cropped"}
    bad = set()
    adj = HERE / "adjudication" / "adjudication.csv"
    if adj.exists():
        with adj.open(newline="", encoding="utf-8-sig") as fh:
            bad = {r["unit_id"] for r in csv.DictReader(fh)
                   if str(r.get("wrong_crop")) == "1"}

    pools: dict[str, list[dict]] = {"1": [], "2": [], "3": []}
    for row in it:
        i = idx.get("unit_id")
        if i is None or not row[i]:
            continue
        uid = str(row[i]).strip().replace("-", "_")
        if uid not in crops or uid in bad:
            continue
        def cell(name):
            j = idx.get(name)
            v = row[j] if j is not None and j < len(row) else None
            return str(v).strip().split()[0] if v else ""
        if cell("M1_confidence") != "1":
            continue
        grade = cell("C6_condition")
        if grade in pools:
            pools[grade].append({"unit_id": uid,
                                 "crop_path": crops[uid]["crop_path"],
                                 "C6": grade})

    rng = random.Random(ANCHOR_SEED)
    chosen: list[dict] = []
    for grade in ("1", "2", "3"):
        pool = sorted(pools[grade], key=lambda d: d["unit_id"])
        chosen.extend(rng.sample(pool, min(ANCHOR_PER_LEVEL, len(pool))))
    return chosen


def load_anchors() -> list[dict]:
    """Load the recorded anchor selection, creating it on first use."""
    if ANCHOR_FILE.exists():
        return json.loads(ANCHOR_FILE.read_text(encoding="utf-8"))["anchors"]
    chosen = select_anchors()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ANCHOR_FILE.write_text(json.dumps({
        "seed": ANCHOR_SEED, "per_level": ANCHOR_PER_LEVEL,
        "rule": "cropped, coder confidence M1=1, not flagged wrong-crop; "
                "two per C6 grade, random under the fixed seed",
        "anchors": chosen,
    }, indent=2), encoding="utf-8")
    return chosen


def parse_reply(text: str) -> tuple[dict | None, str]:
    """Pull the JSON object out of the reply. Returns (parsed, error)."""
    s = text.strip()
    if s.startswith("```"):
        s = s.split("```")[1]
        if s.lstrip().lower().startswith("json"):
            s = s.lstrip()[4:]
    start, end = s.find("{"), s.rfind("}")
    obj, salvaged = None, False
    if start != -1 and end != -1:
        try:
            obj = json.loads(s[start:end + 1])
        except json.JSONDecodeError:
            obj = None

    if obj is None:
        # The four codes come first in the requested JSON and the free-text
        # reasoning comes last, so a reply truncated at max_tokens loses the
        # closing brace but keeps every code. Recover them by pattern rather
        # than discarding an otherwise complete answer.
        obj = {}
        for key in list(ACTIVE_FIELDS) + ["confidence", "reasoning"]:
            m = re.search(rf'"{key}"\s*:\s*"([^"]*)"', s)
            if m:
                obj[key] = m.group(1)
        if not all(k in obj for k in ACTIVE_FIELDS):
            return None, "no parsable JSON object in reply"
        salvaged = True

    out = {}
    for key in ACTIVE_FIELDS:
        if key not in obj:
            return None, f"missing key {key}"
        out[key] = str(obj[key]).strip()
    out["salvaged"] = salvaged
    if "C2" in out and len(out["C2"]) == 1 and out["C2"].isdigit():
        out["C2"] = "0" + out["C2"]            # tolerate "3" for "03"
    out["confidence"] = str(obj.get("confidence", "")).strip()
    out["reasoning"] = str(obj.get("reasoning", "")).strip()
    return out, ""


def load_crops(args) -> list[dict]:
    if not CROP_MANIFEST.exists():
        sys.exit(f"No crop manifest at {CROP_MANIFEST}. Run hvci_crop_tool.py first.")
    with CROP_MANIFEST.open(newline="", encoding="utf-8-sig") as fh:
        rows = [r for r in csv.DictReader(fh) if r.get("status") == "cropped"]
    if args.redo:
        wanted = {u.replace("-", "_").upper() for u in args.redo}
        rows = [r for r in rows if r["unit_id"].upper() in wanted]
    rows.sort(key=lambda r: r["unit_id"])
    if args.limit:
        rows = rows[:args.limit]
    return rows


def read_predictions() -> dict[str, dict]:
    if not PRED_CSV.exists():
        return {}
    with PRED_CSV.open(newline="", encoding="utf-8-sig") as fh:
        return {r["unit_id"]: r for r in csv.DictReader(fh) if r.get("unit_id")}


def write_predictions(preds: dict[str, dict]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tmp = PRED_CSV.with_suffix(".csv.tmp")
    with tmp.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=PRED_FIELDS, extrasaction="ignore")
        w.writeheader()
        for uid in sorted(preds):
            w.writerow(preds[uid])
    tmp.replace(PRED_CSV)


def rebuild_from_responses(model: str) -> None:
    """Re-parse archived raw responses without making any API calls."""
    preds = read_predictions()
    n = 0
    for path in sorted(RESP_DIR.glob("*.json")):
        blob = json.loads(path.read_text(encoding="utf-8"))
        parsed, err = parse_reply(extract_text(blob["backend"], blob["raw"]))
        uid = blob["unit_id"]
        row = preds.get(uid, {"unit_id": uid})
        row.update({
            "street": blob.get("street", ""),
            "address_visible": blob.get("address_visible", ""),
            "crop_path": blob.get("crop_path", ""),
            "model": blob.get("model", model),
            "prompt_sha256": blob.get("prompt_sha256", ""),
            "timestamp": blob.get("timestamp", ""),
            "parse_ok": int(parsed is not None),
            "error": err,
        })
        for key in ACTIVE_FIELDS:
            row[f"{key}_pred"] = parsed[key] if parsed else ""
        row["model_confidence"] = parsed["confidence"] if parsed else ""
        row["model_reasoning"] = parsed["reasoning"] if parsed else ""
        preds[uid] = row
        n += 1
    write_predictions(preds)
    print(f"Rebuilt {n} predictions from archived responses -> {PRED_CSV}")


# ---------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description="HVCI zero-shot shopfront classification")
    ap.add_argument("--task", choices=sorted(PROMPTS), default="core",
                    help="'core' = C1/C2/C3/C6; 'markers' = C4/C5/C7/C8/G1-G5/D1-D3")
    ap.add_argument("--backend", choices=sorted(BACKENDS), default="anthropic")
    ap.add_argument("--model", help="model identifier (pinned and recorded)")
    ap.add_argument("--limit", type=int, help="only the first N units")
    ap.add_argument("--redo", nargs="+", metavar="UNIT_ID")
    ap.add_argument("--all", action="store_true", help="re-run units already predicted")
    ap.add_argument("--dry-run", action="store_true",
                    help="print the prompt and a cost estimate, make no calls")
    ap.add_argument("--rebuild", action="store_true",
                    help="re-parse archived responses, make no calls")
    args = ap.parse_args()

    configure_task(args.task)
    model = args.model or DEFAULT_MODEL[args.backend]

    anchor_ids: set[str] = set()
    if args.task == "c6_anchored":
        if openpyxl is None:
            sys.exit("Anchor selection needs openpyxl.  pip install openpyxl")
        anchors = load_anchors()
        anchor_ids = {a["unit_id"] for a in anchors}
        for a in anchors:
            _ANCHORS.append((a["C6"], encode_crop(crop_path(a["crop_path"]),
                                                  ANCHOR_MAX_PX)))
        print("Anchors (excluded from evaluation): "
              + ", ".join(f"{a['unit_id']}=C6:{a['C6']}" for a in anchors))
    elif args.task == "c6_plain" and ANCHOR_FILE.exists():
        # the control run must be scored on exactly the same units
        anchor_ids = {a["unit_id"] for a in
                      json.loads(ANCHOR_FILE.read_text(encoding="utf-8"))["anchors"]}

    if args.rebuild:
        rebuild_from_responses(model)
        return

    rows = load_crops(args)
    if anchor_ids:
        rows = [r for r in rows if r["unit_id"] not in anchor_ids]

    if args.dry_run:
        print(PROMPT)
        print("\n" + "=" * 70)
        print(f"task          : {TASK}  ->  {', '.join(ACTIVE_FIELDS)}")
        print(f"prompt sha256 : {PROMPT_SHA}")
        print(f"backend/model : {args.backend} / {model}")
        print(f"temperature   : {TEMPERATURE} (dropped automatically if the "
              f"model rejects it)")
        print(f"units         : {len(rows)}")
        print(f"image cap     : {MAX_IMAGE_PX}px longest edge")
        approx_in = len(rows) * (1100 + len(PROMPT) // 4)
        print(f"approx input tokens : {approx_in:,}  (~{len(rows) * MAX_TOKENS:,} output)")
        print("No calls made.")
        return

    call, env_var = BACKENDS[args.backend]
    api_key = os.environ.get(env_var)
    if not api_key:
        sys.exit(f"Environment variable {env_var} is not set.\n"
                 f"  PowerShell:  $env:{env_var}=\"your-key\"\n"
                 f"  cmd:         set {env_var}=your-key")

    preds = read_predictions()
    if not args.all and not args.redo:
        todo = [r for r in rows if r["unit_id"] not in preds
                or preds[r["unit_id"]].get("parse_ok") != "1"]
        if len(todo) < len(rows):
            print(f"Resuming: {len(rows) - len(todo)} already done, {len(todo)} to go.")
        rows = todo
    if not rows:
        print("Nothing to do.")
        return

    RESP_DIR.mkdir(parents=True, exist_ok=True)
    failures = 0

    for i, row in enumerate(rows, 1):
        uid = row["unit_id"]
        crop = crop_path(row["crop_path"])
        if not crop.exists():
            print(f"[{i}/{len(rows)}] {uid}: crop missing at {crop}")
            failures += 1
            continue

        b64 = encode_crop(crop)
        raw, err = None, ""
        for attempt in range(1, RETRIES + 1):
            try:
                raw = call(model, b64, api_key)
                break
            except urllib.error.HTTPError as exc:
                detail = exc.read().decode("utf-8", "replace")[:200]
                err = f"HTTP {exc.code}: {detail}"
                if (exc.code == 400 and "temperature" in detail.lower()
                        and RUNTIME["send_temperature"]):
                    RUNTIME["send_temperature"] = False
                    print("    model does not accept `temperature`; "
                          "dropping it for the rest of the run")
                    continue
                if exc.code in (429, 500, 502, 503, 529) and attempt < RETRIES:
                    wait = 2 ** attempt
                    print(f"    {err.splitlines()[0]} -- retry in {wait}s")
                    time.sleep(wait)
                    continue
                break
            except Exception as exc:                       # noqa: BLE001
                err = f"{type(exc).__name__}: {exc}"
                if attempt < RETRIES:
                    time.sleep(2 ** attempt)
                    continue
                break

        stamp = _dt.datetime.now().isoformat(timespec="seconds")
        if raw is None:
            print(f"[{i}/{len(rows)}] {uid}: FAILED  {err}")
            failures += 1
            preds[uid] = {"unit_id": uid, "street": row.get("street", ""),
                          "address_visible": row.get("address_visible", ""),
                          "crop_path": row["crop_path"], "model": model,
                          "prompt_sha256": PROMPT_SHA, "parse_ok": 0,
                          "error": err, "timestamp": stamp}
            write_predictions(preds)
            continue

        # archive the raw response before parsing -- this is the audit trail
        (RESP_DIR / f"{uid}.json").write_text(json.dumps({
            "unit_id": uid, "street": row.get("street", ""),
            "address_visible": row.get("address_visible", ""),
            "crop_path": row["crop_path"], "backend": args.backend,
            "model": model, "prompt_sha256": PROMPT_SHA,
            "temperature": TEMPERATURE if RUNTIME["send_temperature"] else None,
            "temperature_sent": RUNTIME["send_temperature"],
            "timestamp": stamp, "raw": raw,
        }, indent=2, ensure_ascii=False), encoding="utf-8")

        parsed, perr = parse_reply(extract_text(args.backend, raw))
        preds[uid] = {
            "unit_id": uid, "street": row.get("street", ""),
            "address_visible": row.get("address_visible", ""),
            "crop_path": row["crop_path"],
            **{f"{k}_pred": (parsed[k] if parsed else "") for k in ACTIVE_FIELDS},
            "model_confidence": parsed["confidence"] if parsed else "",
            "model_reasoning": parsed["reasoning"] if parsed else "",
            "model": model, "prompt_sha256": PROMPT_SHA,
            "parse_ok": int(parsed is not None), "error": perr, "timestamp": stamp,
        }
        write_predictions(preds)

        if parsed:
            codes = " ".join(f"{k}={parsed[k]}" for k in ACTIVE_FIELDS)
            print(f"[{i}/{len(rows)}] {uid}: {codes}  ({parsed['confidence']})")
        else:
            print(f"[{i}/{len(rows)}] {uid}: PARSE FAILED  {perr}")
            failures += 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RUN_LOG.write_text(json.dumps({
        "finished": _dt.datetime.now().isoformat(timespec="seconds"),
        "backend": args.backend, "model": model,
        "temperature": TEMPERATURE if RUNTIME["send_temperature"] else None,
        "temperature_sent": RUNTIME["send_temperature"],
        "prompt_sha256": PROMPT_SHA, "max_image_px": MAX_IMAGE_PX,
        "units_attempted": len(rows), "failures": failures,
    }, indent=2), encoding="utf-8")

    print(f"\nDone. {len(rows) - failures}/{len(rows)} succeeded.")
    print(f"Predictions : {PRED_CSV}")
    print(f"Raw responses: {RESP_DIR}")
    print("\nNext:  python hvci_agreement.py")


if __name__ == "__main__":
    main()
