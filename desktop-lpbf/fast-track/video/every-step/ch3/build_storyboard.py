#!/usr/bin/env python3
"""Chapter 3 of the every-step video (issue 476), v2: assembly, step by step, S1 -> S2 -> FT-0 -> FT-1 as the design
stands on 2026-12-18 (V2.md).

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch3/build_storyboard.py

Writes storyboard.json next to this file. v1's builder, updated: what is still true is kept, what the design changed
is changed, what FT-1 no longer has now is shown once as "later", and what is new is added. Every count, tool and
torque on screen is read here from a file:

  * the build order, tools, fasteners and torques: open PR 498's patched copy of video v4's procedure.yaml (every v4
    step keeps its ID; 56 new steps with a letter after the step they follow; a torque, its label and its torque tool
    on every fastener step), with PR 498's fasteners/ folder (torques.csv, schedule.csv, holes.csv, ch3-banners.csv,
    out/check.json, out/render-gate.json) and its patched v4 check files;
  * where each v4 step is in v4's 720p chapter MP4s: the base's video/v4/out/timeline.json (the clips are cut there;
    PR 498's new steps have no render, and v4's render still shows round 3's parts where #409 changed them);
  * the screw drive, the three build modules, the Ø57 port and the bench opening: open PR 562's build-modules/
    (README.md, modules.json, cad/out/fit.json, its CAD renders) and this chapter's own stills of its CAD model
    (render_stills.py);
  * what is bought now and what waits: the base's budget-35k/ (out/later.csv, out/summary.json) and PR 562's re-run;
  * the scan controller's enclosure: the base's control/scan-controller/enclosure/ (out/enclosure_bom.csv,
    out/clash.json, img/); the piston and hopper board: control/custom-pcbs/;
  * the cross-flow nozzle: README §3.4 and analysis/out/cfd/.

Narration and headings are written here by hand; the numbers in them come from the same files. The per-beat "Time"
is an allowance (ALLOW below), tagged estimate. Large scratch files go to /tmp/es/ch3/.
"""
from __future__ import annotations

import collections
import csv
import json
import re
import shutil
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
REL = HERE.relative_to(ROOT)
V4 = Path("desktop-lpbf/fast-track/video/v4")
FT = Path("desktop-lpbf/fast-track")
ASSET = REL / "assets"

sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import es  # noqa: E402
import draw_v21  # noqa: E402

draw_v21.main()                                     # v2.1's drawn cards (dump, hookup, head tilt, discs), ~3 s


def prf(pr: int, rel: str) -> Path:
    """A file on open PR `pr` at its pinned head (es.OPEN_PRS)."""
    return es.pr_file(pr, rel)


def rx(text: str, pat: str, grp=1) -> str:
    m = re.search(pat, text, re.S)
    assert m, f"not found: {pat}"
    return m.group(grp)


# ------------------------------------------------------------------------------------------- open PR 498
F498 = "desktop-lpbf/fast-track/fasteners/"
PROC = yaml.safe_load(prf(498, str(V4 / "procedure.yaml")).read_text())
STEPS = [s for s in PROC["steps"] if s["stage"] in ("S1", "S2", "FT-0", "FT-1")]
BY_ID = {s["id"]: s for s in STEPS}
ORDER = [s["id"] for s in STEPS]
CHECK = json.loads(prf(498, str(V4 / "out/check.json")).read_text())
GATE = json.loads(prf(498, str(V4 / "out/gate.json")).read_text())
TORQ = list(csv.DictReader(open(prf(498, F498 + "torques.csv"), encoding="utf-8")))
SCHED = list(csv.DictReader(open(prf(498, F498 + "schedule.csv"), encoding="utf-8")))
JOINT = {r["joint_id"]: r for r in SCHED}
HOLES498 = list(csv.DictReader(open(prf(498, F498 + "holes.csv"), encoding="utf-8")))
FCHECK = json.loads(prf(498, F498 + "out/check.json").read_text())
RGATE = json.loads(prf(498, F498 + "out/render-gate.json").read_text())
R498 = prf(498, F498 + "README.md").read_text()

# ------------------------------------------------------------------------------------------- the base
TL = json.loads((ROOT / V4 / "out/timeline.json").read_text())
WHERE = {}                                          # step id -> (v4 chapter, t0, t1)
for ch, c in TL.items():
    for e in c["ev"]:
        if e.get("id"):
            WHERE[e["id"]] = (int(ch), float(e["t0"]), float(e["t1"]))
ACCESS = json.loads((ROOT / V4 / "out/access_known.json").read_text())
PARTS = {r["id"]: r for r in csv.DictReader(open(ROOT / FT / "parts.csv", encoding="utf-8"))}
LATER = {r["key"]: r for r in csv.DictReader(open(ROOT / FT / "budget-35k/out/later.csv", encoding="utf-8"))}
ENCL = ROOT / FT / "control/scan-controller/enclosure"
ENC_BOM = list(csv.DictReader(open(ENCL / "out/enclosure_bom.csv", encoding="utf-8")))
ENC_CLASH = json.loads((ENCL / "out/clash.json").read_text())

# ------------------------------------------------------------------------------------------- open PR 562
B562 = "desktop-lpbf/fast-track/build-modules/"
FIT = json.loads(prf(562, B562 + "cad/out/fit.json").read_text())
MODJ = json.loads(prf(562, B562 + "out/modules.json").read_text())
BMR = prf(562, B562 + "README.md").read_text()
SUM562 = json.loads(prf(562, "desktop-lpbf/fast-track/budget-35k/out/summary.json").read_text())
# v2.1: the cap after the Dec 18 orders (check.py, Dec 19), as PR 294 records it
SUM21 = json.loads(es.base_file(str(FT / "budget-35k/out/summary.json")).read_text())
SUMB = json.loads((ROOT / FT / "budget-35k/out/summary.json").read_text())
BUD = (ROOT / FT / "budget-35k/README.md").read_text()
_thr = r"(\d+) N usable against the T3 bed's (\d+(?:\.\d+)?)"
THRUST = rx(BUD, _thr)
THRUST_X = round(int(THRUST) / float(rx(BUD, _thr, 2)))
KIT_COST = rx(R498, r"(about \$[\d,]+) \(estimate\)")


def md_table(text: str, after: str) -> list[list[str]]:
    """The first Markdown table after the line `after`: its rows as lists of cells (header first)."""
    s = text.split(after, 1)[1]
    rows = []
    for ln in s.splitlines():
        ln = ln.strip()
        if ln.startswith("|"):
            cells = [c.strip() for c in ln.strip("|").split("|")]
            if all(re.fullmatch(r":?-+:?", c) for c in cells if c):
                continue
            rows.append(cells)
        elif rows:
            break
    return rows


SWAPS = md_table(BMR, "### What swaps")                  # rows: bore, plate, stroke, builds, heaters, gas, ...
SWAP = {r[0]: r[1:] for r in SWAPS[1:]}
PIECES = md_table(BMR, "<!-- BEGIN pieces -->")
PIECE = {r[0]: r for r in PIECES[1:]}
_swap_txt = BMR.split("### The swap", 1)[1].split("###", 1)[0]
SWAP_STEPS = re.findall(r"^\d+\. \*\*(.+?)\*\*", _swap_txt, re.M)
SWAP_MIN = rx(_swap_txt, r"Each takes about (\d+) min")
IDS = dict((m[1], m[0]) for m in re.findall(r"([\d.]+ k) for (?:the |its )?([^,]+?)(?:,| and|\))", rx(
    BMR, r"the ID: a 1 % resistor \((.+?)\)") + ")"))
OPEN = FIT["bench"]["fitted_opening"]
OPEN_W = OPEN["size_mm"][0]
OPEN_H = OPEN["size_mm"][1]
MOTOR_DEPTH = max(r["depth_below_bench_top"] for r in FIT["bench"]["below_bench_top"] if "NEMA 17" in r["part"])
FRAME_CLR = FIT["bench"]["frame_clearance_below_top"]
DRV = FIT["drive"]
PORT = FIT["port"]
ROD = FIT["rod"]
LIFT = FIT["lift_out_upward"]


def money(x: float) -> str:
    return f"${x:,.0f}"


def said(x: float) -> str:
    """A price over $1,000 rounded to the nearest $500, for narration."""
    if x < 1000:
        return f"${x:,.0f}"
    r = round(x / 500) * 500
    return f"about ${r:,.0f}"


# ------------------------------------------------------------------------------------------- step helpers
def rng(a: str, b: str) -> list[str]:
    i, j = ORDER.index(a), ORDER.index(b)
    return ORDER[i:j + 1]


def ids_of(spec) -> list[str]:
    out = []
    for x in spec:
        out += rng(*x) if isinstance(x, tuple) else [x]
    return out


US = [(r"\bAnodised\b", "Anodized"), (r"\banodised\b", "anodized"), (r"\bcentre\b", "center"),
      (r"\bFibreglass\b", "Fiberglass"), (r"\bfibreglass\b", "fiberglass"), (r"\bcolour", "color"),
      (r"\baluminium\b", "aluminum"), (r"\bfibre\b", "fiber")]


def us(t: str) -> str:
    for a, b in US:
        t = re.sub(a, b, t)
    return t


def tq_parse(t: str) -> tuple[str, str]:
    """PR 498's torque field -> (short value, label). '4.5 N·m (model: fasteners/torques.csv TS-M6-BH)'."""
    t = (t or "").strip()
    if not t:
        return "", ""
    lab = re.search(r"\b(source|model|estimate)\b", t)
    v = t.split(" (")[0].split(";")[0].strip()
    v = v.replace("above the nut's running torque", "above the nut's drag").replace(
        "above the lock nut's running torque", "above the nut's drag")
    if re.match(r"(by hand|driven flush|finger)", v):
        return v, "source" if "E-Z Lok" in t else "estimate"
    return v, lab.group(1) if lab else "estimate"


def fasteners(ids) -> list[tuple]:
    """(count, type, tool, torque value, torque label, torque tool) summed over the steps."""
    c = collections.OrderedDict()
    for i in ids:
        f = BY_ID[i].get("fasteners")
        if not f:
            continue
        v, lab = tq_parse(f.get("torque", ""))
        tt = (f.get("torque_tool") or "").split(":")[0].strip()
        k = (f["type"], f["tool"], v, lab, tt)
        c[k] = c.get(k, 0) + int(f["count"])
    return [(n, *k) for k, n in c.items()]


def short_type(t: str) -> str:
    t = re.sub(r"\s*\(ISO \d+\)", "", t)
    t = re.sub(r",\s*(18-8|316|A2|zinc|class 8\.8)\b.*$", "", t)
    t = t.replace("80/20 drop-in T-nut", "T-nut").replace(" x ", " × ")
    return t.strip()


def fz_text(ids, tnuts=True) -> str:
    parts = []
    for n, t, tool, *_ in fasteners(ids):
        if "T-nut" in t and not tnuts:
            continue
        parts.append(f"{n} × {short_type(t)}")
    return ", ".join(parts)


def tools_of(ids) -> str:
    seen = []
    for i in ids:
        s = BY_ID[i]
        f = s.get("fasteners")
        for t in ([f["tool"]] if f else []) + ([s["tool"]] if s["kind"] in ("square", "level", "check") else []):
            for p in re.split(r",\s*", t):
                p = p.replace("hand (drop in, turn 90°)", "hand").strip()
                if p and p not in seen:
                    seen.append(p)
    if not seen:
        seen = ["hand"]
    return ", ".join(seen)


def torque_fact(ids):
    vals, labs, tools = [], [], []
    for n, t, tool, v, lab, tt in fasteners(ids):
        if not v or "T-nut" in t:
            continue
        if v not in vals:
            vals.append(v)
            labs.append(lab)
        if tt and tt not in tools:
            tools.append(tt)
    if not vals:
        return None
    labset = set(labs)
    tag = labs[0] if len(labset) == 1 else ("estimate" if "estimate" in labset else "model")
    v = "; ".join(vals[:3]) + (" …" if len(vals) > 3 else "")
    if tools:
        v += " (" + ", ".join(tools[:2]) + ")"
    return {"k": "Torque", "v": v, "tag": tag}


def tq_of(step_id: str) -> str:
    """The torque of one step, for narration ('4.5 N·m')."""
    return tq_parse(BY_ID[step_id]["fasteners"]["torque"])[0]


def joint_tq(jid: str) -> str:
    return JOINT[jid]["torque"].split(" (")[0]


# Allowances for the person-time of each kind of step (minutes): an estimate, written here, not read anywhere.
ALLOW = {"place": 1.0, "module-part": 1.0, "module-start": 2.0, "install": 3.0, "remove": 1.0, "move": 1.0,
         "takeoff": 1.0, "refit": 1.0, "square": 15.0, "level": 20.0, "check": 30.0, "lay": 3.0}
PER_FASTENER, PER_TNUT = 0.5, 0.25


def minutes(ids) -> float:
    m = 0.0
    for i in ids:
        s = BY_ID[i]
        f = s.get("fasteners")
        if f:
            try:
                n = int(f["count"])
            except (TypeError, ValueError):
                n = 1
            m += n * (PER_TNUT if "T-nut" in f["type"] else PER_FASTENER)
        else:
            m += ALLOW.get(s["kind"], 1.0)
    return m


def tmin(m: float) -> str:
    if m >= 90:
        return f"{m / 60:.1f} h"
    return f"{max(1, round(m))} min"


def span(ids) -> str:
    return ids[0] if len(ids) == 1 else f"{ids[0]} to {ids[-1]}"


V4CH = {2: "ch2", 3: "ch3", 4: "ch4", 5: "ch5", 6: "ch6"}


def clip(ids, max_s=26.0, cap=None, t0=None, t1=None):
    """v4's chapter MP4 from the first drawn step's start to the last one's end (one v4 chapter), sped up past
    max_s. PR 498's new steps have no render and are skipped."""
    w = [WHERE[i] for i in ids if i in WHERE]
    ch = w[0][0]
    w = [x for x in w if x[0] == ch]
    a = w[0][1] if t0 is None else t0
    b = max(x[2] for x in w) if t1 is None else t1
    a = min(a, min(x[1] for x in w)) if t0 is None else a
    L = b - a
    sp = 1.0 if L <= max_s else min(4.0, round(L / max_s, 2))
    drawn = [i for i in ids if i in WHERE]
    return {"type": "clip", "path": str(V4 / f"out/chapters/{V4CH[ch]}-720p.mp4"), "t0": round(a, 2),
            "t1": round(b, 2), "speed": sp, "crop": "v4",
            "caption": cap or f"v4 render, steps {span(drawn)}" + (f" at {sp:g}×" if sp > 1 else "")}


# ------------------------------------------------------------------------------------------- beats
BEATS: list[dict] = []
SECTION = [""]
USED: set[str] = set()


def sec(name):
    SECTION[0] = name


def beat(heading, say, ids=None, facts=None, gap="", visual=None, min_s=None, auto=True, tnuts=True, who=None,
         max_s=26.0, prs=()):
    ids = ids_of(ids or [])
    USED.update(ids)
    fx = []
    if ids and auto:
        fz = fz_text(ids, tnuts=tnuts)
        if fz:
            fx.append({"k": "Fasteners", "v": fz, "tag": "model"})
        tf = torque_fact(ids)
        if tf:
            fx.append(tf)
        fx.append({"k": "Tool", "v": tools_of(ids), "tag": "source"})
    fx = (facts or []) + fx
    if ids:
        if who:
            fx.append({"k": "Who", "v": who, "tag": "estimate"})
        fx.append({"k": "Time", "v": tmin(minutes(ids)), "tag": "estimate"})
        fx.append({"k": "Steps (v4)", "v": span(ids), "tag": "model"})
    fx = fx[:6]
    if visual is None and ids:
        visual = clip(ids, max_s=max_s)
    b = {"section": SECTION[0], "heading": heading, "say": " ".join(say.split()), "visual": visual, "facts": fx,
         "gap": gap}
    pr = set(prs)
    if ids and any(BY_ID[i].get("fasteners") for i in ids):
        pr.add(498)                                 # every torque, label and new step is PR 498's
    if pr:
        b["prs"] = sorted(pr)
    if min_s:
        b["min_s"] = min_s
    BEATS.append(b)
    return b


def title(text, sub, say):
    BEATS.append({"section": SECTION[0], "heading": text, "say": " ".join(say.split()),
                  "visual": {"type": "title", "text": text, "sub": sub}, "facts": [], "gap": ""})
    return BEATS[-1]


def ch(b, v="changed"):
    """v2.1 (issue 476): mark a beat "changed" or "new", a blue badge in its header (CHANGES-V21.md lists them)."""
    b["v21"] = v
    return b


def tight_fz(b):
    """v2.1: name a single fastener kind once ("10 × M5 × 16, 4 × M5 × 12 socket head"), and fold "Who" into the
    time, so a Fasteners fact with three sizes has room in the panel (six facts allow two lines each)."""
    for f in b["facts"]:
        if f["k"] == "Fasteners":
            m = [re.match(r"(\d+ × M\d+ × \d+) (.+)$", p.strip()) for p in f["v"].split(",")]
            if len(m) > 1 and all(m) and len({x.group(2) for x in m}) == 1:
                f["v"] = ", ".join(x.group(1) for x in m) + " " + m[0].group(2)
    who = [f for f in b["facts"] if f["k"] == "Who"]
    for f in b["facts"]:
        if who and f["k"] == "Time":
            f["v"] = f"{f['v']}, {who[0]['v']}"
    b["facts"] = [f for f in b["facts"] if f["k"] != "Who"]
    return b


def card_list(heading, say, ttl, rows, facts=None, gap="", full=False, min_s=None, prs=()):
    v = {"type": "list", "title": ttl, "rows": rows}
    if full:
        v["full"] = True
    b = {"section": SECTION[0], "heading": heading, "say": " ".join(say.split()), "visual": v, "facts": facts or [],
         "gap": gap}
    if prs:
        b["prs"] = sorted(set(prs))
    b["min_s"] = min_s or max(6, len(rows) * 1.1)
    BEATS.append(b)
    return b


def card_table(heading, say, ttl, cols, rows, tags=None, facts=None, gap="", full=True, min_s=None, prs=()):
    v = {"type": "table", "title": ttl, "cols": cols, "rows": rows}
    if tags:
        v["tags"] = tags
    if full:
        v["full"] = True
    b = {"section": SECTION[0], "heading": heading, "say": " ".join(say.split()), "visual": v, "facts": facts or [],
         "gap": gap}
    if prs:
        b["prs"] = sorted(set(prs))
    b["min_s"] = min_s or max(6, len(rows) * 1.1)
    BEATS.append(b)
    return b


def image(heading, say, path, caption="", facts=None, gap="", full=False, min_s=None, prs=(), ids=None):
    """A still. With ids, the steps it shows are marked as shown, and their fasteners and torques join the panel."""
    v = {"type": "image", "path": str(path), "caption": caption}
    if full:
        v["full"] = True
    fx = list(facts or [])
    pr = set(prs)
    if ids:
        ids = ids_of(ids)
        USED.update(ids)
        tf = torque_fact(ids)
        have = {f["k"] for f in fx}
        if tf and "Torque" not in have:
            fx.append(tf)
        if any(BY_ID[i].get("fasteners") for i in ids):
            pr.add(498)
    b = {"section": SECTION[0], "heading": heading, "say": " ".join(say.split()), "visual": v, "facts": fx[:6],
         "gap": gap}
    if pr:
        b["prs"] = sorted(pr)
    if min_s:
        b["min_s"] = min_s
    BEATS.append(b)
    return b


def still(heading, say, png, caption, facts, gap="", min_s=None, prs=(), ids=None):
    return image(heading, say, ASSET / png, caption=caption, facts=facts, gap=gap, min_s=min_s, prs=prs, ids=ids)


def stage_counts(stage):
    st = [s for s in STEPS if s["stage"] == stage]
    return len(st), sum(1 for s in st if s["kind"] in ("unpack", "pickup"))


# What chapter 3 no longer fits now: the steps of parts that the $35,000 plan moved to `later`, or that the BYU screw
# drive and the scan controller box replaced. They are named once, as not fitted now, and not handed on.
LATER_STEPS = set(ids_of([("S1-280", "S1-286"), ("FT-0-065", "FT-0-084"), ("FT-1-037", "FT-1-038a")]))
REPLACED_STEPS = set(ids_of(["S1-184", "S1-186", ("FT-1-029", "FT-1-036"), ("FT-1-039", "FT-1-031")]))
# Which v4 steps chapter 4 (wiring and gas) or chapter 5 (installation) takes. Everything else is shown here.
KEEP_HERE = {"S1-213", "S1-214", "S1-215", "S1-216", "S1-217", "S1-218", "S1-219", "S1-332", "S1-333", "S2-070",
             "S2-071"}


def handed(stage):
    out = []
    for s in STEPS:
        if s["stage"] != stage or s["kind"] in ("unpack", "pickup") or s["id"] in USED or s["id"] in KEEP_HERE:
            continue
        if s["id"] in LATER_STEPS or s["id"] in REPLACED_STEPS:
            continue
        out.append(s)
    return out


# =========================================================================================== the chapter
sec("Chapter 3")
n_all = len(STEPS)
n_unpack = sum(1 for s in STEPS if s["kind"] in ("unpack", "pickup"))
n_new = sum(1 for s in STEPS if not s["id"][-1].isdigit())
title("Assembly, step by step",
      "S1 → S2 → FT-0 → FT-1 as the design stands now: every fastener, seal and fitting, with its tool and torque",
      "Chapter 3 is FT-1's mechanical assembly, in the order a person fits the parts, through four states: S1, "
      "S2, FT-0 and FT-1. Every fastener, seal and fitting comes with its tool and its torque. This version "
      "follows the design as it stands now.")

card_list("What this chapter covers, and what it leaves out",
          "S1 builds the frame and hangs the optics. S2 closes a box around the beam. FT-0 puts in the shallow 40 "
          "millimeter module. FT-1 adds the screw drive, the recoater and the hopper, then the tall module and "
          "the T3. Wiring and gas are chapter 4; the bench and the chiller, chapter 5.",
          "Chapter 3: the mechanical build, S1 to FT-1",
          [{"text": "S1 · frame, laser, scan controller box, optics, deck", "value": "this chapter"},
           {"text": "S2 · the box around the beam", "value": "this chapter"},
           {"text": "FT-0 · shallow Ø40 module, rod gland, nozzle and collector", "value": "this chapter"},
           {"text": "FT-1 · screw drive, recoater, hopper, tall Ø40, T3", "value": "this chapter"},
           {"text": "Cables, cabinet, boards' wiring, gas lines", "value": "chapter 4"},
           {"text": "Bench and its opening, anchors, chiller, cylinder", "value": "chapter 5"},
           {"text": "Every check with its pass mark", "value": "chapter 6"},
           {"text": "Monitoring, Zaber piston, Windows PC, glovebox", "value": "later: named only"},
           {"text": "FT-1V (vacuum cube)", "value": "out of scope"}],
          full=True, min_s=14)

CHANGES = [
    ("Torque and tool for every fastener, S1 to FT-1", "PR 498", "model"),
    (f"{n_new} steps added: #409's bench fixings, floating parts' screws", "PR 498", "model"),
    ("BYU screw drive in place of the Zaber X-VSR20A piston", "PR 562", "source"),
    ("Three build modules: shallow Ø40, tall Ø40, T3", "PR 562", "source"),
    ("Ø57 port through the deck and box floor, port plates S and T", "PR 562", "model"),
    (f"Bench-top opening, {OPEN_W:.0f} × {OPEN_H:.0f} mm, for the drive", "PR 562", "model"),
    ("Scan controller in a Hammond 1590D where the PC stood", "base (#551)", "source"),
    ("Used Zaber X-LSM150A recoater, same envelope", "base (#544)", "source"),
    ("Photodiode, camera, lights, AE sensor: later", "base (budget-35k)", "source")]
card_list("What changed since version 1 of this chapter",
          "Since version 1, every fastener has a torque and a torque tool. The Zaber piston is gone: a BYU-built "
          "screw drive moves three swappable build modules through a port in the box floor. A small scan "
          "controller box replaces the Windows PC. And the in-situ monitoring waits until after the first "
          "coupons.",
          "Chapter 3, v2 against v1", [{"text": t, "value": v, "tag": g} for t, v, g in CHANGES],
          full=True, min_s=16, prs=[498, 562])

# v2.1 (issue 476): what the Dec 18 purchases (budget-35k/bought.csv) and the Dec 19 review (shop/rubber-duck-dec18.md,
# "the review" below, by section) changed in this chapter. CHANGES-V21.md lists every beat.
CHANGES21 = [
    ("Dump: Kentek ABD-2CNP, bought Dec 18, not the EKSMA", "review §6", "source"),
    ("Dump water from the tap, 20 psi, push-to-connects", "review §5", "source"),
    ("A −12 mm lens over the dump, if S2 parks the beam", "open to Dec 30", "gap"),
    ("Head tilted 1.5° about the bed: mount not drawn", "review §2", "gap"),
    ("No RTC4 card: only if the board misses its Jan 12 gate", "review §8", "source"),
    ("MK-07 skipped: port plate S replaces it, not drawn", "review §4", "gap"),
    ("Window not ordered; a latch cutout under the gasket", "review §2", "gap"),
    ("Discs may come as modeled: countersink, no blasting", "review §3", "estimate"),
    ("Used head and lens: measure holes and threads", "review §8-9", "gap")]
ch(card_list("What changed in v2.1: the Dec 18 buys, the Dec 19 review",
             "Version 2.1 follows the purchases of December 18 and the review of December 19. The beam dump is "
             "now Kentek's, cooled from the tap through push-to-connect fittings, and a small lens may sit over "
             "it. The scan head gets a planned tilt of one and a half degrees. No RTC4 card was bought. The rod "
             "gland plate is skipped for port plate S. The window isn't ordered yet, the substrate discs may come "
             "plain, and the used head and lens get measured when they land.",
             "Chapter 3, v2.1 against v2", [{"text": t, "value": v, "tag": g} for t, v, g in CHANGES21],
             full=True, min_s=18), "new")

n1 = {st: stage_counts(st) for st in ("S1", "S2", "FT-0", "FT-1")}
newc = collections.Counter(s["stage"] for s in STEPS if not s["id"][-1].isdigit())
card_table("Where the order comes from",
           "The order is version 4's, generated from the CAD model, with a render gate that fails if a part goes "
           f"in before what it rests on. Open pull request 498 added a torque to every fastener step and {n_new} "
           "new steps, and moved steps that came before the part they go into. The gate still passes. The screw "
           "drive and the modules came later, so their steps are this chapter's own.",
           "v4's procedure, S1 to FT-1, as PR 498 patched it",
           ["Stage", "Steps", "Unpacking (ch. 1)", "Assembly steps", "New in PR 498", "Render gate"],
           [[st, str(n), str(u), str(n - u), str(newc.get(st, 0)), GATE["gate"]] for st, (n, u) in n1.items()],
           tags=["model"] * 4, facts=[], min_s=12, prs=[498])

# the six torque tools (PR 498's README table) and how many classes each sets
TOOLS6 = md_table(R498, "## Tools")
card_table("The torque kit: six tools",
           "Every torque here is set with one of six tools: four adjustable torque screwdrivers, from a tenth of "
           f"a newton meter up to six, and two click wrenches, up to 100. The kit costs {KIT_COST}, an estimate.",
           "PR 498's torque tools (fasteners/README.md, wera.de ranges read 2026-12-17)",
           ["Tool", "What", "Range (N·m)", "Classes"],
           [[r[0], r[1], r[2], r[4]] for r in TOOLS6[1:]],
           tags=["source"] * (len(TOOLS6) - 1), min_s=12, prs=[498])

labs = collections.Counter(r["label"] for r in TORQ)
EX = [("TS-M6-BH", "M6 into the frame's T-nuts"), ("MP-M6-SH", "B3's hold-downs into the rails"),
      ("MP-M8-HEX", "M8 × 80 through the maple"), ("ET-M8-SH", "M8 into the braces' end taps"),
      ("ET-M12-FH", "B2's M12 flat heads"), ("WIN-M3-FH", "the window's M3 × 20 flat heads"),
      ("SUB-M2-FH", "the substrate's M2 flat heads, cold")]
TQ = {r["cls"]: r for r in TORQ}
ex_rows = []
for cls_, what in EX:
    if cls_ in TQ:
        r = TQ[cls_]
        ex_rows.append([what, f"{r['torque_Nm']} N·m", r["label"], r["tool"].split(":")[0]])
if len(ex_rows) < 5:                                 # class names differ: take the schedule's own examples
    ex_rows = [[r["joint"][:44], r["torque"].split(" (")[0], r["label"], r["torque_tool"].split(":")[0]]
               for r in SCHED if r["torque"]][:8]
card_table("How each torque was set",
           f"Each joint has a torque class. Of the {len(TORQ)} classes, {labs['model']} come from a bolted-joint "
           f"model, {labs['source']} from the maker, and {labs['estimate']} are judgments, said as such. Through "
           "the maple bench top, the wood's grain sets the torque, not the bolt.",
           f"Torque classes: {labs['model']} model, {labs['source']} source, {labs['estimate']} estimate "
           "(PR 498's torques.csv)",
           ["Joint", "Torque", "Label", "Tool"], ex_rows,
           tags=[r[2] if r[2] in es.TAGC else "model" for r in ex_rows], min_s=12, prs=[498])

m50 = open(ROOT / "desktop-lpbf/analysis/out/ops/results-M50-merged.md").read()
mm = re.search(r"Steps: (\d+) pass, (\d+) warn, (\d+) fail", m50)
image("The hand-operations check still hasn't run on FT-1",
      "One check is still missing. The hand-operations check, which tries every key and driver against the model, "
      "ran on the robot-built design's M50 module, but not on FT-1. FT-1 has only version 4's straight hex key "
      "test.",
      "desktop-lpbf/analysis/out/ops/fail-M50-A2-3.png",
      caption="A failure from the M50 check (robot-built design): base-plate screws under the tray",
      facts=[{"k": "M50 module", "v": f"{mm.group(1)} pass, {mm.group(2)} warn, {mm.group(3)} fail", "tag": "model"},
             {"k": "FT-1", "v": "not run (PR 498: not its scope)", "tag": "gap"},
             {"k": "FT-1's check", "v": "hex key axis, 120 mm (v4)", "tag": "model"},
             {"k": "Accepted access items", "v": str(RGATE.get("accepted_access", len(ACCESS))), "tag": "model"}],
      gap="Not run on FT-1: the hand-operations and interference check (analysis/ops)", min_s=10, prs=[498])

card_list("How to read the pictures",
          "Where the design hasn't changed, the pictures are version 4's render, with whatever stands in front "
          "drawn see-through. Where it has, they are stills of the current model: orange going in now, yellow its "
          "screws, gray already fitted. The amber badge names the open pull request a step rests on, and a blue "
          "badge marks what changed in version 2.1.",
          "Reading the screen",
          [{"text": "Clip: v4's render, cut at the step's time", "value": "unchanged design", "tag": "model"},
           {"text": "Still: the current CAD (PR 562's model)", "value": "what changed", "tag": "model"},
           {"text": "Orange: fitted now; yellow: its screws, seals", "value": "still rule", "tag": "model"},
           {"text": "source: a file, datasheet or manual", "value": "green", "tag": "source"},
           {"text": "model: computed from the CAD or a script", "value": "blue", "tag": "model"},
           {"text": "estimate: a judgment or allowance", "value": "amber", "tag": "estimate"},
           {"text": "gap: not known, or not designed yet", "value": "red", "tag": "gap"},
           {"text": "Badge: 'rests on open PR …'", "value": "not merged yet", "tag": "estimate"},
           {"text": "Blue badge: 'changed' or 'new in v2.1'", "value": "since Dec 18", "tag": "model"}],
          min_s=12)
BEATS[-1]["v21"] = "changed"


# ------------------------------------------------------------------------------------------- stage helpers
def glance(stage, say, extra):
    ss = [s for s in STEPS if s["stage"] == stage and s["id"] not in LATER_STEPS and s["id"] not in REPLACED_STEPS]
    fz = sum(int(s["fasteners"]["count"]) for s in ss if s.get("fasteners") and "T-nut" not in s["fasteners"]["type"]
             and str(s["fasteners"]["count"]).isdigit())
    tn = sum(int(s["fasteners"]["count"]) for s in ss if s.get("fasteners") and "T-nut" in s["fasteners"]["type"])
    mods = sum(1 for s in ss if s["kind"] == "module-start")
    rem = sum(1 for s in ss if s["kind"] == "remove")
    rows = [{"text": "Steps in the procedure (later and replaced left out)", "value": str(len(ss)), "tag": "model"},
            {"text": "Fasteners (screws, nuts, washers, inserts)", "value": str(fz), "tag": "model"},
            {"text": "T-nuts", "value": str(tn), "tag": "model"},
            {"text": "Built on the assembly table first", "value": str(mods), "tag": "model"},
            {"text": "Parts taken off from the stage before", "value": str(rem), "tag": "model"}] + extra
    eks = sum(int(s["fasteners"]["count"]) for s in ss if s["id"] in EKSMA_ONLY and s.get("fasteners"))
    if eks:                                         # v2.1: the old EKSMA dump's, left out of this stage's kit
        rows.append({"text": "Of the fasteners, the old EKSMA dump's (not used)", "value": str(eks), "tag": "model"})
    card_list(f"{stage} at a glance", say.format(n=len(ss), fz=fz, tn=tn, mods=mods), f"{stage} in PR 498's "
              "procedure.yaml", rows, min_s=9, prs=[498])


def made_parts(stage, say):
    ss = [s for s in STEPS if s["stage"] == stage and s["id"] not in LATER_STEPS and s["id"] not in REPLACED_STEPS]
    mk = collections.OrderedDict()
    for s in ss:
        p = s.get("pid") or ""
        if p.startswith("MK") and s["kind"] in ("place", "module-part"):
            w = re.sub(r"^our\s+", "", us(s["what"]))
            w = re.sub(r"\s*\((MK-[^)]*|MON\d+[^)]*)\)\s*$", "", w)
            mk.setdefault(p, w[:1].upper() + w[1:])
    card_table(f"{stage}: the parts we make", say, f"Made parts (MK) that go in at {stage} (procedure.yaml)",
               ["Part", "What it is"], [[k, v] for k, v in list(mk.items())[:10]], tags=["model"] * min(10, len(mk)),
               min_s=max(7, len(mk)))


def handoff(stage, say):
    h = handed(stage)
    secs = collections.OrderedDict()
    for s in h:
        secs.setdefault(s["section"], []).append(s["id"])
    rows = [[k, str(len(v)), v[0], v[-1]] for k, v in secs.items()]
    card_table(f"{stage}: what chapter 4 picks up", say.format(n=len(h)),
               f"{stage} steps handed to chapter 4 (wiring and gas) or 5 (installation)",
               ["v4 section", "Steps", "First", "Last"], rows[:10], tags=["model"] * min(10, len(rows)), min_s=9)


MARK: dict = {}
MARKSEC: dict = {}


def mark(stage):
    MARK[stage] = len(BEATS)
    MARKSEC[stage] = SECTION[0]


# v2.1: the EKSMA dump's own fasteners (two banjo bolts and the stand's M6, and the screw FT-0 takes out). The Kentek
# bought on Dec 18 has 10 mm tubes on push-to-connects and its stand isn't drawn, so the kit and time tables leave them
# out; their beats still show v4's clip, captioned as the old dump.
EKSMA_ONLY = {"S2-044", "S2-045a", "S2-071", "FT-0-002"}


def shown(stage):
    return [s for s in STEPS if s["stage"] == stage and s["id"] in USED and s["id"] not in EKSMA_ONLY]


def _beat_at(stage, b):
    BEATS.insert(MARK[stage], b)
    MARK[stage] += 1


def kit(stage, say_fz, say_tools, more_tools=()):
    """Two beats at the stage's start: every fastener it drives, with its torque, and the tools to lay out."""
    c = collections.OrderedDict()
    for s in shown(stage):
        f = s.get("fasteners")
        if not f:
            continue
        v, lab = tq_parse(f.get("torque", ""))
        k = (short_type(f["type"]), v or "by hand", lab)
        c.setdefault(k, [0, 0, s["id"]])
        try:
            c[k][0] += int(f["count"])
        except (TypeError, ValueError):
            c[k][0] += 1
        c[k][1] += 1
    rows = sorted(c.items(), key=lambda kv: -kv[1][0])
    n = sum(v[0] for _, v in rows)
    b = {"section": MARKSEC[stage], "heading": f"{stage}: every fastener, and its torque",
         "say": " ".join(say_fz.format(n=n, kinds=len(rows)).split()),
         "visual": {"type": "table", "title": f"{stage}: the {len(rows)} kinds of fastener shown here, most first "
                                              "(PR 498's procedure)",
                    "cols": ["Fastener", "Count", "Torque", "Steps", "First step"],
                    "rows": [[k[0][:46], str(v[0]), k[1], str(v[1]), v[2]] for k, v in rows[:10]],
                    "tags": [k[2] if k[2] in es.TAGC else "source" for k, _ in rows[:10]], "full": True},
         "facts": [], "gap": "", "min_s": max(9, min(len(rows), 10) * 1.4), "prs": [498]}
    _beat_at(stage, b)
    t = collections.Counter()
    for s in shown(stage):
        f = s.get("fasteners")
        tl = [f["tool"]] if f else [s.get("tool") or "hand"]
        if f and f.get("torque_tool"):
            tl.append(f["torque_tool"].split(":")[0])
        for x in tl:
            for p in re.split(r",\s*", x):
                p = p.replace("hand (drop in, turn 90°)", "hand").strip()
                if p:
                    t[p] += 1
    rows = [{"text": k, "value": f"{v} steps", "tag": "model"} for k, v in t.most_common()]
    rows = rows[:9 - len(more_tools)] + list(more_tools)
    b = {"section": MARKSEC[stage], "heading": f"{stage}: the tools to lay out first",
         "say": " ".join(say_tools.split()),
         "visual": {"type": "list", "title": f"Tools for {stage}, by the number of steps that use them", "rows": rows},
         "facts": [], "gap": "", "min_s": max(7, len(rows) * 1.1), "prs": [498]}
    _beat_at(stage, b)


def seals(stage, say, rows, gap="", prs=()):
    card_list(f"{stage}: the seals and fittings", say, f"Seals and fittings fitted in {stage}, in order", rows,
              gap=gap, min_s=max(8, len(rows) * 1.2), prs=prs)


def model_check(stage, say, gap=""):
    """What v4's own checks (PR 498's patched check.json) found at this stage's steps."""
    rows = []
    for kind, lab in (("floats", "floats"), ("refit", "refit"), ("access", "no access")):
        for x in CHECK["findings"].get(kind, []):
            m = re.match(r"((?:S1|S2|FT-0|FT-1)-\d+[a-z]?) (.*?)(?::| on its axis| first)", x)
            if not m or not m.group(1).startswith(stage + "-"):
                continue
            sid = m.group(1)
            what = re.sub(r"\s*\((MK-[^)]*|MON\d+[^)]*)\)", "", m.group(2)).split(",")[0].split(":")[0]
            where = ("later" if sid in LATER_STEPS else "replaced" if sid in REPLACED_STEPS
                     else "here" if sid in USED else "ch. 4")
            rows.append({"text": f"{sid} {us(what)[:44]}", "value": f"{lab}, {where}", "tag": "gap"})
    rows = rows[:9]
    if not rows:
        rows = [{"text": "Floats, refits, blocked access", "value": "none", "tag": "model"}]
    card_list(f"{stage}: what the model check found", say, f"v4's checks at {stage}'s steps (PR 498's check.json)",
              rows, gap=gap, min_s=max(8, len(rows) * 1.2), prs=[498])


def settled(stage, say, n=9):
    """PR 498's schedule: the joints it added at this stage (new steps) with screw, torque and label."""
    rows, tags = [], []
    for r in SCHED:
        if r["stage"] != stage or not r["new_steps_after"].strip():
            continue
        after = r["new_steps_after"].split()[0]
        if after in LATER_STEPS or after in REPLACED_STEPS:
            continue
        rows.append([r["joint"][:40], r["screw"][:40], r["torque"].split(" (")[0][:28]])
        tags.append(r["label"] if r["label"] in es.TAGC else "model")
    if not rows:
        return
    card_table(f"{stage}: the joints the schedule added", say.format(n=len(rows)),
               f"PR 498's schedule.csv: joints with new steps at {stage}", ["Joint", "Screw", "Torque"], rows[:n],
               tags=tags[:n], min_s=max(9, min(len(rows), n) * 1.3), prs=[498])


def time_table(stage, say, allowance, extra_rows=()):
    """Person-time by kind of work, from this chapter's allowances (estimates), against the schedule's."""
    groups = [("Parts placed by hand", ("place", "move", "refit", "takeoff")),
              ("Parts built up on the table", ("module-start", "module-part", "install")),
              ("Parts taken off", ("remove",)),
              ("T-nuts", ("tnut",)),
              ("Screws, nuts, rivets", ("fasten", "module-fasten")),
              ("Square, level and check", ("square", "level", "check"))]
    ss = shown(stage)
    rows, tot = [], 0.0
    for lab, kinds in groups:
        ids = [s["id"] for s in ss if s["kind"] in kinds]
        if not ids:
            continue
        m = minutes(ids)
        tot += m
        rows.append([lab, str(len(ids)), tmin(m)])
    for lab, nn, m in extra_rows:
        tot += m
        rows.append([lab, nn, tmin(m)])
    rows.append(["All of it, one person", str(len(ss)), tmin(tot)])
    rows.append(["Schedule allowance (ft_progression.py)", "", allowance])
    card_table(f"{stage}: how long it takes", say.format(t=tmin(tot)),
               f"{stage} person-time: this chapter's allowance for each kind of step", ["Work", "Steps", "Time"], rows,
               tags=["estimate"] * len(rows), min_s=max(8, len(rows) * 1.2))
    return tot


def later_beat(heading, say, keys, more=(), facts=None, prs=()):
    """Parts the $35,000 plan moved to `later`, named once: not fitted now."""
    rows = []
    for k in keys:
        r = LATER.get(k)
        if not r:
            continue
        rows.append({"text": f"{k}: {r['gives_up'][:58]}", "value": money(float(r['cost_before'])),
                     "tag": "source"})
    rows += list(more)
    card_list(heading, say, "Not fitted now: budget-35k/out/later.csv (cost later, each row's price)", rows[:9],
              facts=facts, min_s=max(8, len(rows) * 1.2), prs=prs)


# ------------------------------------------------------------------------------------------- S1
sec("S1 · frame, laser, optics")
title("S1: frame, laser, optics",
      "The frame from bare extrusion, the laser and the scan controller box on the bench, the scan head over the deck",
      "S1 builds the frame, sets the laser and the scan controller box on the bench, and hangs the scan head over "
      "the deck. Nothing is energized.")
glance("S1", "Leaving out what waits, S1 has {n} steps, {fz} fasteners and {tn} T-nuts, and {mods} subassemblies "
             "built on the table first. The schedule allows 1 day.",
       [{"text": "Allowance: 'S1 optics bench assembled'", "value": "1 day (ft_progression.py)", "tag": "estimate"}])
mark("S1")
sec("S1 · the frame")
beat("Four rails on the bench",
     "The frame starts as bare 30 millimeter extrusion. Four rails go down first: two for the base, and two "
     "support rails that will carry the box. Six T-nuts go into the base rails' bottom slots now, for the "
     "hold-downs.",
     [("S1-014a", "S1-018")],
     facts=[{"k": "Parts", "v": "4 × 80/20 30-3030 rail (E4)", "tag": "source"}])

tq_brk = tq_of("S1-021")
beat("First corner joint, in full",
     "Two drop-in T-nuts go into the slot and turn a quarter turn to lock. A corner bracket goes over them with "
     f"two M6 button heads on a 4 millimeter key, set to {tq_brk} once the base is square.",
     [("S1-019", "S1-021")],
     facts=[{"k": "Bracket", "v": "1 × 80/20 30-4302", "tag": "source"}])

beat("Second base corner",
     "The second corner is the same joint.",
     [("S1-022", "S1-024")],
     facts=[{"k": "Bracket", "v": "1 × 80/20 30-4302", "tag": "source"}])

beat("Third and fourth base corners",
     "Two more corners close the base.",
     [("S1-025", "S1-030")],
     facts=[{"k": "Brackets", "v": "2 × 80/20 30-4302", "tag": "source"}])

tq_m12 = tq_of("S1-035")
still("First front post on its foot plate",
      "The front post stands on a five-eighths inch aluminum foot plate. An M12 flat head goes up through the "
      f"plate into the post's end tap, at {tq_m12} on the large click wrench. Version 4's render shows the old L "
      "foot, so this is the current model.",
      "b2-b3-feet.png", "Current model (ft_model.py, S1): B2 foot plates and B3 hold-downs, highlighted",
      [{"k": "Post", "v": "80/20 45-4545 (E4)", "tag": "source"},
       {"k": "Plate", "v": "B2: 5/8 in. 6061-T651, 150 × 130", "tag": "source"},
       {"k": "Fasteners", "v": fz_text(rng("S1-031", "S1-035")), "tag": "model"},
       {"k": "Tool", "v": tools_of(rng("S1-031", "S1-035")), "tag": "source"},
       {"k": "Time", "v": tmin(minutes(rng("S1-031", "S1-035"))), "tag": "estimate"}],
      ids=[("S1-031", "S1-035")])

beat("Square the base",
     "Measure both diagonals, tap the corners until they match within a millimeter, then set the bracket screws.",
     ["S1-036"],
     facts=[{"k": "Check", "v": "diagonals equal within 1 mm", "tag": "estimate"}])

still("Second front post",
      "The second front post goes on the same way.",
      "b2-b3-feet.png", "Current model (ft_model.py, S1): B2 foot plates and B3 hold-downs, highlighted",
      [{"k": "Fasteners", "v": fz_text(rng("S1-037", "S1-041")), "tag": "model"},
       {"k": "Tool", "v": tools_of(rng("S1-037", "S1-041")), "tag": "source"},
       {"k": "Time", "v": tmin(minutes(rng("S1-037", "S1-041"))), "tag": "estimate"}],
      ids=[("S1-037", "S1-041")])

beat("A support rail and its two brackets",
     "The upper frame goes up one member at a time: T-nuts first, then a corner bracket at each end.",
     [("S1-042", "S1-048")])

beat("The next rail and its brackets",
     "The next rail goes in the same way.",
     [("S1-049", "S1-055")])

beat("A cross member and its brackets",
     "A cross member joins the two sides.",
     [("S1-056", "S1-062")])

beat("The fourth upper member",
     "The fourth member closes the support frame. The box will sit across these rails, and the screw drive will "
     "hang from them.",
     [("S1-063", "S1-069")])

beat("Three more brackets on the support rail",
     "Three more brackets go on where the back posts will meet the rail.",
     [("S1-070", "S1-078")])

beat("The last two members",
     "The last two members go in.",
     [("S1-079", "S1-083")])

tq_b10 = tq_of("S1-083a")
still("Eight base-frame knee braces (B10)",
      "Issue 409 added eight knee braces, two at each support post, each on two M8 socket heads into slide-in "
      f"T-nuts at an estimated {tq_b10}. They stiffen the base where the frame was softest.",
      "b10-knee-braces.png", "Current model (ft_model.py, S1): the B10 knee braces, highlighted",
      [{"k": "Parts", "v": "8 × 80/20 30-2565 (B10)", "tag": "source"},
       {"k": "Fasteners", "v": fz_text(["S1-083a"]), "tag": "model"},
       {"k": "Tool", "v": tools_of(["S1-083a"]), "tag": "source"},
       {"k": "Time", "v": tmin(minutes(["S1-083a"]) + 8 * ALLOW["place"]), "tag": "estimate"},
       {"k": "Sway mode", "v": "18 → 32 Hz (parts.csv B10)", "tag": "model"}],
      ids=["S1-083a"])

beat("The two back posts",
     "The two back posts get their T-nuts before they stand up: none can be dropped in once the brackets are on.",
     [("S1-084", "S1-087")],
     facts=[{"k": "Posts", "v": "2 × 80/20 45-4545 (E4)", "tag": "source"}])

beat("Brackets at the back posts",
     "Two brackets tie each back post to the support rail.",
     [("S1-088", "S1-095")])

beat("Brackets for the cross-beam",
     "Two brackets go on the back posts at head height.",
     [("S1-096", "S1-103")])

beat("Brackets for the front cross-beam",
     "Two more go on the front posts.",
     [("S1-104", "S1-111")])

beat("The cross-beam at head height",
     "The cross-beam goes between the back posts, at the height the scan head's flange needs.",
     [("S1-112", "S1-113")])

beat("The cross-beam's last brackets",
     "Two brackets under it hold it there.",
     [("S1-114", "S1-121")])

beat("The front cross-beam",
     "Then the front cross-beam, with two T-nuts for the knee braces in the posts. The schedule settled which "
     "T-nuts go where: the 45 series kind in the posts, the 30 series in the beam.",
     [("S1-122", "S1-123")],
     facts=[{"k": "T-nuts", "v": "13049 in the 45 posts, 13025 in the beam", "tag": "source"}])

tq_piv8, tq_piv6 = joint_tq("E4-PIVOT-M8"), joint_tq("E4-PIVOT-M6")
beat("Brace 1, built on the assembly table",
     "Each brace is built on the table first: a diagonal with a pivot at each end. The pivot's M8 goes into the "
     f"brace's end tap at {tq_piv8}, and its M6 into a T-nut at {tq_piv6}.",
     [("S1-124", "S1-131")],
     facts=[{"k": "Parts", "v": "1 diagonal, 2 × 80/20 14014 pivot", "tag": "source"}])

beat("Brace 1 onto the machine",
     "Then brace 1 goes onto the machine, against two T-nuts in the post.",
     [("S1-132", "S1-133")])

beat("Brace 2",
     "Brace 2 is the same.",
     [("S1-134", "S1-143")])

tq_knee = tq_of("S1-146")
beat("Front knee braces",
     f"Two knee braces stiffen the front, each on M8 socket heads into slide-in T-nuts, at an estimated {tq_knee}.",
     [("S1-144", "S1-151")],
     facts=[{"k": "Parts", "v": "2 × 80/20 30-2565 (E4)", "tag": "source"}])

beat("Brace 3, a back knee brace",
     "Brace 3, a back knee brace, waits until both cross-beams are in.",
     [("S1-152", "S1-161")])

beat("The front cross-beam's last brackets",
     "Two more brackets finish the front cross-beam.",
     [("S1-162", "S1-169")])

beat("Brace 4, the other back knee brace",
     "Brace 4 completes the frame.",
     [("S1-170", "S1-179")])

beat("Level the frame",
     "A 24 inch level goes on both rails, and the feet are shimmed until the frame is level, so the powder layer "
     "will be even. Then the bracket screws are brought to torque.",
     ["S1-180"],
     facts=[{"k": "Check", "v": "level to 0.5 mm/m", "tag": "estimate"}])

tq_m8x80 = tq_of("S1-181")
still("Foot plates bolted through the bench",
      "Each foot plate is bolted through the bench top with four M8 by 80 bolts, nylon-insert nuts underneath. "
      f"The maple sets their torque: {tq_m8x80}. Read the nut's drag first, and add it. The holes are drilled on "
      "site, through the plate.",
      "b2-b3-feet.png", "Current model (ft_model.py, S1): B2 foot plates and B3 hold-downs, highlighted",
      [{"k": "Bolts", "v": fz_text(["S1-181", "S1-182"]), "tag": "model"},
       {"k": "Brackets", "v": fz_text(["S1-181a", "S1-182a"]), "tag": "model"},
       {"k": "Tool", "v": "13 mm socket on TW-1; TD-3 reads the drag", "tag": "source"},
       {"k": "Drill on site", "v": "8 × 9 mm through the top (as the plate)", "tag": "source"},
       {"k": "Time", "v": tmin(minutes(rng("S1-181", "S1-182a"))), "tag": "estimate"}],
      ids=[("S1-181", "S1-182a")])

tq_b3 = tq_of("S1-182b")
still("Base-frame hold-downs (B3)",
      "Six M6 by 55 socket heads come up through the bench top, on fender washers, into the T-nuts in the base "
      f"rails. A 60 would bottom in the rail. The maple sets the torque, {tq_b3}.",
      "b2-b3-feet.png", "Current model (ft_model.py, S1): B2 foot plates and B3 hold-downs, highlighted",
      [{"k": "Fasteners", "v": fz_text(["S1-182b"]), "tag": "model"},
       {"k": "Length", "v": "× 55 (an × 60 bottoms in the core)", "tag": "model"},
       {"k": "Washers", "v": "30 mm OD, ≥ 1.6 mm (Bolt Depot 2966)", "tag": "source"},
       {"k": "Tool", "v": tools_of(["S1-182b"]), "tag": "source"},
       {"k": "Drill on site", "v": "6 × 6.6 mm through the top", "tag": "estimate"},
       {"k": "Time", "v": tmin(minutes(["S1-182b"]) * 3), "tag": "estimate"}],
      ids=["S1-182b"])

sec("S1 · laser and scan controller on the bench")
beat("The laser chassis onto the bench",
     "The laser, a rack chassis of about 50 kilograms, goes onto the bench left of the frame. It is a two-person "
     "lift.",
     ["S1-183", "S1-185"], who="2 people",
     facts=[{"k": "Part", "v": "IPG YLR-400-SM-EOS, 6U chassis (L1)", "tag": "source"},
            {"k": "Mass", "v": "about 50 kg (parts.csv B4)", "tag": "source"}])

tq_c14, tq_c10 = tq_of("S1-183a"), tq_of("S1-183b")
still("Laser chocks (B4)",
      "Six aluminum angle chocks keep the laser from sliding in an earthquake. Twelve threaded inserts go flush "
      f"into the maple first, then quarter-twenty button heads at {tq_c14} and number ten screws at {tq_c10}.",
      "b4-chocks.png", "Current model (ft_model.py, S1): the B4 laser chocks, highlighted",
      [{"k": "Parts", "v": "6 × 6061 angle chock, 80 long (B4)", "tag": "source"},
       {"k": "Fasteners", "v": fz_text(["S1-183a", "S1-183b"]), "tag": "model"},
       {"k": "Inserts", "v": "12 × E-Z Lok, 1/4-20 and #10-24 (B8)", "tag": "source"},
       {"k": "Tool", "v": tools_of(["S1-182c", "S1-183a", "S1-183b"]), "tag": "source"},
       {"k": "Time", "v": tmin(minutes(["S1-182c", "S1-183a", "S1-183b"]) * 2), "tag": "estimate"}],
      ids=["S1-182c", "S1-183a", "S1-183b"])

# the scan controller box (issue 551, merged): where the PC tower stood
enc = {r["item"].split(":")[0]: r for r in ENC_BOM}
enc_total = next(r for r in ENC_BOM if r["item"].startswith("TOTAL (required"))
box_row = next(r for r in ENC_BOM if r["item"].startswith("Box:"))
stand = next(r for r in ENC_BOM if r["item"].startswith("Standoffs:"))
clashes = ENC_CLASH.get("clashes", ENC_CLASH.get("results", []))
n_clash = len(clashes) if isinstance(clashes, list) else clashes
ch(image("The scan controller box, where the PC stood",
      "The Windows PC is gone. In its place stands the scan controller: one board that drives the scan head and "
      "gates the laser, in a die-cast aluminum box. It clashes with nothing in FT-1's model. No RTC4 card was "
      "bought. A used one, and a PC to hold it, come only if the board misses its bench gate on January 12, "
      "and finding one takes about a week.",
      "desktop-lpbf/fast-track/control/scan-controller/enclosure/img/placement-P3-close.png",
      caption="The 1590D at P3 in FT-1's model (control/scan-controller/enclosure)",
      facts=[{"k": "Part", "v": "Hammond 1590D, 187.75 × 119.5 × 56 mm", "tag": "source"},
             {"k": "All its parts", "v": f"${float(enc_total['ext_usd']):.2f}", "tag": "source"},
             {"k": "RTC4 card and PC", "v": "not bought: only if the Jan 12 gate fails",
              "tag": "source"},
             {"k": "Clashes at P3", "v": f"{n_clash} (solid test, clash.json)", "tag": "model"},
             {"k": "To the bench", "v": "4 × #8 × 3/4 in. wood screws", "tag": "source"},
             {"k": "Torque", "v": "not in PR 498's schedule", "tag": "gap"}],
      min_s=10))

image("Inside the box: board on four standoffs",
      "BYU's shop machines the box's cutouts. Four brass standoffs go in from below on M3 flat heads. The board "
      "sits on them on four M3 pan heads with tooth lock washers, so its ground bonds through the brass.",
      "desktop-lpbf/fast-track/control/scan-controller/enclosure/img/enclosure-exploded.png",
      caption="The enclosure, exploded (scan_enclosure.py)",
      facts=[{"k": "Standoffs", "v": f"{stand['qty']} × M3 × 8 hex, brass (Harwin R30-1010802)", "tag": "source"},
             {"k": "Screws", "v": "4 × M3 × 6 flat head; 4 × M3 × 6 pan head", "tag": "source"},
             {"k": "Washers", "v": "M3 external-tooth lock washers", "tag": "source"},
             {"k": "Jack posts", "v": "2 × 4-40 screwlocks (TE 5205818-2)", "tag": "source"},
             {"k": "Machining", "v": "2-3 h by hand (estimate)", "tag": "estimate"},
             {"k": "Torque", "v": "not scheduled yet", "tag": "gap"}],
      min_s=10)

image("Hood, glands, ground stud and lid",
      "A bent aluminum hood covers the terminals, with EMC glands that end the cable shields all the way round. "
      "An M5 stud takes the ground wire to the cabinet's earth bar, and the lid closes on six screws. None of "
      "these screws has a torque yet.",
      "desktop-lpbf/fast-track/control/scan-controller/enclosure/img/enclosure-closed.png",
      caption="The closed box with its hood and glands (scan_enclosure.py)",
      facts=[{"k": "Glands", "v": "2 × LAPP SKINTOP MS-SC-M 16 (EMC), 1 × ST-M 16", "tag": "source"},
             {"k": "Ground", "v": "M5 × 20 stud, 4 mm² to PE", "tag": "source"},
             {"k": "Lid", "v": "six 6-32 screws (with the box)", "tag": "source"},
             {"k": "Shielding at 2 MHz", "v": "53 dB, 59 with a lid gasket", "tag": "model"},
             {"k": "Hood", "v": "1.5 mm 5052-H32, bent at BYU (1.5 h)", "tag": "estimate"},
             {"k": "Torque", "v": "not scheduled yet", "tag": "gap"}],
      gap="Not in PR 498's schedule: torques for the scan controller box (it came after)", min_s=10)

beat("The cabinet stand, first pieces",
     "The control cabinet stands on its own T-slot frame. Its first six pieces go in.",
     [("S1-187", "S1-192")])

beat("The cabinet stand, last pieces",
     "Then its last six: the rails, and the cross-bar for the cabinet's bottom.",
     [("S1-193", "S1-198")])

tq_b9fh = tq_of("S1-198a")
still("Cabinet stand base plates (B9)",
      f"The stand sits on four half-inch base plates. Four M8 flat heads come up into the uprights at {tq_b9fh}, "
      "M6 button heads join the brackets, and twelve M8 bolts go through the bench top. Fifteen M6 taps are still "
      "missing from the plates' drawings.",
      "b9-cabinet-stand.png", "Current model (ft_model.py, S1): B9 base plates under the cabinet stand, highlighted",
      [{"k": "Parts", "v": "4 × 6061-T651 plate, 129 × 90 (B9)", "tag": "source"},
       {"k": "Fasteners", "v": fz_text(rng("S1-198a", "S1-198d")), "tag": "model"},
       {"k": "Tool", "v": tools_of(rng("S1-198a", "S1-198d")), "tag": "source"},
       {"k": "Time", "v": tmin(minutes(rng("S1-198a", "S1-198d"))), "tag": "estimate"},
       {"k": "Open", "v": "15 M6 taps not drawn in the plates", "tag": "gap"}],
      gap="Still open (PR 498): 15 of B9's M6 go into taps the plate drawings lack", ids=[("S1-198a", "S1-198d")])

beat("The stand's tie bars and the cabinet table",
     f"Four more brackets tie the uprights, and eight make the cabinet table, all M6 button heads at {tq_brk}.",
     [("S1-198e", "S1-198f")], visual=clip(rng("S1-193", "S1-198"), cap="v4 render of the stand (the tie bars and "
                                                                         "the table's brackets aren't drawn)"))

beat("The fiber's bend restrictor",
     "A gland on the laser's rear strip keeps the fiber from bending too tight where it leaves.",
     ["S1-200"],
     facts=[{"k": "Part", "v": "Lapp SKINTOP BS-M 16 gland", "tag": "source"}])

beat("The cabinet onto its stand",
     "The steel cabinet goes onto its stand: two M6 screws through its floor into the cross-bar, and button heads "
     "in its four keyhole feet. What goes inside it is chapter 4.",
     [("S1-213", "S1-219b")])

sec("S1 · optics")
beat("The fiber mast and its first brackets",
     "The process fiber gets its own mast, with its first two brackets. The mast's base plate is installation, in "
     "chapter 5.",
     [("S1-258", "S1-264")],
     facts=[{"k": "Parts", "v": "80/20 30-3030 mast, 2 × 30-4302 (L12)", "tag": "source"},
            {"k": "Base plate (B5)", "v": "chapter 5; torques set (PR 498)", "tag": "source"}])

beat("The spare-fiber reel",
     "A spare-fiber reel, a ring of 12 inch pipe on an aluminum disc, goes on the mast on four M6 button heads at "
     f"{tq_of('S1-265a')}.",
     [("S1-265", "S1-265a")],
     facts=[{"k": "Part", "v": "12 in. PVC ring on a Ø380 5052 disc (L12)", "tag": "source"}])

beat("The boom and the drop",
     "Three more brackets carry the boom over the frame, and the drop down to the head.",
     [("S1-266", "S1-274")],
     facts=[{"k": "Brackets", "v": "3 × 80/20 30-4302 (L12)", "tag": "source"}])

TILT_GAP = "Not drawn: the 1.5° head tilt's mount, planned by FT-0 in the box (about Jan 26); v4 hangs the head level"
ch(beat("The head's far-side support",
     "A support plate goes between the cross-beams on the head's far side, on four angle brackets. Its screws "
     "into the head wait for the head: that hole pattern is estimated, and gets measured on the used head the "
     "day it lands, December 22 to 26.",
     [("S1-275", "S1-279b")],
     facts=[{"k": "Parts", "v": "support plate, 4 angle brackets (MK-09)", "tag": "source"}],
     gap="Measure on arrival (Dec 22-26): the used hurrySCAN's far-face hole pattern (MK-09f's screws, estimated)"))

later_beat("Not fitted now: the coaxial photodiode branch",
           "Version 1 built the coaxial photodiode branch here. The budget moved it to after the first coupons. "
           "For now, leave the room behind the mirror block clear.",
           ["MON4", "MK-22"],
           more=[{"text": "Leave clear: the room behind the input mirror block", "value": "now", "tag": "source"},
                 {"text": "Its joints are scheduled anyway (PR 498)", "value": "4-40, M4", "tag": "model"}],
           facts=[{"k": "When", "v": LATER["MON4"]["when"], "tag": "source"},
                  {"k": "Saved now", "v": money(float(LATER["MON4"]["saved_now"]) +
                                                float(LATER["MK-22"]["saved_now"])), "tag": "source"},
                  {"k": "Steps", "v": "S1-280 to S1-286", "tag": "model"}],
           prs=[498])

tq_mk22b = tq_of("S1-287a")
beat("Collimator adapter and collimator",
     f"The collimator adapter goes onto the head's input plate on four M4 socket heads at {tq_mk22b}. The "
     f"collimator goes in, and one more M4 across the slit is set to just {tq_of('S1-288a')}.",
     [("S1-287", "S1-288a")],
     facts=[{"k": "Parts", "v": "adapter MK-22b, the laser's collimator", "tag": "source"}])

ch(beat("Head-plate top flange",
     "A top flange goes across both cross-beams on four M6 socket heads. The head plate hangs from it. The plan "
     "now tilts the head one and a half degrees; that mount isn't drawn yet, so this is the level one.",
     [("S1-289", "S1-289a")],
     facts=[{"k": "Part", "v": "head-plate top flange (MK-09)", "tag": "source"}], gap=TILT_GAP))

ch(beat("Head plate on the table: plate and brackets",
     f"The head's flange plate is built on the table, with six angle brackets on M5 screws at {tq_of('S1-297a')}.",
     [("S1-290", "S1-297a")],
     facts=[{"k": "Parts", "v": "flange plate, 6 angle brackets (MK-09)", "tag": "source"}], gap=TILT_GAP))

ch(beat("Head plate on the table: gussets",
     "Three gussets stiffen it, on M5 flat heads.",
     [("S1-298", "S1-300a")],
     facts=[{"k": "Parts", "v": "3 gussets (MK-09)", "tag": "source"}], gap=TILT_GAP))

beat("The input mirror block and its mount",
     "The 45 degree input mirror block and its kinematic mount go on the plate.",
     [("S1-301", "S1-302")])

ch(beat("The hurrySCAN, its turret and lens cell",
     f"The scan head goes onto the plate on four M6 screws, at an estimated {tq_of('S1-303a')}: the depth of its "
     "threads isn't known until the used head lands, December 22 to 26. Its turret and lens cell follow; they "
     "are drawn from the listing's photos, so they get checked against the head then too.",
     [("S1-303", "S1-306")],
     facts=[{"k": "Part", "v": "SCANLAB hurrySCAN 25, used, bought Dec 18 (L3)", "tag": "source"}],
     gap="Measure on arrival, Dec 22-26: thread depth (torque estimated), turret and lens cell"))

ch(beat("Head labels, input plate, sockets, push-ins",
     "Its labels, input plate, sockets and push-ins finish the table build. Whether its water push-ins take 6 "
     "or 8 millimeter tube gets read off the head when it lands.",
     [("S1-307", "S1-311")],
     facts=[{"k": "Water push-ins", "v": "6 or 8 mm: the CAD draws 6 (review §5)", "tag": "gap"}],
     gap="Measure on arrival: the head's water push-ins, 6 or 8 mm (the CAD draws 6)"))

ch(tight_fz(beat("Head plate onto the machine",
     "The finished head plate is carried over and hung from the top flange, one person lifting and one steadying. "
     "Ten M5 screws go down through the flange, and the brackets go to the beams. It hangs level here: the "
     "planned tilt's mount isn't drawn yet.",
     [("S1-312", "S1-312c")], who="2 people", gap=TILT_GAP)))

ch(still("The head's 1.5° tilt about the bed: a planned part",
         "The review plans to tilt the head one and a half degrees, turned about the bed, not about its own seat, "
         "to keep the laser's back reflection under one watt. A shim alone turns the head about its seat, puts "
         "the lens axis 6 millimeters nearer the plate, and returns 3 watts at one degree. So the mount slots 9 "
         "millimeters toward minus y, and the collar clears the nose's 7.8 millimeter move. The guide beam on two "
         "cards, 50 millimeters apart, checks the sign. Until the mount is fitted, single tracks and pads stay 30 "
         "millimeters or more from the lens axis.",
         "head-tilt.png", "Drawn for v2.1 from review §2 and tilt_cells.json: the mount itself isn't drawn",
         [{"k": "1.5° about the bed", "v": "0.93 W Ø40 bed, 0.89 W T3 blanks (simulated)", "tag": "model"},
          {"k": "Level", "v": "4.3 W Ø40 bed, 4.1 W T3 blanks (simulated)", "tag": "model"},
          {"k": "Shim alone, 1°", "v": "3.0 W; lens axis 6 mm nearer the plate", "tag": "model"},
          {"k": "Mount", "v": "slots 9 mm toward −y (6 mm at 1°)", "tag": "model"},
          {"k": "Sign check", "v": "+0.87 mm per 50 mm at 1° (README §3.2)", "tag": "source"},
          {"k": "Until fitted", "v": "tracks and pads ≥ 30 mm from the lens axis", "tag": "model"}],
         gap="Not drawn: the head tilt's mount (review §2 What to do 6: a CAD run by about Jan 26)",
         min_s=16), "new")

ch(beat("The f-theta lens",
     "The 254 millimeter f-theta lens threads onto the head's output. It's the used LINOS lens bought on "
     "December 18: when it lands, check both faces and its thread, which the review lists as M85 by 1.",
     [("S1-313", "S1-314")],
     facts=[{"k": "Part", "v": "LINOS F-Theta-Ronar, f = 254 mm, used, bought Dec 18 (L4)", "tag": "source"},
            {"k": "Arrives", "v": "Dec 22-28; return window Jan 21-27", "tag": "source"}],
     gap="Check on arrival (Dec 22-28): the lens's thread (M85 × 1 in review §9's table) and both faces"))

beat("Collimator strain relief",
     "A boot on the collimator relieves strain on the fiber.",
     ["S1-315"])

sec("S1 · the deck")
beat("The deck plate",
     f"The aluminum deck plate goes onto the support rails under the head. BYU's shop cuts a {PORT['port_d']:.0f} "
     "millimeter port through it in January, for the build modules.",
     ["S1-316"],
     facts=[{"k": "Part", "v": "deck plate, 306 × 245, 10 mm 6061 (MK-01)", "tag": "source"},
            {"k": "Port", "v": f"Ø{PORT['port_d']:.0f}, 4 tapped holes, 2 dowel holes", "tag": "source"}],
     prs=[562])

beat("Guide-laser target stand, on the table",
     "On the table, an anodized target goes onto its stand on four M3 button heads.",
     [("S1-317", "S1-319a")],
     facts=[{"k": "Parts", "v": "target stand MK-18, 80 × 80 × 3 target", "tag": "source"}])

beat("Target stand onto the deck",
     f"The stand goes on the deck under the lens, on four M5 screws at {tq_of('S1-320a')}, for the guide laser.",
     [("S1-320", "S1-320a")])

beat("The process fiber",
     "The process fiber is laid from the laser along the mast, the boom and the drop to the collimator, never "
     "bent tighter than its minimum radius.",
     ["S1-332"])

beat("Five loop clamps on the fiber",
     "Five cushioned loop clamps hold it, each on an M5 button head.",
     ["S1-333"],
     facts=[{"k": "Clamps", "v": "5 × MS21919 cushioned, 1/4 in. (L12)", "tag": "source"}])

# --- S1 summed up (the fastener and tool beats go back to S1's start)
kit("S1",
    "Here is every fastener S1 drives, {n} in all, in {kinds} kinds. Most are M6 button heads into drop-in "
    "T-nuts, and every screw now has a torque. Lay them out by type.",
    "A 4 and a 6 millimeter hex key do most of S1, with the torque screwdriver that reaches 6 newton meters. The "
    "bench fixings need a 13 millimeter socket, the click wrenches and a drill.",
    more_tools=[{"text": "Drill, for the bench-top holes and the inserts", "value": "B2 to B9", "tag": "source"}])
settled("S1",
        "The schedule added {n} joints at S1 that version 4 never drove: the bench fixings, the reel's disc, the "
        "head's plates, and the target stand.")
model_check("S1",
            "Version 4's model check, run again on the patched procedure, still finds a few parts at S1 that "
            "touch nothing. Most wait for later. The render gate still passes.")
time_table("S1",
           "This chapter's allowances add up to about {t} for S1, for one person. The schedule allows 1 day.",
           "1 day", extra_rows=[("Scan controller box (estimate)", "", 30.0)])

handoff("S1", "Chapter 4 picks up {n} of S1's steps: the cabinet's insides, the cables, and the head's water and "
              "purge hoses.")

beat("S1 reached: the hold point",
     "S1 ends at a hold point: the frame square, level and plumb, every joint at its torque, nothing energized. "
     "The guide-laser and scanner checks are chapter 6.",
     ["S1-335"],
     facts=[{"k": "Now works", "v": "optics hung over the deck; nothing powered", "tag": "source"},
            {"k": "Next check", "v": "guide laser and scanner (ch. 6)", "tag": "source"},
            {"k": "Allowance", "v": "2-4 days for those checks", "tag": "estimate"}],
     auto=False)

# ------------------------------------------------------------------------------------------- S2
sec("S2 · the box around the beam")
title("S2: the box around the beam",
      "A stainless box, a window, a beam tube and a water-cooled dump",
      "S2 closes a stainless box around the beam, with a window in the lid, a beam tube, and a water-cooled dump "
      "for the first full-power checks.")
glance("S2", "S2 has {n} steps and {fz} fasteners in version 4's procedure, three of them the old EKSMA dump's, "
             "which the Kentek doesn't use. The box is an off-the-shelf stainless enclosure, its order still "
             "pending; cutting it is chapter 2.",
       [{"text": "Box (order pending in bought.csv)", "value": "Saginaw SCE-16EL1208SSLP, 304 (E1)", "tag": "source"},
        {"text": "Allowance: 'box cut and fitted'", "value": "1-2 days (ft_progression.py)", "tag": "estimate"}])
BEATS[-1]["v21"] = "changed"
mark("S2")
sec("S2 · the box")
beat("The target stand comes off",
     "First the guide-laser target and its stand come off.",
     [("S2-001", "S2-002")])

beat("Panel studs and the water-line glands",
     "Two collar studs go in for the deck clamps, and two water-line glands into the right wall.",
     [("S2-014", "S2-015")],
     facts=[{"k": "Glands", "v": "2 × M25 × 1.5 IP68, 13-18 mm (E8)", "tag": "source"},
            {"k": "Studs", "v": "2 × 3/8-16 collar studs", "tag": "source"}])

beat("Ground stud and latch cams",
     "A ground stud goes on the hinge wall, and the latch cams under the flange.",
     [("S2-016", "S2-017")])

beat("Concealed hinges and their pins",
     "The two concealed hinges go on, with their pins.",
     [("S2-018", "S2-019")],
     facts=[{"k": "Parts", "v": "2 × Saginaw SCE-3918SS hinge", "tag": "source"}])

beat("Door ground stud and gasket",
     "The door gets its own ground stud and its poured-in gasket, the seal between lid and box.",
     [("S2-020", "S2-021")],
     facts=[{"k": "Seal", "v": "poured-in-place door gasket (E1)", "tag": "source"}])

beat("Inner clamp ring and door label",
     "The window's inner clamp ring goes on the lid.",
     [("S2-022", "S2-023")])

ch(beat("The window stack: ring and window",
     "The window stack is built on the table: the ring, then the 100 millimeter fused silica window in its seat. "
     "That window isn't ordered yet. Edmund's NIR II coated one goes on the January 4 list if its ship date puts "
     "it in hand by about January 22; if not, the other coated part, or the uncoated one for S2 and FT-0.",
     [("S2-024", "S2-026")],
     facts=[{"k": "Window", "v": "Edmund #29-606, Ø100 × 5, NIR II, $905 (L8b)", "tag": "source"},
            {"k": "Ordered", "v": "no: Jan 4, if in hand by about Jan 22 (review §2)", "tag": "gap"},
            {"k": "Else", "v": "#29-605 ($905); #17-561 uncoated ($595)", "tag": "source"}],
     gap="Not ordered: the window (Edmund #29-606, $905); Jan 4 if Edmund's date puts it in hand by about Jan 22"))

tq_win = tq_of("S2-028")
beat("The window stack: flange and 8 screws",
     f"The retaining flange goes over it, and eight M3 by 20 flat heads go in, crisscross, at {tq_win}. The "
     "gaskets' squeeze sets that torque.",
     [("S2-027", "S2-028")])

ch(beat("The window stack onto the lid",
     "The stack goes onto the lid's window bore. Saginaw's own latch cutout stays in the door, under the gasket "
     "face, and the stack's screw hole at 225 degrees breaks into it by 0.87 millimeters. That is a leak path "
     "for the purge: seal it here, at assembly.",
     ["S2-029"],
     facts=[{"k": "Latch cutout", "v": "20.12 mm square, reaches r 58.2 under the gasket (r 47-60)", "tag": "model"},
            {"k": "Breaks in", "v": "the M3 hole at 225°, by 0.87 mm (PR 504's box.md)", "tag": "model"}],
     gap="Seal at assembly: the latch cutout under MK-02a's gasket face; the M3 hole at 225° breaks into it (PR 504)",
     prs=[504]))

beat("The beam tube's center section",
     "The beam tube's center section goes on between lens and window, so the beam is never in the open.",
     [("S2-030", "S2-031")],
     facts=[{"k": "Part", "v": "beam tube center section (MK-10)", "tag": "source"}])

tq_hold = tq_of("S2-008a")
beat("The cover-slide holder",
     f"The cover-slide holder hangs from the inner clamp ring on four M4 by 40 screws at {tq_hold}. The schedule "
     "moved it here, after the window stack it hangs from.",
     ["S2-008", "S2-008a"],
     facts=[{"k": "Part", "v": "cover-slide holder, Ø92 opening (MK-02)", "tag": "source"},
            {"k": "Thread left", "v": "5.4 mm in MK-02c's 6 mm taps", "tag": "model"}],
     gap="Open: a Ø94 bore at (0, −5) for the tilt now, or remake both holders later (about $80)")
BEATS[-1]["v21"] = "changed"

beat("The cover slide",
     "A 1 millimeter cover slide goes in. It is cheap, and takes the spatter instead of the window.",
     ["S2-013"],
     facts=[{"k": "Part", "v": "cover slide, Ø101.6 × 1 mm (L8b)", "tag": "source"}])

beat("The lens collar",
     "The tube's collar clamps onto the lens.",
     ["S2-032"],
     facts=[{"k": "Part", "v": "beam-tube lens collar (MK-10)", "tag": "source"}])

beat("The box onto the rails",
     f"The box goes onto the support rails, a two-person carry. Its floor already has the {PORT['port_d']:.0f} "
     "millimeter port.",
     ["S2-033"], who="2 people",
     facts=[{"k": "Part", "v": "Saginaw 16 × 12 × 8 in. 304 box (E1)", "tag": "source"},
            {"k": "Floor port", "v": f"Ø{PORT['port_d']:.0f}, cut at BYU (PR 562)", "tag": "source"}],
     prs=[562])

tq_box = tq_of("S2-009")
still("Box mounting screws, after the box",
      "Now the box is screwed to the rails through its back: four M6 button heads on bonded sealing washers, at "
      f"{tq_box}. Version 4 drove eight of them before the box was there; the schedule fixed both.",
      "box-screws.png", "Current model (PR 562's FT-1 model): the box's mounting screws, highlighted",
      [{"k": "Fasteners", "v": fz_text(rng("S2-009", "S2-012")), "tag": "model"},
       {"k": "Seal", "v": "bonded sealing washers", "tag": "source"},
       {"k": "Tool", "v": tools_of(rng("S2-009", "S2-012")), "tag": "source"},
       {"k": "Time", "v": tmin(minutes(rng("S2-009", "S2-012"))), "tag": "estimate"}],
      ids=[("S2-009", "S2-012")])

tq_hinge = joint_tq("HINGE")
beat("Hinge screws",
     f"The hinges are screwed to the door with four number ten Torx button heads into nut plates, at {tq_hinge}.",
     ["S2-034"])

beat("The lid onto its hinges",
     "The lid goes onto its hinges.",
     ["S2-035"])

beat("The two quarter-turn latches",
     "Two quarter-turn latches go at the lid's front corners, hand tight, then an eighth of a turn.",
     [("S2-036", "S2-037")])

sec("S2 · the dump")
ch(still("The dump's water: from the tap, to the drain",
         "The dump's water comes first, and it now comes from the tap, not the chiller. From the sink: a vacuum "
         "breaker, a regulator set to 20 psi, a ball valve, then a thermocouple tee, the flowmeter, and a flow "
         "switch set near 3 liters a minute, since the Kentek wants 2.84 liters a minute above 200 watts. The "
         "hose goes in through one wall gland to the dump, back out through the other, past the second tee, to "
         "the drain.",
         "dump-hookup.png", "Drawn for v2.1 from review §5 and the Jan 4 list: v4 draws the dump on the chiller",
         [{"k": "Kentek", "v": "≥ 2.84 L/min above 200 W; 50 psi at most", "tag": "source"},
          {"k": "Tap line", "v": "20 psi regulator, vacuum breaker (review §5)", "tag": "source"},
          {"k": "Drop at 2.84 L/min", "v": "0.55-0.83 bar", "tag": "model"},
          {"k": "Water warms", "v": "about 2.0 K at 400 W", "tag": "model"},
          {"k": "Parts", "v": "tees, FT-110, flow switch, tap kit: the Jan 4 list", "tag": "source"},
          {"k": "Steps (v4)", "v": "S2-038 to S2-039", "tag": "model"}],
         gap="Not in v4: the tap line and its flow switch (v4 draws the dump in the chiller's loop)",
         ids=[("S2-038", "S2-039")], min_s=15))

beat("The step-response detector",
     "The step-response detector goes on the deck, on its post.",
     [("S2-040", "S2-041")],
     facts=[{"k": "Parts", "v": "Thorlabs TR75/M post, DET10A2 (L9b)", "tag": "source"}])

EKS_CAP = "v4 render: the old EKSMA dump, with banjo bolts. The Kentek's 10 mm tubes push into push-to-connects"
b = ch(beat("The Kentek dump on the table: two push-to-connects",
     "On the table, the dump gets its fittings. It's the Kentek bought on December 18, not the EKSMA that "
     "version 4 draws: its two 10 millimeter tubes push into push-to-connect fittings, threaded into Push-Lok "
     "hose barbs. There are no banjo bolts, so no torque here; a leak check on the tap's 20 psi follows.",
     [("S2-042", "S2-044")], auto=False,
     facts=[{"k": "Part", "v": "Kentek ABD-2CNP, 1 kW, bought Dec 18 (L9)", "tag": "source"},
            {"k": "Fittings", "v": "2 NITRA push-to-connects into Parker barbs", "tag": "source"},
            {"k": "Water", "v": "50 psi at most; 2.84 L/min above 200 W", "tag": "source"},
            {"k": "Tool", "v": "hand", "tag": "estimate"}],
     visual=clip(rng("S2-042", "S2-044"), cap=EKS_CAP)))
b["facts"][-1]["v"] = "S2-042 to S2-044 (v4: the EKSMA)"
b.pop("prs", None)                                  # the Kentek isn't in PR 498's procedure

b = ch(still("The dump and its lens, under the window",
         "Under the window the dump sits low, and a small minus 12 millimeter lens spreads the beam over its "
         "target. The lens sits about 120 millimeters above the focal plane, just under the cover-slide holder's "
         "lip, centered within half a millimeter on the guide beam and tilted 2 degrees. The target goes 137 "
         "millimeters or more below the lens. At 140, the spot is 26.6 millimeters and peaks at 144 watts per "
         "square centimeter at 400 watts, under the Kentek's 150. Neither the stand nor the lens holder is drawn "
         "yet, and the lens is needed only if S2 parks the beam, which is decided by December 30.",
         "dump-stack.png", "Drawn for v2.1 from shop/duck/out/dump_lens.txt: the stand and lens holder aren't drawn",
         [{"k": "Lens", "v": "Edmund #21-027, −12 mm, $145 (Jan 4 list)", "tag": "source"},
          {"k": "Lens height", "v": "h ≈ 120 mm: the holder's lip is at z 125.5", "tag": "model"},
          {"k": "Target", "v": "137 mm or more below the lens; 140 drawn", "tag": "model"},
          {"k": "Spot at 400 W", "v": "26.6 mm, 144 W/cm² (Kentek: under 150)", "tag": "model"},
          {"k": "Centering", "v": "±0.5 mm on the guide beam: 0.09 W on the rim", "tag": "model"},
          {"k": "Steps (v4)", "v": "S2-045 to S2-046 (v4: the EKSMA on one M6)", "tag": "model"}],
         gap="Not drawn: the Kentek's stand (MK-31) and the lens holder; the lens only if S2 parks the beam (Dec 30)",
         ids=[("S2-045", "S2-046")], min_s=20))
b.pop("prs", None)

beat("The lid's interlock switch and key",
     "A safety switch goes on the box for the lid, with its key on the door. Chapter 4 wires it into the safety "
     "relay.",
     [("S2-047", "S2-048")],
     facts=[{"k": "Parts", "v": "Omron D4NS-2CF, D4DS-K1 key (S5)", "tag": "source"}])

beat("The beam tube's interlock switch",
     "A tongue switch on the beam tube's collar breaks the chain if the tube opens.",
     ["S2-049"],
     facts=[{"k": "Part", "v": "Omron D4NS-2CF tongue switch (S5)", "tag": "source"}])

b = ch(beat("The dump's water lines through the wall glands",
     "The dump's water lines go through the two right-wall glands. Each gland grips 13 to 18 millimeters, so it "
     "takes the 3/8 inch Push-Lok hose, 15.9 millimeters across, not the Kentek's 10 millimeter tube: the "
     "push-to-connect joint sits inside the box. No banjo bolts and no crowfoot now; the tubes push in by hand.",
     [("S2-070", "S2-071")], auto=False,
     facts=[{"k": "Glands", "v": "2 × M25 × 1.5 IP68, grip 13-18 mm (E8)", "tag": "source"},
            {"k": "Through them", "v": "3/8 in. Push-Lok hose, Ø15.9 (parts.csv E8)", "tag": "source"},
            {"k": "Kentek's tube", "v": "Ø10: its push-to-connect sits inside the box", "tag": "model"},
            {"k": "Tool", "v": "hand", "tag": "estimate"}],
     visual=clip(rng("S2-070", "S2-071"), cap=EKS_CAP)))
b["facts"][-1]["v"] = "S2-070 to S2-071 (v4: banjo bolts)"
b.pop("prs", None)

beat("The deck clamp cups",
     "Two clamp cups go over the front studs, each on a 3/8 inch nut.",
     [("S2-077", "S2-080")],
     facts=[{"k": "Parts", "v": "2 × clamp cup, turned 6061 (MK-01)", "tag": "source"}])

beat("The deck plate into the box",
     "The deck plate moves from the rails into the box, its port over the floor's.",
     ["S2-084"])

# --- S2 summed up
kit("S2",
    "S2 drives {n} fasteners in {kinds} kinds. The window's flat heads, the latches and the hinge screws now have "
    "their real types.",
    "Lay out 4, 3 and 2 millimeter keys, a T25 bit, a 9/16 inch socket and the torque screwdrivers. The old "
    "dump's 13 millimeter crowfoot is gone with its banjo bolts.")
for b in BEATS:
    if b["heading"] in ("S2: every fastener, and its torque", "S2: the tools to lay out first"):
        b["v21"] = "changed"
seals("S2",
      "S2 makes the box a closed volume. Here are its seals in order. The leak check at FT-0's hold point, in "
      "chapter 6, finds any that is not seated.",
      [{"text": "Dump water-line glands, 2 × M25 IP68, right wall", "value": "S2-015", "tag": "model"},
       {"text": "Poured-in-place door gasket (comes with the box)", "value": "S2-021", "tag": "model"},
       {"text": f"Window stack: Ø100 window, 8 × M3 × 20 at {tq_win}", "value": "S2-024", "tag": "model"},
       {"text": "Latch cutout under the gasket: seal the M3 at 225°", "value": "S2-029", "tag": "gap"},
       {"text": f"Box mounting screws, M6, bonded washers, {tq_box}", "value": "S2-009", "tag": "model"},
       {"text": "Thermocouple tees on the dump's water lines", "value": "S2-038", "tag": "model"},
       {"text": "Kentek's 10 mm tubes into 2 push-to-connects", "value": "S2-044", "tag": "source"},
       {"text": "Push-Lok hose on the barbs; 20 psi from the tap", "value": "S2-070", "tag": "source"}],
      prs=[498, 504])
BEATS[-1]["v21"] = "changed"
time_table("S2",
           "S2 adds up to about {t} of hands-on time; the schedule allows 1 to 2 days.",
           "1-2 days")
BEATS[-1]["v21"] = "changed"

handoff("S2", "Chapter 4 picks up {n} of S2's steps: the interlocks, the safety relay, the thermocouples and "
              "their cables.")

beat("S2 reached: the hold point",
     "S2 ends at a hold point: earth, then the interlock chain with emission inhibited, then the full-power "
     "checks into the dump, in chapter 6.",
     ["S2-102"],
     facts=[{"k": "Now works", "v": "a closed box round the beam", "tag": "source"},
            {"k": "Next check", "v": "earth, interlocks, power into the dump (ch. 6)", "tag": "source"},
            {"k": "Allowance", "v": "1-2 days (ft_progression.py)", "tag": "estimate"}],
     auto=False)

# ------------------------------------------------------------------------------------------- FT-0
sec("FT-0 · the shallow Ø40 module")
title("FT-0: the shallow Ø40 module and the first-track hardware",
      "The heated Ø40 cassette, now the first of three build modules; its rod and seal; the cross-flow nozzle",
      "FT-0 swaps the dump for the shallow 40 millimeter module: version 1's heated cassette, now the first of "
      "three modules on one port and one drive. Until FT-1, a collar holds its plate at the powder plane.")
glance("FT-0", "Most of FT-0's {n} steps are wiring and gas, which chapter 4 shows. Here are the mechanical ones.",
       [{"text": "Allowance: 'FT-0 assembled in the box'", "value": "1-2 days (ft_progression.py)", "tag": "estimate"}])
mark("FT-0")
sec("FT-0 · out with the dump")
b = ch(beat("The dump and its water lines come out",
     "First the dump and its water lines come out. The Kentek's tubes pull out of their push-to-connects by "
     "hand, where version 4 undoes banjo bolts with a wrench.",
     [("FT-0-001", "FT-0-003")], auto=False,
     facts=[{"k": "Part", "v": "Kentek ABD-2CNP, with its lens if S2 used one", "tag": "source"},
            {"k": "Tool", "v": "hand: press the collet, pull the tube", "tag": "estimate"}],
     visual=clip(rng("FT-0-001", "FT-0-003"),
                 cap="v4 render: the old EKSMA's banjo bolts. The Kentek's tubes pull out of push-to-connects")))
b["facts"][-1]["v"] = "FT-0-001 to FT-0-003 (v4: the EKSMA)"

ch(beat("The detector, glands, stand and fittings come out",
     "Then the detector, the hoses from the glands, the stand and the fittings. The tap line's tees and "
     "flowmeter come off with them.",
     [("FT-0-004", "FT-0-009")],
     visual=clip(rng("FT-0-004", "FT-0-009"), cap="v4 render: the old EKSMA's stand; the Kentek's isn't drawn")))

sec("FT-0 · the shallow Ø40 module")
PS_GAP = "Not drawn: port plate S, due Dec 28; made Jan 6-8 in 117 EB, else Xometry \"Fastest\" (about $320)"
ch(still("The shallow Ø40 is the first of three modules",
      "The shallow module is unchanged: a well block with a 40 millimeter bore, and a heated plate stack on a "
      f"hollow rod. What changed is under it: the rod passes the {PORT['port_d']:.0f} millimeter port, and the "
      "rod gland plate, MK-07, is skipped. Port plate S replaces it and seals the port from below. It is drawn "
      "by December 28, and made in BYU's shop January 6 to 8.",
      "shallow-d40.png", "Current model: the shallow Ø40's parts as ft_model.py draws them; MK-07 is skipped",
      [{"k": "Bore", "v": SWAP["bore"][0], "tag": "source"},
       {"k": "Stroke", "v": SWAP["stroke"][0], "tag": "source"},
       {"k": "Builds", "v": SWAP["what it builds"][0], "tag": "source"},
       {"k": "Seal", "v": SWAP["seal at the box floor"][0].replace(" (MK-07 redrawn)", "")[:60], "tag": "source"},
       {"k": "Bought Dec 18", "v": "MK-03, MK-04, 10 MK-05; not MK-07", "tag": "source"},
       {"k": "Port plate S", "v": "drawn by Dec 28; 117 EB Jan 6-8, about 6 h", "tag": "model"}],
      gap=PS_GAP, prs=[562]))

beat("Heater and thermocouple leads, ready",
     "The heater and thermocouple leads are prepared first.",
     [("FT-0-021", "FT-0-022")])

beat("On the table: four Macor standoffs",
     "On the table, four Macor standoffs hold the hot well block off the deck. All three modules sit on these, so "
     "the powder plane is the same for each.",
     [("FT-0-023", "FT-0-027")],
     facts=[{"k": "Parts", "v": "4 × Macor standoff (H4)", "tag": "source"}], prs=[562])

tq_wb = tq_of("FT-0-028a")
beat("The well block and its thermocouple",
     f"The well block goes on them, on four M3 by 35 screws at an estimated {tq_wb}: the Macor sets it low. A "
     "thermocouple goes into it.",
     [("FT-0-028", "FT-0-029")],
     facts=[{"k": "Part", "v": "well block, Ø40.00 bore (MK-03)", "tag": "source"}])

beat("Heater plate, two heaters, thermocouple",
     "The heater plate is the piston's head. It goes on the rod with a set screw, then two 50 watt heaters and a "
     "thermocouple go in.",
     [("FT-0-030", "FT-0-032")],
     facts=[{"k": "Heaters", "v": "2 × Ø6 × 20 mm, 24 V, 50 W (H1)", "tag": "source"},
            {"k": "Part", "v": "heater plate Ø39.8 × 24 (MK-04)", "tag": "source"},
            {"k": "When it lands", "v": "MK-04 in MK-03: 0.20-0.25 mm play (§3)", "tag": "model"}],
     gap="Flag (PR 498): MK-04's hole D must be tapped to the socket, or no set screw reaches the rod")
BEATS[-1]["v21"] = "changed"

ch(still("If the discs come plain: countersink 30 holes",
         "The ten substrate discs were bought on December 18, and Xometry makes a part from its model unless a "
         "note says otherwise. The model's disc is 39.60 across, with three plain 2.4 millimeter holes and no "
         "countersinks. Either diameter fits the bore. But plain holes leave the M2 flat heads about 1.2 "
         "millimeters proud, so countersink all 30 holes on the drill press first, about an hour.",
         "mk05-discs.png", "Drawn for v2.1 from review §3: the drawing against the model Xometry makes from",
         [{"k": "As drawn", "v": "Ø39.80, countersunk Ø4.4, blasted top", "tag": "source"},
          {"k": "As modeled", "v": "39.60 across; 3 plain Ø2.4 holes", "tag": "model"},
          {"k": "Play in MK-03", "v": "0.200-0.250 mm drawn, 0.387-0.438 mm modeled", "tag": "model"},
          {"k": "Plain holes", "v": "M2 flat heads about 1.2 mm proud", "tag": "model"},
          {"k": "Countersink", "v": "30 holes, about 1 h on the drill press", "tag": "estimate"},
          {"k": "Blasting", "v": "no blast cabinet on any list", "tag": "gap"}],
         gap="If they come plain: countersink all 30 holes (about 1 h) before the substrate goes on",
         min_s=14), "new")

tq_sub = tq_of("FT-0-033a")
ch(beat("The substrate disc",
     f"The substrate disc goes on three M2 flat heads, set cold to just {tq_sub}, and not re-torqued hot. Its "
     "top face is likely machined, not bead-blasted: no blast cabinet is on any list, and that matters for the "
     "first 50 watt shot.",
     [("FT-0-033", "FT-0-033a")],
     facts=[{"k": "Part", "v": "substrate disc Ø39.8 × 6 (MK-05)", "tag": "source"}],
     gap="Not on any list: a blast cabinet. The discs likely come machined; the 50 W first shot wants a blasted top"))

beat("The rope wiper and the overflow cup",
     "A fiberglass rope wiper seals the plate's edge, and the overflow cup catches what the blade pushes past. "
     "Port plate S needs a boss up to the cup's floor, or the cup loses half its footing. Port plate S isn't "
     "drawn yet, so neither is its boss.",
     [("FT-0-034", "FT-0-035")],
     facts=[{"k": "Seal", "v": "fiberglass rope, 3 mm (H4)", "tag": "source"},
            {"k": "Part", "v": "overflow cup (MK-16)", "tag": "source"},
            {"k": "Cup floor left", "v": f"{PORT['overflow_cup_floor_left_mm2']:.0f} of "
                                         f"{PORT['overflow_cup_footprint_mm2']:.0f} mm² without the boss",
             "tag": "model"}], gap="Not drawn: port plate S and its boss (by Dec 28, PR 562)", prs=[562])
BEATS[-1]["v21"] = "changed"

beat("The module onto the deck",
     "The module goes onto the deck, over the port.",
     ["FT-0-036"])

beat("The spreader bar, parked",
     "For FT-0, powder is spread by hand, with a ground spreader bar.",
     ["FT-0-037"],
     facts=[{"k": "Part", "v": "spreader bar, 48 mm, ground edge (M4)", "tag": "source"}])

beat("The block's thermocouple lead",
     "The block's thermocouple lead is bent into place.",
     ["FT-0-038"])

beat("The rod collar",
     "The rod collar holds the plate at the powder plane until the drive arrives.",
     ["FT-0-039"],
     facts=[{"k": "Part", "v": "rod collar (MK-17)", "tag": "source"}])

beat("The piston rod and its potted plug",
     "The rod goes up into the heater plate. Its potted plug brings the heater wires out, outside the gas "
     "boundary.",
     [("FT-0-042", "FT-0-043")],
     facts=[{"k": "Part", "v": "piston rod (MK-06)", "tag": "source"}])

b = ch(beat("The rod's seal under the port: port plate S",
     "The rod's seal goes on under the box. Version 4 draws the old gland plate, MK-07, which was skipped: as "
     "drawn it can't seal the 57 millimeter port. Port plate S replaces it, a 100 millimeter flange with a face "
     "O-ring and two rod-seal grooves. It is drawn by December 28 and made in BYU's shop January 6 to 8, about "
     "6 hours; if not, Xometry's US-made fastest tier, about $320.",
     [("FT-0-044", "FT-0-048")], auto=False,
     facts=[{"k": "Seals", "v": "2 × AS568-112 rod seals, a face O-ring", "tag": "source"},
            {"k": "Part", "v": "Ø100 flange, boss, 2 dowels, 4 × M5 (§4)", "tag": "source"},
            {"k": "Made", "v": "117 EB, Jan 6-8, about 6 h (3-13)", "tag": "model"},
            {"k": "Fallback", "v": "Xometry US-made \"Fastest\", about $320", "tag": "estimate"}],
     visual=clip(rng("FT-0-044", "FT-0-048"), cap="v4 render: MK-07 as drawn (skipped; port plate S replaces it)"),
     gap=PS_GAP, prs=[562]))
b["facts"][-1]["v"] = "FT-0-044 to FT-0-048 (v4: MK-07)"
b["prs"] = [562]

beat("Lead terminal bracket and block",
     "The lead terminal bracket goes on after the gland plate, on two M3 screws, with its terminal block.",
     [("FT-0-040", "FT-0-041")],
     facts=[{"k": "Part", "v": "lead terminal bracket (MK-17)", "tag": "source"}])

sec("FT-0 · box fittings and the cross-flow")
beat("Back to the bench: blanking plugs and a spare gland",
     "Back at the bench, the right-wall glands get blanking plugs, and a spare gland goes in the back.",
     [("FT-0-049", "FT-0-051")],
     facts=[{"k": "Parts", "v": "2 × M25 blanking plug (E8), M16 gland (H3)", "tag": "source"}])

beat("The lid back, and the leads' gland",
     "The lid goes back on, and a gland goes in for the well block's leads.",
     [("FT-0-052", "FT-0-053")],
     facts=[{"k": "Part", "v": "IP68 M20 cable gland (H3)", "tag": "source"}])

beat("The argon feed bulkhead",
     "The argon feed bulkhead goes through the left wall.",
     ["FT-0-054"],
     facts=[{"k": "Part", "v": "3/8 in. bulkhead union", "tag": "source"}])

beat("The slot nozzle, its feed tube and reducer",
     f"The slot nozzle sits at the plate's edge on two M3 screws at {tq_of('FT-0-055a')}, with its feed tube to "
     "the bulkhead.",
     [("FT-0-055", "FT-0-057")],
     facts=[{"k": "Part", "v": "slot nozzle, 45 × 4 mm (MK-11)", "tag": "source"}])

beat("The exhaust collector",
     "The exhaust collector sits opposite, on two M3 screws, and takes the argon, fume and spatter to the filter.",
     [("FT-0-058", "FT-0-058a")],
     facts=[{"k": "Part", "v": "exhaust collector (MK-11)", "tag": "source"}])

cfd = (ROOT / FT / "README.md").read_text()
jet = rx(cfd, r"the jet crosses the build area at ([\d.–-]+ m/s)")
capt = rx(cfd, r"carries ([\d–-]+ %) of the fume")
_slot = r"\| (\d+ × \d+) mm slot, one hose, ~(\d+) L/min"
SLOT_MM, SLOT_LPM = rx(cfd, _slot), rx(cfd, _slot, 2)
SLOT = SLOT_MM.replace(" × ", " by ") + " millimeter"
still("Nozzle and collector, as the CFD sized them",
      f"The CFD sized them: a {SLOT} slot sends a jet across the build area at {jet}, carrying {capt} of the fume "
      "released just above the bed into the collector, while barely stirring the powder.",
      "nozzle-collector.png", "PR 562's model: MK-11 nozzle and collector (here on the tall Ø40's well top)",
      [{"k": "Slot", "v": f"{SLOT_MM} mm, about {SLOT_LPM} L/min", "tag": "source"},
       {"k": "Jet over the plate", "v": jet, "tag": "model"},
       {"k": "Fume caught", "v": capt + " (0.5-3 mm up)", "tag": "model"},
       {"k": "Bed shear", "v": "0.03-0.05 Pa (pick-up 0.053)", "tag": "model"},
       {"k": "CFD", "v": "OpenFOAM, README §3.4", "tag": "source"}])

image("The CFD behind the nozzle",
      "This is that CFD: the speed across the plate, from the nozzle to the collector.",
      "desktop-lpbf/analysis/out/cfd/midplane_fine.png",
      caption="analysis/out/cfd: midplane speed, fine mesh (OpenFOAM)",
      facts=[{"k": "Model", "v": "OpenFOAM, isothermal, leak-free", "tag": "source"},
             {"k": "Jet", "v": jet, "tag": "model"},
             {"k": "Purge (diffuser low)", "v": "3.1 min to 1000 ppm", "tag": "model"}], min_s=6)

later_beat("Not fitted now: the camera and light ports",
           "Version 1 fitted the camera and light ports here. The budget moved them to after the first coupons; "
           "spreading is judged by eye through the door. Their places stay clear.",
           ["MON1", "MON2", "MK-19", "MK-20", "MK-21"],
           facts=[{"k": "When", "v": LATER["MON1"]["when"], "tag": "source"},
                  {"k": "Steps", "v": "FT-0-065 to FT-0-084", "tag": "model"},
                  {"k": "Lid's camera bore", "v": "cut now, or later?", "tag": "gap"}])
BEATS[-1]["gap"] = "Not settled: whether the lid's camera port and the light port holes are cut now, and blanked"

# --- FT-0 summed up
kit("FT-0",
    "FT-0 drives {n} small fasteners here, in {kinds} kinds, on the smallest torque screwdrivers.",
    "Its tools: the two smallest torque screwdrivers and small hex keys. The Kentek's tubes come out by hand, so "
    "the old dump's 13 millimeter wrench isn't needed.")
for b in BEATS:
    if b["heading"] in ("FT-0: the tools to lay out first",):
        b["v21"] = "changed"
seals("FT-0",
      "FT-0 adds the seals around the powder bed: the potted plug, the rod seal, the wall glands and the feed "
      "bulkhead.",
      [{"text": "Potted lead plug, vacuum epoxy", "value": "FT-0-043", "tag": "model"},
       {"text": "Rod seals: 2 × AS568-112, in port plate S", "value": "not drawn", "tag": "gap"},
       {"text": "Port plate S's face O-ring on the Ø57 port", "value": "not drawn", "tag": "gap"},
       {"text": "Blanking plugs in the dump's water-line glands", "value": "FT-0-050", "tag": "model"},
       {"text": "IP68 cable glands: M16 spare, M20 for the leads", "value": "FT-0-051", "tag": "model"},
       {"text": "Argon feed bulkhead union, 3/8 in., left wall", "value": "FT-0-054", "tag": "model"},
       {"text": "Exhaust bulkheads, diffuser, door vent, probe", "value": "ch. 4", "tag": "model"}],
      prs=[562])
BEATS[-1]["v21"] = "changed"
time_table("FT-0",
           "FT-0's mechanical steps add up to about {t}; the schedule's 1 to 2 days include chapter 4's wiring "
           "and gas.",
           "1-2 days")
BEATS[-1]["v21"] = "changed"

handoff("FT-0", "Chapter 4 picks up {n} of FT-0's steps, by far the most: the I/O, the gas panel, the exhaust and "
                "its filter, and the instruments.")

beat("FT-0 reached: the hold point",
     "FT-0 ends at a hold point: a leak check, the oxygen monitors, the heater cutout and a powder-free heat-up. "
     "Then the first single tracks.",
     ["FT-0-285"],
     facts=[{"k": "Now works", "v": "a heated Ø40 well, hand-spread powder", "tag": "source"},
            {"k": "Next check", "v": "leak, O2, heater cutout (ch. 6)", "tag": "source"},
            {"k": "Allowance", "v": "1-2 days (ft_progression.py)", "tag": "estimate"}],
     auto=False)

# ------------------------------------------------------------------------------------------- FT-1
sec("FT-1 · drive, recoater, hopper, modules")
title("FT-1: screw drive, recoater, hopper, modules",
      "A BYU-built screw piston through the bench, a used Zaber recoater, the hopper, the tall Ø40 and the T3",
      "FT-1 makes layers. A BYU-built screw drive lowers the plate, a used Zaber stage moves a hopper and blade "
      "across it, and four more heaters hold the block's temperature. Then the tall module and the T3 join the "
      "shallow one.")
card_list("FT-1 now, against version 1",
          "The Zaber piston is gone; the screw drive takes its place, hung from the support rails through the "
          "bench top. The recoater is a used stage with the same envelope. The acoustic sensor waits. Two more "
          "modules come in.",
          "FT-1's mechanical parts, now",
          [{"text": "Piston: BYU-built SFU1204 screw drive, 120 mm stroke", "value": "was Zaber X-VSR20A",
            "tag": "source"},
           {"text": "Recoater: used Zaber X-LSM150A (eBay)", "value": "was X-LSM150B", "tag": "source"},
           {"text": "Hopper and cord blade (MK-08)", "value": "unchanged", "tag": "source"},
           {"text": "Four more well-block heaters, the box fan", "value": "unchanged", "tag": "source"},
           {"text": "Acoustic emission sensor (MON5)", "value": "later", "tag": "source"},
           {"text": f"Tall Ø40 module ({PIECE['tall Ø40 (new)'][1]})", "value": "new", "tag": "source"},
           {"text": f"T3 module ({PIECE['T3 (in PR 557)'][1]})", "value": "now", "tag": "source"},
           {"text": f"Shared interface ({PIECE['shared interface'][1]})", "value": "new", "tag": "source"},
           {"text": f"Now, after the Dec 18 orders: {money(SUM21['now_total'])}", "value": f"{money(SUM21['headroom'])} "
                                                                                     "under", "tag": "model"}],
          min_s=14, prs=[562])
BEATS[-1]["v21"] = "changed"   # v2.1: PR 562's $34,029 (Dec 17) becomes check.py's total after the Dec 18 orders

mark("FT-1")
sec("FT-1 · out with the hand-spreading parts")
beat("Gas-side parts come off",
     "The FT-0 parts the upgrade changes come off first, mostly gas-side; chapter 4 refits them.",
     [("FT-1-001", "FT-1-011")])

beat("Spreader bar, rod collar, lead bracket come off",
     "Then the spreader bar, the rod collar and the lead bracket come off: the drive holds the rod now.",
     [("FT-1-012", "FT-1-021")])

sec("FT-1 · the BYU screw drive")
OPEN_X, OPEN_Y = OPEN["x"], OPEN["y"]
still("First, the opening in the bench top",
      f"The drive goes deep: its motor hangs {MOTOR_DEPTH:.0f} millimeters below the bench top, so the top needs "
      f"an opening at least {OPEN_W:.0f} by {OPEN_H:.0f} millimeters, offset toward the drive. It is cut when the "
      "bench is installed, in chapter 5, before the drive goes in.",
      "bench-opening.png", "PR 562's model: the opening the drive needs, bench top drawn see-through",
      [{"k": "Opening", "v": f"≥ {OPEN_W:.0f} × {OPEN_H:.0f} mm", "tag": "model"},
       {"k": "About the well", "v": f"x {OPEN_X[0]:g} to {OPEN_X[1]:+g}, y ±{OPEN_Y[1]:g}", "tag": "model"},
       {"k": "Motor under the top", "v": f"{MOTOR_DEPTH:.1f} mm", "tag": "model"},
       {"k": "To the bench frame", "v": f"{FRAME_CLR:.0f} mm", "tag": "model"},
       {"k": "Not enough", "v": "a Ø75 hole, or 60 mm risers", "tag": "model"},
       {"k": "Fallback", "v": "162 mm risers (A44, later)", "tag": "source"}],
      prs=[562], min_s=10)

still("The hanger and tower plates",
      "The drive hangs from the frame, not the bench: a half-inch hanger plate across both support rails, and a "
      "tower plate down through the opening. BYU cuts both. Their screws aren't drawn yet.",
      "drive-hanger.png", "PR 562's model: hanger and tower plates (A43), highlighted",
      [{"k": "Parts", "v": "hanger plate, tower plate, 1/2 in. 6061", "tag": "source"},
       {"k": "Stock", "v": "A43, $109.27 for the drive and ports", "tag": "source"},
       {"k": "Made", "v": "at BYU (labor)", "tag": "source"},
       {"k": "Fasteners", "v": "not drawn, not scheduled", "tag": "gap"},
       {"k": "Time", "v": "45 min", "tag": "estimate"}],
      gap="Not designed yet: the drive's screws and torques (PR 562 draws no bolts; PR 498 predates it)", prs=[562])

still("Rails, ball screw and its supports",
      "Two MGN12 rails go on the tower plate, and the ball screw between its fixed and floating supports. The "
      "plan mounts the kit flipped, motor at the bottom; the model draws it the other way up, at the same depth. "
      f"The carriage travels {DRV['travel_between_hard_stops_mm']:g} millimeters between hard stops.",
      "drive-screw.png", "PR 562's model: rails, screw and supports (the kit as drawn, not yet flipped)",
      [{"k": "Screw", "v": "SFU1204 C7, 250 mm (A07)", "tag": "source"},
       {"k": "Rails", "v": "2 × MGN12, 200 mm (A08)", "tag": "source"},
       {"k": "Travel", "v": f"{DRV['travel_between_hard_stops_mm']} mm between stops", "tag": "model"},
       {"k": "Over-travel", "v": f"{DRV['over_travel_top_mm']} top, {DRV['over_travel_bottom_mm']} bottom (mm)",
        "tag": "model"},
       {"k": "Screw to tube axis", "v": f"{DRV['screw_axis_to_tube_axis_mm']:.0f} mm", "tag": "model"}],
      gap="Not drawn: the kit flipped (BF10 up, BK10 and motor down), as the plan says to mount it", prs=[562])

still("The carriage arm and the nut",
      "The carriage arm is one piece of half-inch aluminum: a plate on the two carriages, a bracket for the ball "
      "nut, and an arm that reaches under the well to the rod.",
      "drive-carriage.png", "PR 562's model: carriage arm, nut and carriages, highlighted",
      [{"k": "Parts", "v": "carriage arm (A43), 2 × MGN12H (A08)", "tag": "source"},
       {"k": "Nut", "v": "SFU1204 ball nut (A07)", "tag": "source"},
       {"k": "Fasteners", "v": "not drawn, not scheduled", "tag": "gap"},
       {"k": "Time", "v": "30 min", "tag": "estimate"}],
      prs=[562])

still("Motor, coupler and bracket",
      "Under the screw go the bracket, a jaw coupler, and a closed-loop NEMA 17 stepper. On the 4 millimeter lead "
      f"it gives about {THRUST} newtons, about {THRUST_X} times the T3's worst load.",
      "drive-motor.png", "PR 562's model: motor, coupler and bracket, highlighted; bench top see-through",
      [{"k": "Motor", "v": "closed-loop NEMA 17, 1-CL42T kit (A09)", "tag": "source"},
       {"k": "Coupler", "v": "jaw, Ø25 × 30 (A10)", "tag": "source"},
       {"k": "Thrust", "v": "about 294 N usable", "tag": "source"},
       {"k": "Under the bench top", "v": f"{MOTOR_DEPTH:.1f} mm", "tag": "model"},
       {"k": "Parts, drive", "v": "about $350 (budget-35k)", "tag": "source"}],
      prs=[562])

ids_txt = ", ".join(f"{v} for the {k}" for k, v in IDS.items())
still("The rod clamp and the module plug",
      "At the arm's end, a split collar clamps the rod; every module's rod is cut to meet it at the same height. "
      "The module plug carries the heaters, thermocouples and an ID resistor, so the software knows which module "
      "is in, and stops on a mismatch.",
      "drive-clamp.png", "PR 562's model: rod clamp and module plug, highlighted",
      [{"k": "Clamp", "v": "split collar Ø32 × 20 (A43)", "tag": "source"},
       {"k": "Plug", "v": "3 Powerpole PP15/45 pairs, 2 mini type K", "tag": "source"},
       {"k": "ID resistors", "v": "; ".join(f"{v} {k}" for k, v in list(IDS.items())[:4])[:70], "tag": "source"},
       {"k": "Mismatch", "v": "MODULE_MISMATCH (ftctl)", "tag": "source"},
       {"k": "Crimper", "v": "Powerpole crimper needed", "tag": "source"}],
      prs=[562])

image("Home, limits and the linear scale",
      "The drive also gets home and over-travel switches and a magnetic linear scale, not drawn yet. They wire to "
      "the piston and hopper board, on a printed carrier in the cabinet; chapter 4 wires it.",
      "desktop-lpbf/fast-track/control/custom-pcbs/img/phb-block.png",
      caption="The piston and hopper board's block diagram (control/custom-pcbs, issue 552)",
      facts=[{"k": "Switches", "v": "inductive home and over-travel", "tag": "source"},
             {"k": "Scale", "v": "AS5311 on a 1 mm strip", "tag": "source"},
             {"k": "Board", "v": "Pico 2; driver stays the bought CL42T", "tag": "source"},
             {"k": "Mount", "v": "printed DIN carrier, in the cabinet", "tag": "source"}],
      gap="Not drawn: the drive's switches and scale, and their brackets", min_s=8)

sec("FT-1 · recoater and hopper")
beat("The recoater stage on the deck",
     f"The recoater stage goes onto the deck on eight M3 screws at {tq_of('FT-1-043a')}. It is the used X-LSM150A "
     "now, with the same envelope as the stage version 4 drew, but no encoder, so it re-homes every few layers.",
     [("FT-1-043", "FT-1-044")],
     facts=[{"k": "Stage", "v": "Zaber X-LSM150A, used (eBay)", "tag": "source"},
            {"k": "Top speed", "v": "26 mm/s, against 40 studied", "tag": "source"}])

beat("The stage's carriage",
     "Its carriage is the moving block the hopper bolts to.",
     ["FT-1-045"])

beat("The hopper: two walls, four rivets",
     "The hopper is two bent stainless walls, joined by four blind rivets.",
     [("FT-1-046", "FT-1-048")],
     facts=[{"k": "Part", "v": "hopper 20 × 46, 0.79 mm 304 (MK-08)", "tag": "source"}])

beat("The silicone cord blade",
     "A 3 millimeter silicone cord is the blade.",
     ["FT-1-049"],
     facts=[{"k": "Blade", "v": "silicone cord, 3 mm, 46 long", "tag": "source"}])

beat("The cord clamp",
     f"Its clamp takes two tiny M2 screws at {tq_of('FT-1-051')}.",
     [("FT-1-050", "FT-1-051")])

beat("Vibration motor saddle and ties",
     "A saddle and two ties go on the hopper for the motor.",
     ["FT-1-052"])

beat("The vibration motor and its weight",
     "The vibration motor shakes one dose out of the hopper's slit; the piston and hopper board drives it.",
     [("FT-1-053", "FT-1-054")],
     facts=[{"k": "Motor", "v": "QFF-130DHVZ-12290, 12 V (M3)", "tag": "source"}])

beat("The carriage bracket and arm",
     "The carriage bracket and arm join the hopper on three M3 screws.",
     [("FT-1-055", "FT-1-057")],
     facts=[{"k": "Part", "v": "carriage bracket and arm (MK-08)", "tag": "source"}])

beat("The hopper onto the carriage",
     "The hopper goes onto the carriage on four M3 socket heads.",
     [("FT-1-058", "FT-1-059")])

beat("The stage shield",
     f"The shield goes over the stage, on three M3 screws at {tq_of('FT-1-060a')}, after the hopper's screws it "
     "covers.",
     [("FT-1-060", "FT-1-060a")],
     facts=[{"k": "Part", "v": "stage shield (MK-12)", "tag": "source"}])

sec("FT-1 · heater and fan")
beat("Four more heaters in the well block",
     "Four more 50 watt heaters go into the well block.",
     ["FT-1-062"],
     facts=[{"k": "Heaters", "v": "4 × Ø6 × 20 mm, 24 V, 50 W (H1)", "tag": "source"}])

beat("The box fan, on the table",
     "On the table, the 120 millimeter fan goes on its bracket with its guard, on four M4 screws and lock nuts.",
     [("FT-1-064", "FT-1-066a")],
     facts=[{"k": "Part", "v": "ebm-papst 4414 F, LZ30-4 guard (E7)", "tag": "source"}])

beat("The box fan onto the machine",
     "The fan blows on the box's back wall. Its bracket goes on four M4 screws into closed-end rivet nuts, which "
     "keep the box sealed. That joint is proposed: the model has no holes there.",
     [("FT-1-067", "FT-1-067a")],
     gap="Proposed (PR 498): closed-end M4 rivet nuts in the box wall for the fan bracket")

later_beat("Not fitted now: acoustic emission, the Zaber piston",
           "Two of version 1's parts wait: the acoustic emission sensor, which still needs a seat on the new arm, "
           "and the Zaber piston, now only an upgrade if the screw drive falls short.",
           ["MON5", "B0176"],
           more=[{"text": "AE sensor's seat on the arm or collar", "value": "not placed", "tag": "gap"}],
           facts=[{"k": "AE", "v": LATER["MON5"]["when"], "tag": "source"},
                  {"k": "Zaber piston", "v": "upgrade only", "tag": "source"},
                  {"k": "Steps", "v": "FT-1-029 to FT-1-040", "tag": "model"}],
           prs=[562])

sec("FT-1 · the three build modules")
swap_cols = ["", "shallow Ø40", "tall Ø40", "T3"]
keys = ["bore", "stroke", "what it builds", "heaters", "hopper", "seal at the box floor", "recoater parks"]
card_table("Three modules on one interface",
           "Each module is everything above the drive's clamp: the well, the plate stack, the rod and its seal at "
           "the box floor. The machine keeps the drive, the port, the heater supply and the recoater. The shallow "
           "module and the T3 use only the top of the drive's travel; the tall one uses most of it.",
           "PR 562: what swaps (build-modules/README.md)", swap_cols,
           [[k] + [c[:34] for c in SWAP[k][:3]] for k in keys if k in SWAP],
           tags=["source"] * len([k for k in keys if k in SWAP]), min_s=14, prs=[562])

still("Tall Ø40: the well top and its tube",
      "The tall module's well top and tube are one piece of 6061, bored 40 millimeters right through. The tube "
      "runs hot, so the well top takes four heaters, like the shallow block. It passes the port with "
      f"{PORT['tube_radial_clearance']:g} millimeters a side.",
      "tall-well.png", "PR 562's model: the tall Ø40 well top and tube (MK-40), highlighted",
      [{"k": "Part", "v": "MK-40: 6061, Ø52 tube bored Ø40.00", "tag": "source"},
       {"k": "Stock", "v": "A45: 3-1/2 in. square bar, 7 in.", "tag": "source"},
       {"k": "Tube in the port", "v": f"{PORT['tube_radial_clearance']} mm a side", "tag": "model"},
       {"k": "Heaters", "v": SWAP["heaters"][1][:40], "tag": "source"},
       {"k": "Made", "v": "at BYU, about 40 h for the module", "tag": "estimate"},
       {"k": "Cost now", "v": PIECE["tall Ø40 (new)"][1], "tag": "source"}],
      gap="Not drawn: the tall well top's own overflow slot and cup outside the port (r > 28.5)", prs=[562])

still("Tall Ø40: plate stack and rod",
      "Its plate stack is two tenths of a millimeter smaller, so it keeps its gap when moved hot into a cooler "
      "tube. The rod is potted at both ends, so no air is trapped for the purge to miss. Its free length is "
      f"{ROD['free_plate_underside_to_clamp_top_mm']:.0f} millimeters, far from buckling.",
      "tall-plate.png", "PR 562's model: the tall module's plate stack and rod, highlighted",
      [{"k": "Plate", "v": "Ø39.6: substrate 6 + heater plate 24", "tag": "source"},
       {"k": "Rod", "v": "1/2 × 0.035 in. 304 tube (A47)", "tag": "source"},
       {"k": "Rod free", "v": f"{ROD['free_plate_underside_to_clamp_top_mm']:.0f} mm", "tag": "model"},
       {"k": "Buckling", "v": f"{ROD['buckling_at_drawn_free_length']['Pcr_fixed_free_N'] / 1000:.1f} kN fixed-free",
        "tag": "model"},
       {"k": "Pot", "v": "both ends (13 mL dead pocket otherwise)", "tag": "model"}],
      prs=[562])

still("Tall Ø40: the gland cap and port plate T",
      "Under the tube, a gland cap with two FKM seals closes it around the rod; its purge port is underneath, so "
      "the module lifts straight out. Port plate T seals the port from below on four M5 screws and two dowels, "
      "and comes off downward.",
      "tall-gland.png", "PR 562's model: gland cap, its plugged purge port, port plate T",
      [{"k": "Seals", "v": "2 × AS568-112 FKM rod seals (A50)", "tag": "source"},
       {"k": "Port plate T", "v": "Ø100 × 20 6061, 2 radial O-rings", "tag": "source"},
       {"k": "Locating", "v": "2 Ø6 dowels, 4 × M5", "tag": "source"},
       {"k": "Seal limit", "v": "200 °C set point (FKM)", "tag": "source"},
       {"k": "Torque", "v": "not scheduled yet", "tag": "gap"}],
      prs=[562])

still("Port plate T from below",
      "From below: the ring sits under the box floor around the tube. A guard goes around the tube there, because "
      "it runs hot.",
      "port-plate-t.png", "PR 562's model: port plate T under the box floor, highlighted",
      [{"k": "Bore relief", "v": "Ø54 between the O-ring grooves", "tag": "source"},
       {"k": "Ring stays", "v": "under 55 °C (relieved)", "tag": "model"},
       {"k": "Guard", "v": "A53, around the tube (estimate $40)", "tag": "estimate"}],
      gap="Not drawn: the guard around the tall tube under the box (A53)", prs=[562], min_s=6)

still("The T3 module",
      "The T3 makes three flat bars a build. Xometry machines its block, and BYU drills the heater holes. It has "
      "eight heaters in two zones, its own long slot nozzle, collector and hopper, and it seals with port plate "
      "S.",
      "t3-module.png", "ft_model.py FT-1 with the T3 bed: block, platen, nozzle and collector",
      [{"k": "Bore", "v": SWAP["bore"][2], "tag": "source"},
       {"k": "Builds", "v": SWAP["what it builds"][2], "tag": "source"},
       {"k": "Heaters", "v": SWAP["heaters"][2][:40], "tag": "source"},
       {"k": "Gas", "v": SWAP["gas"][2][:44], "tag": "source"},
       {"k": "Cost now", "v": PIECE["T3 (in PR 557)"][1], "tag": "source"}],
      prs=[562])

for nm in ("section-y0.png", "iso-below.png"):
    dst = HERE / "assets" / f"pr562-{nm}"
    if not dst.exists():
        shutil.copyfile(prf(562, B562 + "cad/out/" + nm), dst)
image("How the tall module seats, top and bottom of the stroke",
      "Here is the tall module cut through its axis, at both ends of its stroke. Nothing clashes, except the "
      "shallow module's overflow cup, which is why the tall well top gets its own.",
      ASSET / "pr562-section-y0.png", caption="PR 562's fit check: section y = 0, top and bottom of the stroke",
      facts=[{"k": "Stroke", "v": SWAP["stroke"][1], "tag": "source"},
             {"k": "Gland cap to clamp, top", "v": f"{PORT['gland_cap_to_clamp_top_at_top_mm']} mm", "tag": "model"},
             {"k": "Plate to gland cap, bottom", "v": f"{PORT['plate_to_gland_cap_at_bottom_mm']} mm", "tag": "model"},
             {"k": "Clash", "v": f"MK-16 cup, {PORT['overflow_cup_MK16_vs_tube_volume_mm3']:.0f} mm³", "tag": "model"}],
      min_s=10, prs=[562])

image("FT-1 from below, at the bottom of the stroke",
      "And from below, at the bottom of the stroke: the drive, the arm and the gland cap, all clear of the frame "
      "and the bench.",
      ASSET / "pr562-iso-below.png", caption="PR 562's fit check: FT-1 from below, bottom of the stroke",
      facts=[{"k": "Bench opening", "v": f"{OPEN_W:.0f} × {OPEN_H:.0f} mm: no clash", "tag": "model"},
             {"k": "Nearest cables", "v": "280-338 mm away", "tag": "model"},
             {"k": "To the bench frame", "v": f"{FRAME_CLR:.0f} mm", "tag": "model"}],
      min_s=8, prs=[562])

still("Where the port is",
      f"All three modules come and go through the same {PORT['port_d']:.0f} millimeter port, with four tapped "
      "holes and two dowel holes around it for the port plates.",
      "port-57.png", "PR 562's model: the deck (orange) with its Ø57 port; the box see-through",
      [{"k": "Port", "v": f"Ø{PORT['port_d']:.0f} through deck and floor", "tag": "source"},
       {"k": "Holes", "v": "4 tapped M5, 2 Ø6 dowel", "tag": "source"},
       {"k": "Cut", "v": "at BYU in January", "tag": "source"},
       {"k": "Cup floor left", "v": f"{PORT['overflow_cup_floor_left_mm2']:.0f} of "
                                    f"{PORT['overflow_cup_footprint_mm2']:.0f} mm²", "tag": "model"}],
      prs=[562], min_s=6)

swap_rows = [{"text": s_, "value": "", "tag": "source"} for s_ in SWAP_STEPS[:9]]
card_list("Swapping modules, step by step",
          f"A swap is done cold and takes about {SWAP_MIN} minutes, plus the purge. Release the module from its "
          "standoffs, clamp, plug and port plate. The shallow one comes out downward; the tall one lifts out "
          "upward. Fit the new one, let the software read its ID, home and purge. Chapter 7 runs one.",
          "The swap (PR 562's README)", swap_rows,
          facts=[{"k": "Time", "v": f"about {SWAP_MIN} min + purge", "tag": "estimate"},
                 {"k": "Tall lift-out", "v": f"{LIFT['lift_to_clear_deck_mm']:.0f} mm; clear to 140", "tag": "model"},
                 {"k": "First contact", "v": f"{LIFT['first_contact_lift_mm']:.0f} mm, if the fitting were radial",
                  "tag": "model"},
                 {"k": "Shallow out", "v": "downward, then toward +x (not swept)", "tag": "estimate"}],
          min_s=14, prs=[562])

# --- FT-1 summed up
kit("FT-1",
    "FT-1 drives {n} fasteners from version 4's procedure, in {kinds} kinds, all small. The drive's and modules' "
    "own screws aren't scheduled yet.",
    "Lay out the small hex keys, a hand riveter, a rivet-nut tool, the two smallest torque screwdrivers, and a "
    "Powerpole crimper for the module plugs.",
    more_tools=[{"text": "Powerpole crimper, for the module plugs", "value": "PR 562", "tag": "source"}])
model_check("FT-1",
            "Version 4's model check finds nothing blocked at FT-1, but its model still has the Zaber piston. The "
            "module plan's own fit check is clean, except for the overflow cup.",
            gap="Not run on FT-1: the hand-operations and interference check")
time_table("FT-1",
           "FT-1 adds up to about {t}, with this chapter's allowances for the drive and the new modules. The "
           "schedule allows 1 to 2 days.",
           "1-2 days",
           extra_rows=[("BYU screw drive (estimate)", "6 stills", 180.0),
                       ("Tall Ø40 and T3 fitted and swapped once (estimate)", "", 90.0)])

handoff("FT-1", "Chapter 4 picks up {n} of FT-1's steps: the recoater's cables, the heater controller, the "
                "flowmeter, and the drive's wiring to the piston and hopper board.")

beat("FT-1 reached: the hold point",
     "FT-1 ends at a hold point: a powder-free motion check of the drive and the recoater, a dry dose, and a "
     "module swap with its ID check, in chapter 6.",
     ["FT-1-136"],
     facts=[{"k": "Now works", "v": "screw drive, recoater, hopper, 6 heaters", "tag": "source"},
            {"k": "Next check", "v": "powder-free motion, dry dose (ch. 6)", "tag": "source"},
            {"k": "Allowance", "v": "1-2 days re-commission", "tag": "estimate"}],
     auto=False, prs=[562])

# ------------------------------------------------------------------------------------------- wrap-up
sec("Chapter 3 · summary")
hc = FCHECK
card_list("What the fastener schedule settled",
          f"To sum up the fastener schedule: all {hc['holes']} holes in the model have a screw or a reason for "
          f"none, every one of version 1's {hc['banners']} red banners has an answer, and no step says snug any "
          "more.",
          "PR 498's checks (fasteners/out/check.json, render-gate.json)",
          [{"text": "Holes, each with a screw or a reason", "value": str(hc["holes"]), "tag": "model"},
           {"text": "Hole groups without a joint", "value": str(len(hc["hole_groups_without_a_joint"])),
            "tag": "model"},
           {"text": "v1 banners answered", "value": f"{hc['banners'] - len(hc['banners_without_an_answer'])} of "
                                                    f"{hc['banners']}", "tag": "model"},
           {"text": "Steps still 'snug', S1 to FT-1", "value": str(len(hc["snug_left_S1_to_FT1"])), "tag": "model"},
           {"text": "Torque classes", "value": str(len(TORQ)), "tag": "model"},
           {"text": "Floating parts in the render gate", "value": "24 → 18", "tag": "model"},
           {"text": "Render gate", "value": GATE["gate"], "tag": "model"}],
          min_s=12, prs=[498])

# v2.1: later.csv as it stands at BASE21 (after the Dec 18 buys): the RTC4 card (L5b) joins; the chiller row (L10w)
# is chapter 5's, and its CW-5300DH text predates the review's section 5 pick, so it leaves this table. The columns
# are named and the cells cut so that es.py's widths (from text length) give each column room.
def cut(t, n):
    """Cut t to n characters at a word, with an ellipsis."""
    return t if len(t) <= n else t[:n - 1].rsplit(" ", 1)[0].rstrip(" ,;:(") + "…"


LATER21 = {r["key"]: r for r in csv.DictReader(open(es.base_file(str(FT / "budget-35k/out/later.csv")),
                                                    encoding="utf-8"))}
later_rows = []
for k in ("MON4", "MON1", "MON2", "MK-19", "MON5", "B0176", "B0227", "L5b", "C1", "P1"):
    r = LATER21.get(k)
    if r:
        later_rows.append([k, cut(r["gives_up"], 42), money(float(r["cost_before"])), cut(r["when"], 28)])
card_table("What waits: not fitted now",
           "Here is what waits, with its cost later: mostly the in-situ monitoring, after the first coupons. Two "
           "piston upgrades wait too, and the RTC4 card and a PC come only if the scan controller board misses its "
           "bench gate on January 12.",
           "budget-35k/out/later.csv at v2.1's pin (the rows chapter 3 touches)",
           ["Row", "What it gives up", "Later", "When"],
           later_rows, tags=["source"] * len(later_rows), min_s=14)
BEATS[-1]["v21"] = "changed"

card_list("Gaps this chapter showed",
          "Still open: the screw drive's, port plates' and scan box's screws have no torques yet. Port plate S, "
          "the tall module's own cup, the tube's guard and the drive's switches aren't drawn. A few drawing flags "
          "remain, and the hand-operations check hasn't run on FT-1.",
          "Open items for the build team",
          [{"text": "Drive, port plates, tall module, scan box: torques", "value": "not scheduled", "tag": "gap"},
           {"text": "Port plate S (MK-07 redrawn, with its boss)", "value": "not drawn", "tag": "gap"},
           {"text": "Tall well top's own overflow slot and cup", "value": "not drawn", "tag": "gap"},
           {"text": "Drive kit flipped; switches, scale, tube guard", "value": "not drawn", "tag": "gap"},
           {"text": "Camera and light port holes: cut now, blanked?", "value": "open", "tag": "gap"},
           {"text": "B9's 15 M6 taps; MK-04 D tapped to the socket", "value": "drawing flags", "tag": "gap"},
           {"text": "hurrySCAN far-face holes (MK-09f)", "value": "measure Dec 22-26", "tag": "gap"},
           {"text": "Fan bracket's rivet nuts", "value": "proposed", "tag": "gap"},
           {"text": "Hand-ops check on FT-1", "value": "not run", "tag": "gap"}],
          min_s=14, prs=[498, 562])
BEATS[-1]["v21"] = "changed"

ch(card_list("Gaps v2.1 added",
             "Version 2.1 adds these. The Kentek's stand and the dump lens's holder aren't drawn, and whether S2 "
             "parks the beam on a lens or circles it is decided by December 30. The head tilt's mount isn't drawn, "
             "nor is port plate S. The window hasn't been ordered. The latch cutout needs sealing at assembly. The discs "
             "may come plain, with no blast cabinet. And the used head and lens get measured when they land.",
             "Open since the Dec 18 buys and the Dec 19 review",
             [{"text": "Kentek's stand (MK-31) and the lens holder", "value": "not drawn", "tag": "gap"},
              {"text": "S2: parked beam on a lens, or circling", "value": "decide Dec 30", "tag": "gap"},
              {"text": "Head tilt's mount, 1.5° about the bed", "value": "not drawn", "tag": "gap"},
              {"text": "Port plate S, the Ø100 flange", "value": "by Dec 28", "tag": "gap"},
              {"text": "Window, Edmund #29-606", "value": "not ordered", "tag": "gap"},
              {"text": "Latch cutout under the gasket (M3 at 225°)", "value": "seal at assembly", "tag": "gap"},
              {"text": "MK-05: plain holes, machined top, no blasting", "value": "check on arrival", "tag": "gap"},
              {"text": "Used head: far-face holes, thread, push-ins", "value": "Dec 22-26", "tag": "gap"},
              {"text": "Used lens: thread and faces", "value": "Dec 22-28", "tag": "gap"}],
             min_s=16, prs=[504, 562]), "new")

title("Next: chapter 4, wiring and gas",
      "The cabinet, the scan controller and the piston board, the interlocks, the sensors, the gas panel",
      "Chapter 4 goes back through the four states for everything this chapter handed over: the cabinet, the two "
      "boards, the interlocks, the sensors and the gas.")

# ------------------------------------------------------------------------------------------- write
for k, b in enumerate(BEATS, 1):
    b["id"] = f"3.{k:04d}"
    b["say"] = us(b["say"])
    b["heading"] = us(b["heading"])
    for f in b["facts"]:
        f["v"] = us(str(f["v"]))
    v = b["visual"]
    if v.get("type") == "table":
        v["rows"] = [[us(str(c)) for c in r] for r in v["rows"]]
    if v.get("type") == "list":
        for r in v["rows"]:
            r["text"] = us(r["text"])
            if not r.get("tag"):
                r.pop("tag", None)
story = {"chapter": 3, "title": "Assembly, step by step", "beats": [{"id": b.pop("id"), **b} for b in BEATS]}
(HERE / "storyboard.json").write_text(json.dumps(story, indent=1, ensure_ascii=False) + "\n")

# coverage: every S1..FT-1 assembly step is shown here, handed on, or named once as later or replaced
shown_ = USED | KEEP_HERE
rest = [s["id"] for s in STEPS if s["kind"] not in ("unpack", "pickup") and s["id"] not in shown_
        and s["id"] not in LATER_STEPS and s["id"] not in REPLACED_STEPS]
prs_used = collections.Counter(p for b in BEATS for p in b.get("prs", []))
print(f"{len(BEATS)} beats; procedure steps shown here: {len(shown_ & set(ORDER))}; handed to ch. 4/5: {len(rest)}; "
      f"later: {len(LATER_STEPS)}; replaced: {len(REPLACED_STEPS)}; open PRs: {dict(prs_used)}")
