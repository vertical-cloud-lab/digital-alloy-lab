#!/usr/bin/env python3
"""Chapter 3 of the every-step video (issue 476): assembly, step by step, S1 -> S2 -> FT-0 -> FT-1.

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch3/build_storyboard.py

Writes storyboard.json next to this file. Every count, tool and torque on screen is read here from the repo:

  * the build order, its tools, fasteners and torques: video v4's procedure.yaml (1,383 steps generated from the CAD
    model by procedure4.py; this chapter uses S1 to FT-1), and its render gate (out/check.json, out/gate.json,
    out/access_known.json);
  * where each step is in v4's 720p chapter MP4s: video v4's out/timeline.json (the clips are cut there);
  * parts.csv (the E4 frame row, #409's B rows, the stage notes);
  * PR 473's fastener-level BOM, read with `git show` at a pinned commit (BOM_REF below): its geometric fastener
    count (bom-full/out/fasteners-geometric.csv) and its hole check (out/holes-summary.json, holes.md);
  * cad/ft_progression.py's assembly allowances for each stage.

Narration and headings are written here by hand; the numbers in them come from the same files. The per-beat "Time"
is an allowance (ALLOW below), tagged estimate. Large scratch files go to /tmp/es/ch3/.
"""
from __future__ import annotations

import collections
import csv
import io
import json
import re
import subprocess
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
REL = HERE.relative_to(ROOT)
V4 = Path("desktop-lpbf/fast-track/video/v4")
FT = Path("desktop-lpbf/fast-track")
BOM_REF = "c9a5bbda8f87673dbb566c1c22037f3af796c640"      # origin/claude/full-bom-ft1-20261216 (PR 473), 2026-12-16 22:42 UTC
ASSET = REL / "assets"

PROC = yaml.safe_load((ROOT / V4 / "procedure.yaml").read_text())
# fasteners/apply_procedure.py renumbered S1 and S2 on 2026-12-31 (the box now goes on in S1, before the scan head).
# This chapter's beats and v4's timeline cite v4's IDs, which each renumbered step keeps in v4_id, so read the
# procedure and its check in those
V4ID = {s["id"]: s["v4_id"] for s in PROC["steps"] if s.get("v4_id")}
for s in PROC["steps"]:
    s["id"] = V4ID.get(s["id"], s["id"])
    s["prereq"] = [V4ID.get(p, p) for p in s.get("prereq") or []]
STEPS = [s for s in PROC["steps"] if s["stage"] in ("S1", "S2", "FT-0", "FT-1")]
BY_ID = {s["id"]: s for s in STEPS}
ORDER = [s["id"] for s in STEPS]
TL = json.loads((ROOT / V4 / "out/timeline.json").read_text())
WHERE = {}                                          # step id -> (v4 chapter, t0, t1)
for ch, c in TL.items():
    for e in c["ev"]:
        if e.get("id"):
            WHERE[e["id"]] = (int(ch), float(e["t0"]), float(e["t1"]))
GATE = json.loads((ROOT / V4 / "out/gate.json").read_text())
ACCESS = json.loads((ROOT / V4 / "out/access_known.json").read_text())
CHECK = json.loads((ROOT / V4 / "out/check.json").read_text())
CHECK["findings"] = {k: [re.sub(r"^\S+", lambda m: V4ID.get(m.group(0), m.group(0)), x) for x in v]
                     for k, v in CHECK["findings"].items()}
PARTS = {r["id"]: r for r in csv.DictReader(open(ROOT / FT / "parts.csv", encoding="utf-8"))}


def git_show(path: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{BOM_REF}:{path}"], capture_output=True, text=True,
                          check=True).stdout


BOMF = "desktop-lpbf/fast-track/bom-full"
FG = list(csv.DictReader(io.StringIO(git_show(f"{BOMF}/out/fasteners-geometric.csv"))))
HOLES = json.loads(git_show(f"{BOMF}/out/holes-summary.json"))


def fg_count(pat: str, heads=False) -> int:
    """Solids in PR 473's geometric fastener list whose line name matches pat (head_only rows: washers, nuts)."""
    return sum(1 for r in FG if re.search(pat, r["part"]) and ((r["head_only"] == "True") == heads))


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


def fasteners(ids) -> list[tuple]:
    """(count, type, tool, torque) summed over the steps; T-nuts separately."""
    c = collections.OrderedDict()
    for i in ids:
        f = BY_ID[i].get("fasteners")
        if not f:
            continue
        k = (f["type"], f["tool"], f["torque"])
        c[k] = c.get(k, 0) + int(f["count"])
    return [(n, *k) for k, n in c.items()]


def short_type(t: str) -> str:
    t = t.replace(" (ISO 7380)", "").replace(" (ISO 4762)", "").replace(" (ISO 10642)", "")
    t = t.replace("80/20 drop-in T-nut", "T-nut")
    return t


def fz_text(ids, tnuts=True) -> str:
    parts = []
    for n, t, tool, tq in fasteners(ids):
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
            m += int(f["count"]) * (PER_TNUT if "T-nut" in f["type"] else PER_FASTENER)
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
    """v4's chapter MP4 from the first step's start to the last step's end (one v4 chapter), sped up past max_s."""
    w = [WHERE[i] for i in ids if i in WHERE]
    ch = w[0][0]
    w = [x for x in w if x[0] == ch]
    a = w[0][1] if t0 is None else t0
    b = w[-1][2] if t1 is None else t1
    L = b - a
    sp = 1.0 if L <= max_s else min(4.0, round(L / max_s, 2))
    return {"type": "clip", "path": str(V4 / f"out/chapters/{V4CH[ch]}-720p.mp4"), "t0": round(a, 2),
            "t1": round(b, 2), "speed": sp, "crop": "v4",
            "caption": cap or f"v4 render, steps {span(ids)}" + (f" at {sp:g}×" if sp > 1 else "")}


# ------------------------------------------------------------------------------------------- beats
BEATS: list[dict] = []
SECTION = [""]
USED: set[str] = set()


def sec(name):
    SECTION[0] = name


def beat(heading, say, ids=None, facts=None, gap="", visual=None, min_s=None, auto=True, tnuts=True, who=None,
         max_s=26.0):
    ids = ids_of(ids or [])
    USED.update(ids)
    fx = []
    if ids and auto:
        fz = fz_text(ids, tnuts=tnuts)
        if fz:
            fx.append({"k": "Fasteners", "v": fz, "tag": "model"})
        fx.append({"k": "Tool", "v": tools_of(ids), "tag": "source"})
        tq = sorted({tq for _, _, _, tq in fasteners(ids)})
        if tq:
            fx.append({"k": "Torque", "v": "; ".join("snug: none given" if "snug" in t else t for t in tq),
                       "tag": "estimate"})
    fx = (facts or []) + fx
    if ids:
        if who:
            fx.append({"k": "Who", "v": who, "tag": "estimate"})
        fx.append({"k": "Time", "v": tmin(minutes(ids)), "tag": "estimate"})
        fx.append({"k": "Steps (v4)", "v": span(ids), "tag": "model"})
    fx = fx[:6]
    if visual is None and ids:
        visual = clip(ids, max_s=max_s)
    b = {"section": SECTION[0], "heading": heading, "say": say, "visual": visual, "facts": fx, "gap": gap}
    if min_s:
        b["min_s"] = min_s
    BEATS.append(b)
    return b


def title(text, sub, say):
    BEATS.append({"section": SECTION[0], "heading": text, "say": say,
                  "visual": {"type": "title", "text": text, "sub": sub}, "facts": [], "gap": ""})


def card_list(heading, say, ttl, rows, facts=None, gap="", full=False, min_s=None):
    v = {"type": "list", "title": ttl, "rows": rows}
    if full:
        v["full"] = True
    b = {"section": SECTION[0], "heading": heading, "say": say, "visual": v, "facts": facts or [], "gap": gap}
    b["min_s"] = min_s or max(6, len(rows) * 1.1)
    BEATS.append(b)


def card_table(heading, say, ttl, cols, rows, tags=None, facts=None, gap="", full=True, min_s=None):
    v = {"type": "table", "title": ttl, "cols": cols, "rows": rows}
    if tags:
        v["tags"] = tags
    if full:
        v["full"] = True
    b = {"section": SECTION[0], "heading": heading, "say": say, "visual": v, "facts": facts or [], "gap": gap}
    b["min_s"] = min_s or max(6, len(rows) * 1.1)
    BEATS.append(b)


def image(heading, say, path, caption="", facts=None, gap="", full=False, min_s=None):
    v = {"type": "image", "path": str(path), "caption": caption}
    if full:
        v["full"] = True
    b = {"section": SECTION[0], "heading": heading, "say": say, "visual": v, "facts": facts or [], "gap": gap}
    if min_s:
        b["min_s"] = min_s
    BEATS.append(b)


def stage_counts(stage):
    st = [s for s in STEPS if s["stage"] == stage]
    return len(st), sum(1 for s in st if s["kind"] in ("unpack", "pickup"))


# Which v4 steps chapter 4 (wiring and gas) or chapter 5 (installation) takes. Everything else is shown here.
CH4_SECTIONS = {"electrical", "lines", "cabinet", "gas-panel", "argon", "exhaust", "o2"}
CH4_EXTRA = {"S1-213", "S1-214", "S1-215", "S1-216", "S1-217", "S1-218", "S1-219"}     # see below: shown here
KEEP_HERE = {"S1-332", "S1-333", "S2-070", "S2-071"} | CH4_EXTRA                         # fiber, its clamps, dump water


def handed(stage):
    out = []
    for s in STEPS:
        if s["stage"] != stage or s["kind"] in ("unpack", "pickup") or s["id"] in USED or s["id"] in KEEP_HERE:
            continue
        out.append(s)
    return out


def src_row(pid):
    return PARTS.get(pid, {})


def n_e4(pat):
    m = re.search(pat, PARTS["E4"]["item"])
    return m.group(1) if m else "?"


# =========================================================================================== the chapter
sec("Chapter 3")
n_all = sum(1 for s in STEPS)
n_unpack = sum(1 for s in STEPS if s["kind"] in ("unpack", "pickup"))
title("Assembly, step by step",
      "S1 → S2 → FT-0 → FT-1: every fastener, seal and fitting, with its tool and torque",
      "Chapter 3 is the mechanical assembly of FT-1, in the order a person would fit the parts. It runs through "
      "4 states, S1, S2, FT-0 and FT-1, and shows every fastener, seal and fitting with its tool and torque.")

card_list("What this chapter covers, and what it leaves out",
          "S1 builds the frame and hangs the optics over the deck. S2 closes a stainless box around the beam. FT-0 "
          "puts in the heated cassette for the first single tracks, and FT-1 adds the piston, the recoater and the "
          "hopper. Cables, the cabinet's wiring and the gas lines are chapter 4. The bench, its anchors and the "
          "fiber mast's base are chapter 5. FT-1T3 and FT-1V are out of scope.",
          "Chapter 3: the mechanical build, S1 to FT-1",
          [{"text": "S1 · frame, laser on the bench, optics, deck", "value": "this chapter", "tag": ""},
           {"text": "S2 · the box around the beam", "value": "this chapter", "tag": ""},
           {"text": "FT-0 · cassette, rod gland, camera and light ports", "value": "this chapter", "tag": ""},
           {"text": "FT-1 · piston, recoater, hopper, block heaters", "value": "this chapter", "tag": ""},
           {"text": "Cables, cabinet wiring, interlock wiring, gas lines", "value": "chapter 4", "tag": ""},
           {"text": "Bench, floor anchors, fiber mast base, chilled water", "value": "chapter 5", "tag": ""},
           {"text": "Every check with its pass/fail", "value": "chapter 6", "tag": ""},
           {"text": "FT-1T3 (three-bar plate) and FT-1V (vacuum cube)", "value": "out of scope", "tag": ""}],
          full=True, min_s=14)

n1 = {st: stage_counts(st) for st in ("S1", "S2", "FT-0", "FT-1")}
card_table("Where the order comes from",
           "The order is the one video version 4 used: steps generated from the CAD model, each with its "
           "prerequisites, tool and fasteners, and a render gate that fails if a part goes in before what it rests "
           "on or blocks a tool. The gate passed. From S1 to FT-1 there are "
           f"{n_all - n_unpack} assembly steps after unpacking.",
           "v4's procedure, S1 to FT-1 (procedure.yaml, generated from cad/ft_model.py)",
           ["Stage", "Steps", "Unpacking (chapter 1)", "Assembly steps", "Render gate"],
           [[st, str(n), str(u), str(n - u), GATE["gate"]] for st, (n, u) in n1.items()],
           tags=["model"] * 4,
           facts=[], min_s=10)

beat_tools = sorted({tools_of([s["id"]]) for s in STEPS if s.get("fasteners")})
toolset = []
for t in beat_tools:
    for p in t.split(", "):
        if p not in toolset and p != "hand":
            toolset.append(p)
card_list("The tools S1 to FT-1 calls for",
          "These are all the tools the procedure names from S1 to FT-1. Every screw is driven with a plain hex key "
          "or wrench, because no torque is set for any joint yet. A torque wrench only comes in once torques are "
          "written down.",
          "Tools named in procedure.yaml, S1 to FT-1",
          [{"text": t, "value": "", "tag": "source"} for t in toolset[:9]],
          gap="Not set yet: a torque for any FT-1 joint (all are 'snug', an estimate)", min_s=12)

card_list("Torque: none given, so every screw is snug",
          "None of the makers' pages read for the procedure gives a torque for these joints. So every fastener in "
          "this chapter is marked snug, which is an estimate. The Swagelok fittings are the exception: 1 and a "
          "quarter turns past finger tight, from Swagelok's manual. Those are made up in chapter 4.",
          "Torque in procedure.yaml (PROCEDURE.md)",
          [{"text": "Screws, nuts and bolts", "value": "snug: no torque given", "tag": "estimate"},
           {"text": "Swagelok tube fittings (chapter 4)", "value": "1-1/4 turns past finger tight", "tag": "source"},
           {"text": "KF clamps (FT-1V, out of scope)", "value": "hand tight", "tag": "source"}],
          gap="Gap: torque specs for the frame, box, cassette and stages are not written down")

image("Which steps the design gives a robot: none",
      "Which steps does the design give a robot? For FT-1, none. FT-1 drops the robot features on purpose: Python "
      "controls every axis now, and robot features come later. The robot-built machine, two arms on mobile bases, "
      "is the later full design, and its assembly study was for a different build module.",
      "desktop-lpbf/cad/img/robotbuild/still-60-summary-45.png",
      caption="The robot-built design (PR 266), not FT-1: where a person is still needed",
      facts=[{"k": "FT-1", "v": "no robot features (fast-track README)", "tag": "source"},
             {"k": "Robot steps in ch. 3", "v": "0 of the steps shown", "tag": "source"},
             {"k": "Who", "v": "a person, every step", "tag": "estimate"},
             {"k": "Robot-built design", "v": "2 × UR12e on MiR250", "tag": "source"}],
      min_s=12)

m50 = open(ROOT / "desktop-lpbf/analysis/out/ops/results-M50-merged.md").read()
mm = re.search(r"Steps: (\d+) pass, (\d+) warn, (\d+) fail", m50)
image("The hand-operations check never ran on FT-1",
      "The hand-operations check, which tries every key and driver against the model, ran on the robot-built "
      f"design's M50 module: {mm.group(1)} steps passed, {mm.group(2)} warned and {mm.group(3)} failed. It has "
      "not been run on FT-1. FT-1's only tool-access check is version 4's straight hex key test, shown at its "
      "steps in this chapter.",
      "desktop-lpbf/analysis/out/ops/fail-M50-A2-3.png",
      caption="A failure from the M50 check (robot-built design): base-plate screws under the tray",
      facts=[{"k": "M50 module", "v": f"{mm.group(1)} pass, {mm.group(2)} warn, {mm.group(3)} fail", "tag": "model"},
             {"k": "FT-1", "v": "not run", "tag": "gap"},
             {"k": "FT-1's check", "v": "hex key axis, 120 mm (v4)", "tag": "model"},
             {"k": "Accepted access items", "v": f"{len(ACCESS)} (2 in S1 to FT-1)", "tag": "model"}],
      gap="Not run on FT-1: the hand-operations and interference check (analysis/ops)", min_s=12)

card_list("How to read the pictures",
          "Most pictures are clips from video version 4, cut at each step's own time. Its camera was planned "
          "for each shot, and whatever stands between the eye and the work is drawn see-through. Version 4 "
          "predates some changes, so where the design has moved on, the red banner says so. The panel's colored "
          "words say where each number comes from.",
          "Reading the screen",
          [{"text": "Clip: v4's render, cut at the step's time", "value": "procedure.yaml order", "tag": "model"},
           {"text": "See-through parts: in front of the work", "value": "v4 camera rule", "tag": "model"},
           {"text": "source: a file, datasheet or manual", "value": "green", "tag": "source"},
           {"text": "model: computed from the CAD or a script", "value": "blue", "tag": "model"},
           {"text": "estimate: a judgment or allowance", "value": "amber", "tag": "estimate"},
           {"text": "gap: not known, or not designed yet", "value": "red", "tag": "gap"},
           {"text": "Red banner: a gap or a change since v4", "value": "", "tag": "gap"}],
          min_s=12)

# ------------------------------------------------------------------------------------------- stage helpers
def glance(stage, say, extra):
    ss = [s for s in STEPS if s["stage"] == stage]
    fz = sum(int(s["fasteners"]["count"]) for s in ss if s.get("fasteners") and "T-nut" not in s["fasteners"]["type"])
    tn = sum(int(s["fasteners"]["count"]) for s in ss if s.get("fasteners") and "T-nut" in s["fasteners"]["type"])
    mods = sum(1 for s in ss if s["kind"] == "module-start")
    rem = sum(1 for s in ss if s["kind"] == "remove")
    rows = [{"text": "Steps in v4's procedure", "value": str(len(ss)), "tag": "model"},
            {"text": "Fasteners (screws, nuts, washers)", "value": str(fz), "tag": "model"},
            {"text": "T-nuts", "value": str(tn), "tag": "model"},
            {"text": "Built on the assembly table first", "value": str(mods), "tag": "model"},
            {"text": "Parts taken off from the stage before", "value": str(rem), "tag": "model"}] + extra
    card_list(f"{stage} at a glance", say, f"{stage} in v4's procedure.yaml", rows, min_s=9)


def made_parts(stage, say):
    ss = [s for s in STEPS if s["stage"] == stage]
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


def still(heading, say, png, caption, facts, gap, min_s=None):
    image(heading, say, ASSET / png, caption=caption, facts=facts, gap=gap, min_s=min_s)


# ------------------------------------------------------------------------------------------- stage summaries
# Beats that sum a stage up: its fasteners and tools (put back at the stage's start, so the assembler can lay
# them out first), its seals, what v4's own model check found at its steps, and the time it takes.
MARK: dict = {}


MARKSEC: dict = {}


def mark(stage):
    MARK[stage] = len(BEATS)
    MARKSEC[stage] = SECTION[0]


def shown(stage):
    return [s for s in STEPS if s["stage"] == stage and s["id"] in USED]


def _beat_at(stage, b):
    BEATS.insert(MARK[stage], b)
    MARK[stage] += 1


def kit(stage, say_fz, say_tools, more_tools=()):
    """Two beats at the stage's start: every fastener it drives, and the tools to lay out."""
    c = collections.OrderedDict()
    for s in shown(stage):
        f = s.get("fasteners")
        if not f:
            continue
        k = (short_type(f["type"]), f["tool"].replace("hand (drop in, turn 90°)", "hand: drop in, turn 90°"))
        c.setdefault(k, [0, 0, s["id"]])
        c[k][0] += int(f["count"])
        c[k][1] += 1
    rows = sorted(c.items(), key=lambda kv: -kv[1][0])
    n = sum(v[0] for _, v in rows)
    b = {"section": MARKSEC[stage], "heading": f"{stage}: every fastener, and its tool",
         "say": say_fz.format(n=n),
         "visual": {"type": "table", "title": f"{stage} fasteners shown in this chapter, by type (procedure.yaml)",
                    "cols": ["Fastener", "Count", "Tool", "Steps", "First step"],
                    "rows": [[k[0], str(v[0]), k[1], str(v[1]), v[2]] for k, v in rows[:10]],
                    "tags": ["model"] * min(10, len(rows)), "full": True},
         "facts": [], "gap": "", "min_s": max(8, len(rows) * 1.5)}
    _beat_at(stage, b)
    t = collections.Counter()
    for s in shown(stage):
        f = s.get("fasteners")
        tl = [f["tool"]] if f else [s.get("tool") or "hand"]
        for x in tl:
            for p in re.split(r",\s*", x):
                p = p.replace("hand (drop in, turn 90°)", "hand").strip()
                if p:
                    t[p] += 1
    rows = [{"text": k, "value": f"{v} steps", "tag": "model"} for k, v in t.most_common()]
    rows = rows[:9 - len(more_tools)] + list(more_tools)
    b = {"section": MARKSEC[stage], "heading": f"{stage}: the tools to lay out first", "say": say_tools,
         "visual": {"type": "list", "title": f"Tools for {stage}, by the number of steps that use them", "rows": rows},
         "facts": [], "gap": "", "min_s": max(7, len(rows) * 1.1)}
    _beat_at(stage, b)


def seals(stage, say, rows, gap=""):
    card_list(f"{stage}: the seals and fittings", say, f"Seals and fittings fitted in {stage}, in order", rows,
              gap=gap, min_s=max(8, len(rows) * 1.2))


def model_check(stage, say, gap=""):
    """What v4's own checks (check.json, access_known.json) found at this stage's steps."""
    rows = []
    for kind, lab in (("floats", "floats"), ("refit", "refit"), ("access", "no access")):
        for x in CHECK["findings"].get(kind, []):
            m = re.match(r"((?:S1|S2|FT-0|FT-1)-\d+) (.*?)(?::| on its axis| first)", x)
            if not m or not m.group(1).startswith(stage + "-"):
                continue
            what = re.sub(r"\s*\((MK-[^)]*|MON\d+[^)]*)\)", "", m.group(2)).split(",")[0].split(":")[0]
            where = "here" if m.group(1) in USED else "ch. 4"
            rows.append({"text": f"{m.group(1)} {us(what)[:44]}", "value": f"{lab}, {where}", "tag": "gap"})
    rows = rows[:9]
    if not rows:
        rows = [{"text": "Floats, refits, blocked access", "value": "none", "tag": "model"}]
    card_list(f"{stage}: what the model check found", say, f"v4's checks at {stage}'s steps (out/check.json)", rows,
              gap=gap, min_s=max(8, len(rows) * 1.2))


def bom_holes(stage, say, rows):
    """PR 473's semantic hole check (bom-full/lines/*-holes.csv, holes.md) at this stage's parts: the screws the
    full BOM orders that v4 doesn't drive or the model doesn't draw, and the sizes it disagrees on."""
    card_table(f"{stage}: screws the full BOM adds or corrects", say,
               f"PR 473's hole check at {stage}'s parts (bom-full/lines/*-holes.csv)", ["Part", "Full BOM", "Open point"],
               rows, tags=["gap"] * len(rows), min_s=max(9, len(rows) * 1.3))


def time_table(stage, say, allowance):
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
    rows.append(["All of it, one person", str(len(ss)), tmin(tot)])
    rows.append(["Schedule allowance (ft_progression.py)", "", allowance])
    card_table(f"{stage}: how long it takes", say.format(t=tmin(tot)),
               f"{stage} person-time: this chapter's allowance for each kind of step", ["Work", "Steps", "Time"], rows,
               tags=["estimate"] * len(rows), min_s=max(8, len(rows) * 1.2))
    return tot


# ------------------------------------------------------------------------------------------- S1
sec("S1 · frame, laser, optics")
title("S1: frame, laser, optics",
      "The frame from bare extrusion, the laser and PC on the bench, the scan head over the deck",
      "S1 builds the frame from bare extrusion, sets the laser and the computer on the bench, and hangs the scan "
      "head over the deck plate. Nothing is energized in S1.")
glance("S1", "S1 is the longest mechanical stage. It drives 99 fasteners and 72 T-nuts, and 7 subassemblies are "
             "built on the assembly table before they go onto the machine. The schedule allows 1 day for it.",
       [{"text": "Allowance: 'S1 optics bench assembled'", "value": "1 day (ft_progression.py)", "tag": "estimate"}])
made_parts("S1", "Five of S1's parts are made by us, in chapter 2: the head's support plates and brackets, the "
                 "photodiode branch's plate, the collimator adapter, the deck plate and the target stand.")

mark("S1")
sec("S1 · the frame")
beat("Four rails on the bench",
     "The frame starts as bare 30 mm extrusion. Four rails go down on the bench first. Two become the base, and "
     "two become the support rails that will carry the box.",
     [("S1-015", "S1-018")],
     facts=[{"k": "Parts", "v": "4 × 80/20 30-3030 rail (E4)", "tag": "source"}])

beat("First corner joint, in full",
     "Two drop-in T-nuts go into the rail's slot and turn a quarter turn to lock. A corner bracket goes over them, "
     "and two M6 button-head screws go in with a 4 mm hex key. They stay snug, not tight, until the base is "
     "square.",
     [("S1-019", "S1-021")],
     facts=[{"k": "Bracket", "v": "1 × 80/20 30-4302", "tag": "source"}])

beat("Second base corner",
     "The second corner is the same joint: two T-nuts, a corner bracket, and two M6 button heads, snug.",
     [("S1-022", "S1-024")],
     facts=[{"k": "Bracket", "v": "1 × 80/20 30-4302", "tag": "source"}])

beat("Third and fourth base corners",
     "Two more corners close the base rectangle, each with two T-nuts, a bracket and two button heads.",
     [("S1-025", "S1-030")],
     facts=[{"k": "Brackets", "v": "2 × 80/20 30-4302", "tag": "source"}])

beat("First front post on its foot plate",
     "The first front post stands on a five-eighths inch aluminum foot plate. Two brackets are screwed to the plate, "
     "and an M12 flat head goes up through it into the post's end tap with an 8 mm key. Version 4's clip still "
     "shows the old L foot.",
     [("S1-031", "S1-035")],
     gap="v4's render shows round 3's L foot; the procedure has #409's foot plate (B2)",
     facts=[{"k": "Post", "v": "80/20 45-4545 (E4)", "tag": "source"}])

beat("Square the base",
     "Now the base is squared. Measure both diagonals with a tape, tap the corners until the two are equal, then "
     "tighten the bracket screws. The target is within 1 mm, so the posts stand plumb.",
     ["S1-036"],
     facts=[{"k": "Check", "v": "diagonals equal within 1 mm", "tag": "estimate"}])

beat("Second front post",
     "The second front post goes on the same way: its foot plate, two bracket screws, two T-nuts, and the M12 flat "
     "head into the end tap.",
     [("S1-037", "S1-041")],
     gap="v4's render shows round 3's L foot; the procedure has #409's foot plate (B2)")

beat("A support rail and its two brackets",
     "The upper frame goes up one member at a time. This rail gets its T-nuts first, then a corner bracket at each "
     "end with two button heads each.",
     [("S1-042", "S1-048")])

beat("The next rail and its brackets",
     "The next rail goes in the same way: T-nuts, then two corner brackets, each with two M6 button heads.",
     [("S1-049", "S1-055")])

beat("A cross member and its brackets",
     "A cross member joins the two sides, again with two T-nuts and two button heads at each bracket.",
     [("S1-056", "S1-062")])

beat("The fourth upper member",
     "The fourth upper member closes the support frame. The support rails end up level with each other, because "
     "the box will sit across them.",
     [("S1-063", "S1-069")])

beat("Three more brackets on the support rail",
     "Three more corner brackets go onto the support rail, where the back posts and the last members will meet "
     "it, each with two T-nuts and two button heads.",
     [("S1-070", "S1-078")])

beat("The last two members",
     "The last two members go in: one rail with its bracket, and the member the back posts will stand on.",
     [("S1-079", "S1-083")])

beat("The two back posts",
     "The two back posts are 45 mm extrusion. Three T-nuts go into each post's slots before it stands up, "
     "because they can't be dropped in once the brackets are on.",
     [("S1-084", "S1-087")],
     facts=[{"k": "Posts", "v": "2 × 80/20 45-4545 (E4)", "tag": "source"}])

beat("Brackets at the back posts",
     "Two brackets tie each back post to the support rail. Each takes a T-nut and two button heads.",
     [("S1-088", "S1-095")])

beat("Brackets for the cross-beam",
     "Two brackets go onto the back posts at head height, ready for the cross-beam.",
     [("S1-096", "S1-103")])

beat("Brackets for the front cross-beam",
     "Two more brackets go onto the front posts for the front cross-beam.",
     [("S1-104", "S1-111")])

beat("The cross-beam at head height",
     "Two T-nuts go into the cross-beam, and it goes between the back posts at the height the scan head's "
     "flange needs. The head plate will bolt to its face.",
     [("S1-112", "S1-113")])

beat("The cross-beam's last brackets",
     "Two brackets under the cross-beam hold it at that height, each with a T-nut and two button heads.",
     [("S1-114", "S1-121")])

beat("The front cross-beam",
     "Two T-nuts for the front knee braces go into the front posts, then the front cross-beam goes in. It sits "
     "under the head plate's front end.",
     [("S1-122", "S1-123")],
     gap="Naming open (Edison fix 2): 13049 is an end-loading M8 nut; 30-2565 ships with 13025 slide-in nuts")

pivot_m8 = sum(int(BY_ID[i]["fasteners"]["count"]) for i in rng("S1-124", "S1-179")
               if BY_ID[i].get("fasteners") and "M8" in BY_ID[i]["fasteners"]["type"]
               and "Brace pivot" in BY_ID[i]["units"][0])
beat("Brace 1, built on the assembly table",
     "Each brace is built on the assembly table first. A diagonal gets an 80/20 pivot at each end, held by a "
     "socket head into the extrusion's end tap, with a 6 mm key.",
     [("S1-124", "S1-131")],
     facts=[{"k": "Parts", "v": "1 diagonal, 2 × 80/20 14014 pivot", "tag": "source"}],
     gap=f"v4 drives {pivot_m8} M8 pivot screws; parts.csv E4 has 8 × M8 × 25 plus 8 × M6 SHCS into T-nuts")

beat("Brace 1 onto the machine",
     "Two T-nuts go into the post, and the brace is carried from the table and set in place between the post "
     "and the cross-beam.",
     [("S1-132", "S1-133")])

beat("Brace 2",
     "Brace 2 is the same: built on the table with its two pivots, then carried over and set against two T-nuts "
     "in the other post.",
     [("S1-134", "S1-143")])

beat("Front knee braces",
     "Two 45 degree knee braces stiffen the front. Each takes an M8 socket head at the post and one at the front "
     "cross-beam, with a 6 mm key.",
     [("S1-144", "S1-151")],
     facts=[{"k": "Parts", "v": "2 × 80/20 30-2565 (E4)", "tag": "source"}])

beat("Brace 3, a back knee brace",
     "Brace 3 is a back knee brace. It waits for both cross-beams, a fix from Edison's review, then goes on "
     "the same way, with a last pivot screw into the cross-beam.",
     [("S1-152", "S1-161")])

beat("The front cross-beam's last brackets",
     "Two more brackets finish the front cross-beam, each with a T-nut and two button heads.",
     [("S1-162", "S1-169")])

beat("Brace 4, the other back knee brace",
     "Brace 4 completes the frame, built on the table and screwed in like brace 3.",
     [("S1-170", "S1-179")])

n_b10s, n_b10w = fg_count(r"^Base-frame knee brace screws"), fg_count(r"^Base-frame knee brace screws", True)
still("Not in v4: eight base-frame knee braces (B10)",
      "Since version 4, issue 409 added eight more 45 degree braces, two at each support post, where the frame was "
      "softest. Each takes two M8 × 16 socket heads with washers into slide-in T-nuts. They raise the upper "
      "frame's sway on its base from 18 to 32 Hz.",
      "b10-knee-braces.png", "Current model (ft_model.py, S1): the B10 knee braces, highlighted",
      [{"k": "Parts", "v": "8 × 80/20 30-2565 (B10)", "tag": "source"},
       {"k": "Fasteners", "v": f"{n_b10s} × M8 × 16 SHCS, {n_b10w} washers, 13025 T-nuts", "tag": "model"},
       {"k": "Tool", "v": "6 mm hex key", "tag": "estimate"},
       {"k": "Torque", "v": "snug: none given", "tag": "estimate"},
       {"k": "Time", "v": tmin(n_b10s * PER_FASTENER + 8 * ALLOW["place"]), "tag": "estimate"},
       {"k": "Sway mode", "v": "18 → 32 Hz (parts.csv B10)", "tag": "model"}],
      "Not in v4's render: #409's B10 braces (parts.csv B10; PR 473 counts their screws)")

beat("Level the frame",
     "With the frame together, a 24 inch level goes on both rails, and the feet are shimmed until the frame is "
     "level, so the powder layer will be even. Then the bracket screws are tightened in passes.",
     ["S1-180"],
     facts=[{"k": "Check", "v": "level to 0.5 mm/m", "tag": "estimate"}])

beat("Foot plates bolted through the bench",
     "Then each foot plate is bolted through the bench top with four M8 bolts, with washers and lock nuts "
     "underneath, and the brackets are screwed to the posts. Version 4's clip still shows the old wood screws; the "
     "next two pictures show the plates and the base rails' hold-downs.",
     [("S1-181", "S1-182")],
     gap="v4's render shows round 3's #10 wood screws; the procedure has #409's through-bolts (B2)")

n_b2b, n_b2n = fg_count(r"^Foot-plate through-bolts"), fg_count(r"^Foot-plate bolts under", True)
n_b2s = fg_count(r"^Front-post foot screws")
still("Front-post foot plates (B2), since #409",
      "The front posts now stand on two 5/8 inch aluminum foot plates. Each plate is through-bolted to the bench "
      "top with four M8 × 80 hex bolts, with fender washers and nylon-insert nuts underneath. The holes in the "
      "maple are drilled on site, through the plate.",
      "b2-b3-feet.png", "Current model (ft_model.py, S1): B2 foot plates and B3 hold-downs, highlighted",
      [{"k": "Parts", "v": "2 × 6061-T651 plate, 150 × 130 (B2)", "tag": "source"},
       {"k": "Bolts", "v": f"{n_b2b} × M8 × 80 hex, class 8.8; {n_b2n} nut sets", "tag": "model"},
       {"k": "Screws", "v": f"{n_b2s}: 2 × M12 × 35 flat head, 8 × M6", "tag": "model"},
       {"k": "Tool", "v": "13 mm wrench and socket, 8 and 4 mm keys", "tag": "estimate"},
       {"k": "Torque", "v": "snug: none given", "tag": "estimate"},
       {"k": "Drill on site", "v": "8 × 9 mm through the top (as the plate)", "tag": "estimate"}],
      "Not in v4's render: #409's foot plates (parts.csv B2)")

n_b3 = fg_count(r"^Base-frame hold-down")
still("Base-frame hold-downs (B3), since #409",
      "The base rails no longer stand loose. Six M6 socket heads go up through the bench top, with fender washers, "
      "into T-nuts in the base rails' bottom slots. The full bill of materials flags their length: an M6 × 60 "
      "would bottom in the rail's core, so it calls for 55.",
      "b2-b3-feet.png", "Current model (ft_model.py, S1): B2 foot plates and B3 hold-downs, highlighted",
      [{"k": "Fasteners", "v": f"{n_b3} × M6 SHCS, fender washers", "tag": "model"},
       {"k": "Length", "v": "× 60 in the model; × 55 per PR 473", "tag": "gap"},
       {"k": "T-nuts", "v": "6 × 80/20 13117", "tag": "source"},
       {"k": "Tool", "v": "5 mm hex key", "tag": "estimate"},
       {"k": "Drill on site", "v": "6 × 6.6 mm through the top", "tag": "estimate"},
       {"k": "Time", "v": tmin(n_b3 * 1.5), "tag": "estimate"}],
      "Size open: M6 × 60 bottoms in the 30-3030's core; PR 473's hole check says × 55")

sec("S1 · laser and PC on the bench")
beat("The laser chassis onto the bench",
     "The laser, a 6U rack chassis, goes onto the bench left of the frame, with its labels facing out. At about "
     "50 kg it is a two-person lift.",
     ["S1-183", "S1-185"], who="2 people",
     facts=[{"k": "Part", "v": "IPG YLR-400-SM-EOS, 6U chassis (L1)", "tag": "source"},
            {"k": "Mass", "v": "about 50 kg (parts.csv B4)", "tag": "source"}])

n_b4 = fg_count(r"^Laser chock screws")
still("Laser chocks (B4), since #409",
      "Since issue 409, six aluminum angle chocks hold the laser in place, 2 mm off its chassis, so it can't slide "
      "in an earthquake. Their screws go into threaded inserts set in the maple top.",
      "b4-chocks.png", "Current model (ft_model.py, S1): the B4 laser chocks, highlighted",
      [{"k": "Parts", "v": "6 × 6061 angle chock, 80 long (B4)", "tag": "source"},
       {"k": "Fasteners", "v": f"{n_b4}: 8 × 1/4-20 × 3/4, 4 × #10-24 × 5/8", "tag": "model"},
       {"k": "Inserts", "v": "12 × E-Z Lok, 1/4-20 and #10-24 (B8)", "tag": "source"},
       {"k": "Tool", "v": "5/32 and 1/8 in. keys, insert driver", "tag": "estimate"},
       {"k": "Torque", "v": "snug: none given", "tag": "estimate"},
       {"k": "Time", "v": tmin(n_b4 * 2.0), "tag": "estimate"}],
      "Not in v4's render: #409's chocks (parts.csv B4, B8)")

beat("The PC, and the RTC4 card in its slot",
     "The PC tower goes on the bench, and the RTC4 scan card goes into its free PCIe slot, with an antistatic "
     "strap on.",
     ["S1-184", "S1-186"],
     facts=[{"k": "Parts", "v": "PC (C1), SCANLAB RTC4 PCIe (L5b)", "tag": "source"},
            {"k": "Check", "v": "card seated, bracket screw in", "tag": "estimate"}])

beat("The cabinet stand, first pieces",
     "The control cabinet stands on its own T-slot frame on the bench. Its first six pieces go in: the stand's "
     "two sides and its 30 mm uprights.",
     [("S1-187", "S1-192")],
     gap="Not in v4: the stand's screws. PR 473 counts 4 × M8 × 25 flat heads and 30 × M6 (B9)")

beat("The cabinet stand, last pieces",
     "The last six pieces of the stand go in: its rails and the cross-bar the cabinet's bottom will bolt to.",
     [("S1-193", "S1-198")],
     gap="Not in v4: the stand's screws and T-nuts (C6b, B9)")

n_b9 = fg_count(r"^Cabinet stand base plate through-bolts")
n_b9s = fg_count(r"^Cabinet stand screws")
still("Cabinet stand base plates (B9), since #409",
      "Issue 409 also stood the cabinet stand on four half-inch plates, because the cabinet's weight sits in front "
      "of its uprights. Twelve M8 × 80 bolts go through the bench top, and four M8 flat heads hold the uprights.",
      "b9-cabinet-stand.png", "Current model (ft_model.py, S1): B9 base plates under the cabinet stand, highlighted",
      [{"k": "Parts", "v": "4 × 6061-T651 plate, 129 × 90 (B9)", "tag": "source"},
       {"k": "Bolts", "v": f"{n_b9} × M8 × 80 hex, class 8.8", "tag": "model"},
       {"k": "Screws", "v": f"{n_b9s}: 4 × M8 × 25 flat head, 30 × M6", "tag": "model"},
       {"k": "T-nuts", "v": "15 × 80/20 13117", "tag": "source"},
       {"k": "Tool", "v": "13 mm wrench, 5 and 4 mm keys", "tag": "estimate"},
       {"k": "Open", "v": "15 M6 taps not drawn in the plates", "tag": "gap"}],
      "Not in v4's render; PR 473: 15 of the 30 M6 go into taps the plates' drawings lack")

beat("The fiber's bend restrictor",
     "A gland on the chassis' rear strip will hold the process fiber where it leaves the laser, so it can't be "
     "bent too tight.",
     ["S1-200"],
     facts=[{"k": "Part", "v": "Lapp SKINTOP BS-M 16 gland", "tag": "source"}])

beat("The cabinet onto its stand",
     "The 24 by 24 inch steel cabinet goes onto its stand: the body with its feet and door, then the back panel's "
     "studs, hinges, gasket and latches. Its glands and everything on its back panel are chapter 4.",
     [("S1-213", "S1-219")],
     gap="Not in v4: the cabinet-to-stand bolts (C6b's cross-bar, #408). Glands and back panel: chapter 4")

sec("S1 · optics")
beat("The fiber mast and its first brackets",
     "The process fiber gets its own supports. The 30 mm mast goes up, and its first two corner brackets go on "
     "with a T-nut and a button head each. Chapter 5 covers the mast's base plate and its tie to the wall.",
     [("S1-258", "S1-264")],
     facts=[{"k": "Parts", "v": "80/20 30-3030 mast, 2 × 30-4302 (L12)", "tag": "source"}],
     gap="Mast base plate (B5) and wall tie: chapter 5")

beat("The spare-fiber reel",
     "A reel for the spare fiber goes on the mast: a ring of 12 inch PVC pipe on an aluminum disc.",
     ["S1-265"],
     facts=[{"k": "Part", "v": "12 in. PVC ring on a Ø380 5052 disc (L12)", "tag": "source"}],
     gap="Not drawn: the disc's 4 M6 holes to the mast (PR 473's hole check)")

beat("The boom and the drop",
     "Three more brackets carry the boom out over the frame and the drop down to the head, each with two T-nuts "
     "and two button heads.",
     [("S1-266", "S1-274")],
     facts=[{"k": "Brackets", "v": "3 × 80/20 30-4302 (L12)", "tag": "source"}])

beat("The head's far-side support",
     "A support plate goes between both cross-beams on the far side of the scan head, on four angle brackets. "
     "Version 4 shows no screws for it.",
     [("S1-275", "S1-279")],
     facts=[{"k": "Parts", "v": "support plate, 4 angle brackets (MK-09)", "tag": "source"}],
     gap="Not in the model: the screws for MK-09's support plate and brackets")

beat("Photodiode branch: standoffs and plate",
     "The coaxial photodiode branch is built off the back of the head's mirror block: two standoffs, then a plate "
     "17 mm off the block.",
     [("S1-280", "S1-282")],
     facts=[{"k": "Parts", "v": "2 × Ø6 × 17 standoff, plate MK-22a", "tag": "source"}],
     gap="Open (PR 473): the plate's 4 M4 counterbores get 2 screws; the block's holes are estimated")

beat("Photodiode branch: fold and cage",
     "A 30 mm cage cube with a turning mirror goes on the plate, then four cage rods and an XY mount.",
     [("S1-283", "S1-284")],
     facts=[{"k": "Parts", "v": "cage cube, 4 × ER2 rod, ST1XY-S (MON4)", "tag": "source"}],
     gap="Not in the model: what joins the cube to the plate. The cage floats (check.md)")

beat("Photodiode optics and detector",
     "Into the cage go the lens tube with its 50 mm lens, the short-pass and band-pass filters, and the "
     "photodiode detector at the end.",
     [("S1-285", "S1-286")],
     facts=[{"k": "Parts", "v": "SM1L15, AC254-050-B, FESH1000, FBH700-40, PDA36A2", "tag": "source"}],
     gap="Floats in the model (check.md): the optics touch nothing within 1 mm")

beat("Collimator adapter and collimator",
     "The collimator adapter goes onto the scan head's input port, and the fiber's collimator into it.",
     [("S1-287", "S1-288")],
     facts=[{"k": "Parts", "v": "adapter MK-22b, the laser's collimator", "tag": "source"}],
     gap="Not in the model: the adapter's screws (PR 473: its 6 holes are empty)")

beat("Head-plate top flange",
     "A top flange goes across both cross-beams. The head plate will hang from it.",
     ["S1-289"],
     facts=[{"k": "Part", "v": "head-plate top flange (MK-09)", "tag": "source"}],
     gap="Not in the model: the flange's screws to the cross-beams")

beat("Head plate on the table: plate and brackets",
     "The scan head's flange plate is built on the assembly table: the plate, then six angle brackets that will "
     "meet the cross-beams.",
     [("S1-290", "S1-297")],
     facts=[{"k": "Parts", "v": "flange plate, 6 angle brackets (MK-09)", "tag": "source"}],
     gap="Not in the model: screws for the brackets")

beat("Head plate on the table: gussets",
     "Three gussets stiffen the plate against the brackets.",
     [("S1-298", "S1-300")],
     facts=[{"k": "Parts", "v": "3 gussets (MK-09)", "tag": "source"}],
     gap="Not in the model: screws for the gussets")

beat("The input mirror block and its mount",
     "The scan head's 45 degree input mirror block and its kinematic mount go onto the plate. The mount has two "
     "thumbscrews and four spring screws.",
     [("S1-301", "S1-302")],
     facts=[{"k": "Mount screws", "v": str(fg_count(r"^hurrySCAN input-mirror mount", True)) + " drawn (PR 473)",
             "tag": "model"}])

beat("The hurrySCAN, its turret and lens cell",
     "The hurrySCAN scan head goes onto the plate, then its input turret, the input mirror in its block, and the "
     "turret's lens cell. Version 4 still fits the bought head as separate pieces.",
     [("S1-303", "S1-306")],
     facts=[{"k": "Part", "v": "SCANLAB hurrySCAN 25 (L3)", "tag": "source"}],
     gap="Open (Edison fix 5): turret, mirror block and lens cell drawn from listing photos")

beat("Head labels, input plate, sockets, push-ins",
     "The head's labels, its input plate on its rail, the sockets on the entrance face, and the water and air "
     "push-ins complete the table build.",
     [("S1-307", "S1-311")])

beat("Head plate onto the machine",
     "The finished head plate is carried from the table and hung from the top flange between the cross-beams, "
     "one person lifting and one steadying the head.",
     ["S1-312"], who="2 people")

beat("The f-theta lens",
     "The 254 mm f-theta lens threads onto the head's output, then gets its label.",
     [("S1-313", "S1-314")],
     facts=[{"k": "Part", "v": "LINOS F-Theta-Ronar, f = 254 mm (L4)", "tag": "source"}])

beat("Collimator strain relief",
     "A boot on the collimator relieves strain on the fiber where it enters the head.",
     ["S1-315"])

sec("S1 · the deck")
beat("The deck plate",
     "The aluminum deck plate goes onto the support rails under the head. In S1 it carries only the guide-laser "
     "target. In S2 it moves into the box.",
     ["S1-316"],
     facts=[{"k": "Part", "v": "deck plate, 306 × 245, 10 mm 6061 (MK-01)", "tag": "source"}])

beat("Guide-laser target stand, on the table",
     "On the table, an anodized 80 mm target goes onto its stand.",
     [("S1-317", "S1-319")],
     facts=[{"k": "Parts", "v": "target stand MK-18, 80 × 80 × 3 target", "tag": "source"}])

beat("Target stand onto the deck",
     "The stand goes on the deck under the lens, so the guide laser has something to mark.",
     ["S1-320"])

beat("The process fiber",
     "The process fiber is laid from the laser along the mast, the boom and the drop to the collimator, never "
     "bent tighter than its minimum radius.",
     ["S1-332"])

beat("Five loop clamps on the fiber",
     "Five cushioned loop clamps hold the fiber to its supports, each with an M5 button head and a 3 mm key.",
     ["S1-333"],
     facts=[{"k": "Clamps", "v": "5 × MS21919 cushioned, 1/4 in. (L12)", "tag": "source"}])

# --- S1 summed up (the fastener and tool beats go back to S1's start)
kit("S1",
    "Here is every fastener S1 drives, in one table: {n}, T-nuts included. Most are M6 button heads on a 4 mm hex "
    "key, each into a drop-in T-nut that goes in by hand and turns 90 degrees. The M8 socket heads, on a 6 mm key, "
    "are mostly the brace pivots. Lay them out by type before you start.",
    "And the tools. Most S1 steps need only hands, and a 4 mm and a 6 mm hex key do almost all the rest. The bench "
    "fixings added since issue 409 need a few more: a 13 mm wrench and socket, a 5 mm key, two inch keys for the "
    "chocks, and a drill for the bench top.",
    more_tools=[{"text": "Since #409: 13 mm wrench and socket, for the M8 hex bolts", "value": "B2, B9", "tag": "estimate"},
                {"text": "Since #409: 5 mm key; 5/32 and 1/8 in. keys", "value": "B3, B4", "tag": "estimate"},
                {"text": "Since #409: drill, for the bench-top holes and inserts", "value": "B2 to B9", "tag": "source"}])
bom_holes("S1",
          "The full bill of materials checks every hole against a screw. For S1 it finds the bench top undrawn: its "
          "holes are drilled on site, through the plates. Two hole patterns on the scan head are estimates, to check "
          "when the head arrives. And a few plates have no holes drawn at all.",
          [["Bench top (B1)", "20 × M8, 6 × M6 holes, 12 inserts", "not drawn: drill on site"],
           ["Hold-downs (B3)", "6 × M6 × 55 SHCS", "model: × 60 bottoms in the rail"],
           ["Cabinet stand base plates (B9)", "15 × M6 taps", "not on the plates' drawing"],
           ["Cabinet table brackets (C6b)", "16 × M6 × 12 into T-nuts", "brackets not drawn (estimate: 8)"],
           ["Spare-fiber reel disc (L12)", "4 × M6 into the mast's slot", "holes not drawn in the disc"],
           ["Fiber loop clamps (L12)", "5 × M5 × 10 into T-nuts", "T-nuts not drawn"],
           ["Head flange plate (MK-09a)", "4 × M6 × 12 into the head", "pattern estimated: check on arrival"],
           ["Head far-side plate (MK-09f)", "4 × M5 × 12", "pattern estimated: no holes known"],
           ["Photodiode plate (MK-22a)", "4 counterbores, 2 screws", "mirror block's pattern estimated"],
           ["Target plate (MK-18b)", "4 × M3 × 8 button heads", "plate has no holes drawn"]])
model_check("S1",
            "Version 4's own model check found 3 parts in S1 that float: they touch nothing within 1 mm. Two are in "
            "the photodiode branch and one is the scan head's input mirror. They are soft findings, and the render "
            "gate still passes, but on the bench each one must be fixed in place by hand at its step.")
time_table("S1",
           "How long does S1 take? This chapter's allowance for each kind of step adds up to about {t} for one "
           "person. The schedule allows 1 day. Squaring and leveling are slow; placing parts is fast.",
           "1 day")

handoff("S1", "Chapter 4 picks up {n} of S1's steps: the cabinet's glands and its back panel, the plugs, the mains "
              "cord, the scanner and power cables, and the head's water and purge hoses. The water itself is "
              "chapter 5.")

beat("S1 reached: the hold point",
     "S1 ends at a hold point. The frame is square, level and plumb under load, every joint has been reached and "
     "tightened, and nothing is energized. The guide-laser and scanner checks that follow are in chapter 6.",
     ["S1-335"],
     facts=[{"k": "Now works", "v": "optics hung over the deck; nothing powered", "tag": "source"},
            {"k": "Next check", "v": "guide laser and scanner (ch. 6)", "tag": "source"},
            {"k": "Allowance", "v": "2-4 days for those checks", "tag": "estimate"}],
     auto=False)

# ------------------------------------------------------------------------------------------- S2
sec("S2 · the box around the beam")
title("S2: the box around the beam",
      "A stainless box, a window, a beam tube and a water-cooled dump",
      "S2 closes a stainless steel box around the beam. The beam enters through a window in the lid, inside a "
      "beam tube, and lands on a water-cooled dump for the first full-power checks.")
glance("S2", "S2 has about 100 steps and 30 fasteners. The box is a bought 16 by 12 by 8 inch stainless enclosure. "
             "Cutting its window bore, bulkhead holes and glands is chapter 2.",
       [{"text": "Box", "value": "Saginaw SCE-16EL1208SSLP, 304 (E1)", "tag": "source"},
        {"text": "Allowance: 'box cut and fitted'", "value": "1-2 days (ft_progression.py)", "tag": "estimate"}])
made_parts("S2", "S2's made parts are the window stack's rings, the split beam tube, the dump's stand and the deck "
                 "clamp cups.")

mark("S2")
sec("S2 · the box")
beat("The target stand comes off",
     "First the guide-laser target and its stand come off the deck. They aren't part of S2.",
     [("S2-001", "S2-002")])

beat("The cover-slide holder",
     "A cover-slide holder goes where the window will be. In the model it touches nothing yet.",
     ["S2-008"],
     facts=[{"k": "Part", "v": "cover-slide holder, Ø92 opening (MK-02)", "tag": "source"}],
     gap="Floats in the model (check.md): the holder touches nothing within 1 mm")

n_box = fg_count(r"^Box mounting screws")
beat("Box mounting screws, first rail",
     "The box is screwed to the support rails through its back, with M6 button heads on sealing washers. Version "
     "4 drives these screws before the box is in place, which is out of order.",
     ["S2-009"],
     gap=f"Order error in v4: these screws come before the box (S2-033); PR 473 counts {n_box} screws, v4 drives 8")

beat("A frame screw off for the key, then the second rail",
     "One frame screw sits on the hex key's axis, so it comes off, the second rail's box screws go in, and it "
     "goes straight back.",
     [("S2-010", "S2-012")],
     gap="v4 check: a take-off and refit (S2-010, S2-012) so a straight key reaches")

beat("The cover slide",
     "A 1 mm fused silica cover slide goes into the holder. It is cheap and sacrificial: it takes the spatter "
     "instead of the window.",
     ["S2-013"],
     facts=[{"k": "Part", "v": "cover slide, Ø101.6 × 1 mm (L8b)", "tag": "source"}])

beat("Panel studs and the water-line glands",
     "Two collar studs go in for the deck clamps, and two water-line glands go into the box's right wall.",
     [("S2-014", "S2-015")],
     facts=[{"k": "Glands", "v": "2 × M25 × 1.5 IP68, 13-18 mm (E8)", "tag": "source"},
            {"k": "Studs", "v": "2 × 3/8-16 collar studs", "tag": "source"}])

beat("Ground stud and latch cams",
     "A ground stud goes on the hinge wall, and the quarter-turn latch cams go under the flange.",
     [("S2-016", "S2-017")])

beat("Concealed hinges and their pins",
     "The two concealed hinges go on, with their L-pins.",
     [("S2-018", "S2-019")],
     facts=[{"k": "Parts", "v": "2 × Saginaw SCE-3918SS hinge", "tag": "source"}])

beat("Door ground stud and gasket",
     "The door gets its own ground stud and its poured-in-place gasket, the seal between lid and box.",
     [("S2-020", "S2-021")],
     facts=[{"k": "Seal", "v": "poured-in-place door gasket (E1)", "tag": "source"}])

beat("Inner clamp ring and door label",
     "The inner clamp ring for the window goes on the lid, and a label goes inside the door.",
     [("S2-022", "S2-023")])

beat("The window stack: ring and window",
     "The window stack is built on the table. The window ring goes down, and the 100 mm fused silica window goes "
     "into its seat.",
     [("S2-024", "S2-026")],
     facts=[{"k": "Window", "v": "Ø100 × 5 fused silica, NIR II coat (L8b)", "tag": "source"}])

beat("The window stack: flange and 8 screws",
     "The retaining flange goes over the window, and eight M3 flat heads go in flush. Version 4 types them as "
     "washers, put in by hand; they need a 2 mm key.",
     [("S2-027", "S2-028")],
     facts=[{"k": "Screws", "v": "8 × M3 flat head, flush: × 12 (model), × 20 (PR 473)", "tag": "gap"}],
     gap="Label error in v4: the 8 M3 flat heads are typed 'washer', tool 'hand'; PR 473 orders × 20")

beat("The window stack onto the lid",
     "The window stack goes onto the lid's window bore.",
     ["S2-029"])

beat("The beam tube's center section",
     "The split beam tube's center section goes on between the lens and the window, so the beam is never in the "
     "open. One more screw goes in here, and version 4 types it as a washer too.",
     [("S2-030", "S2-031")],
     facts=[{"k": "Part", "v": "beam tube center section (MK-10)", "tag": "source"}])

beat("The lens collar",
     "The beam tube's collar clamps onto the lens.",
     ["S2-032"],
     facts=[{"k": "Part", "v": "beam-tube lens collar (MK-10)", "tag": "source"}])

beat("The box onto the rails",
     "The box body goes onto the support rails, under the head. It is a two-person carry.",
     ["S2-033"], who="2 people",
     facts=[{"k": "Part", "v": "Saginaw 16 × 12 × 8 in. 304 box (E1)", "tag": "source"}])

beat("Hinge screws",
     "The hinges are screwed to the box with four socket heads, whose size the model doesn't give.",
     ["S2-034"],
     gap="Size unknown: the hinge screws are 'M?' in the procedure (4 × socket head, 3 mm key)")

beat("The lid onto its hinges",
     "The lid, with its window bore and camera port, goes onto the hinges.",
     ["S2-035"])

beat("The two quarter-turn latches",
     "Two quarter-turn latches go at the lid's front corners. Version 4 types their bezels as nuts.",
     [("S2-036", "S2-037")],
     gap="Label error in v4: the latch bezels are typed 'nut' with a 'wrench'")

sec("S2 · the dump")
beat("Thermocouple tees and the flowmeter",
     "The beam dump's water fittings come first: a thermocouple tee in each line, and a flowmeter, each on its "
     "hose barbs.",
     [("S2-038", "S2-039")],
     facts=[{"k": "Parts", "v": "Parker 2203P-4 tees, Gems FT-110", "tag": "source"}])

beat("The step-response detector",
     "The step-response detector's post goes on the deck, then the detector with its hood.",
     [("S2-040", "S2-041")],
     facts=[{"k": "Parts", "v": "Thorlabs TR75/M post, DET10A2 (L9b)", "tag": "source"}])

beat("The beam dump on the table, with its banjos",
     "On the table, the 1 kW water-cooled dump gets its banjo fittings: M8 banjo bolts on 3 mm spacers, with a "
     "13 mm wrench.",
     [("S2-042", "S2-044")],
     facts=[{"k": "Part", "v": "1 kW water-cooled beam dump (L9)", "tag": "source"}])

beat("The dump onto its stand, and into the box",
     "The dump goes onto its stand, and the stand into the box under the window.",
     [("S2-045", "S2-046")],
     facts=[{"k": "Part", "v": "dump stand (MK-31)", "tag": "source"}])

beat("The lid's interlock switch and key",
     "A safety switch goes on the box for the lid, with its key on an L-bracket on the door. Chapter 4 wires it "
     "into the safety relay and proves the chain.",
     [("S2-047", "S2-048")],
     facts=[{"k": "Parts", "v": "Omron D4NS-2CF, D4DS-K1 key (S5)", "tag": "source"}])

beat("The beam tube's interlock switch",
     "A tongue switch goes on the beam tube's collar, so opening the tube breaks the chain too.",
     ["S2-049"],
     facts=[{"k": "Part", "v": "Omron D4NS-2CF tongue switch (S5)", "tag": "source"}])

beat("The dump's water lines and banjo bolts",
     "The dump's two water lines are laid through the right-wall glands, and their banjo bolts are made up. A "
     "straight key can't reach these bolts in place, so they are made up on the bench with the dump on its stand.",
     [("S2-070", "S2-071")],
     gap="Access item (v4 check): the banjo bolts' axis runs through the box wall and the stand (Edison fix 13)")

beat("The deck clamp cups",
     "Two turned clamp cups go over the front panel studs, each held by a 3/8-16 nut with a 9/16 inch socket.",
     [("S2-077", "S2-080")],
     facts=[{"k": "Parts", "v": "2 × clamp cup, turned 6061 (MK-01)", "tag": "source"}])

beat("The deck plate into the box",
     "The deck plate moves from the rails into the box, under the clamp cups.",
     ["S2-084"])

# --- S2 summed up
kit("S2",
    "S2 drives far fewer fasteners: {n} in all. Three of the types are labeled wrong in version 4: screws typed as "
    "washers, latch bezels typed as nuts, and hinge screws with no size. The table shows them as version 4 has them.",
    "For S2, lay out a 4 mm and a 3 mm hex key, a 13 mm wrench for the banjo bolts, and a 9/16 inch socket for the "
    "deck clamp nuts. Two steps just say wrench, with no size, and the window-stack screws need a 2 mm key that "
    "version 4 leaves out.",
    more_tools=[{"text": "2 mm hex key, for the window-stack M3 flat heads", "value": "not in v4", "tag": "gap"}])
seals("S2",
      "S2 is where the box becomes a closed volume, so its seals matter. Here they are in order: the mounting screws "
      "on sealing washers, the water-line glands, the door gasket, the window stack, and the dump's water fittings. "
      "Each one is a leak path, and the leak check at FT-0's hold point, in chapter 6, will find any that is not "
      "seated.",
      [{"text": "Box mounting screws, M6, on sealing washers", "value": "S2-009", "tag": "model"},
       {"text": "Dump water-line glands, 2 × M25 IP68, right wall", "value": "S2-015", "tag": "model"},
       {"text": "Poured-in-place door gasket (comes with the box)", "value": "S2-021", "tag": "model"},
       {"text": "Window stack: Ø100 window, ring, flange, 8 × M3", "value": "S2-024", "tag": "model"},
       {"text": "Thermocouple tees on the dump's water barbs", "value": "S2-038", "tag": "model"},
       {"text": "Dump banjo bolts, 4 × M8 × 1.25, 13 mm wrench", "value": "S2-044", "tag": "model"},
       {"text": "Water-line banjo bolts, 2 more", "value": "S2-071", "tag": "model"}])
bom_holes("S2",
          "In S2 the full bill of materials and the model disagree most. The window-stack screws are M3 × 20, not "
          "12, because they pass through the door too. The cover-slide holder's screws can't reach at 25 mm. The "
          "beam tube's switch is tapped M3 but takes M4. And the dump stand has no drawing at all.",
          [["Box mounting screws", "4 (v4 drives 8)", "count differs"],
           ["Window stack (MK-02a)", "8 × M3 × 20 flat heads", "model names M3 × 12"],
           ["Cover-slide holder (MK-02c, e)", "4 × M4 × 35", "callout M4 × 25 can't reach"],
           ["Beam-tube seams (MK-10a)", "8 × M3 × 6 button heads", "latch has no part number"],
           ["Lens collar (MK-10c)", "2 × M4 × 10 nylon-tip set screws", "part number not chosen"],
           ["Beam-tube switch (MK-10c)", "2 × M4 × 35", "tapped M3: should be M4"],
           ["Lid switch on the box wall (S5)", "2 × M4 × 40, washers, lock nuts", "wall holes not drawn: drill"],
           ["Interlock keys' L-brackets (S5)", "2 × M4 × 12 a key", "bracket and holes not drawn"],
           ["Dump stand (MK-31)", "1 × M6 × 30 flat head", "no drawing: countersink, length"],
           ["Deck plate at the studs (MK-01)", "4 × 3/8-16 nuts", "table has Ø5.5 holes: studs are 3/8"]])
model_check("S2",
            "At S2, the model check found four things. The box's mounting screws need T-nuts out of the way first. "
            "The cover-slide holder floats. And the dump's banjo bolts cannot be reached: the box body and the dump "
            "stand both block the wrench's axis.")
time_table("S2",
           "S2 adds up to about {t} of hands-on time. The schedule allows 1 to 2 days for the box, cut and fitted. "
           "The difference is time these steps do not count, such as fitting by hand and rework.",
           "1-2 days")

handoff("S2", "Chapter 4 picks up {n} of S2's steps: the interlock station and the emission lamp, the 24 volt "
              "supply, the safety relay, the thermocouples on the beam tube and the window ring, their cables, and "
              "the cabinet's relays.")

beat("S2 reached: the hold point",
     "S2 ends at a hold point: protective earth first, then the interlock chain with the laser's emission "
     "inhibited. Once that passes, the full-power checks into the dump follow, in chapter 6.",
     ["S2-102"],
     facts=[{"k": "Now works", "v": "a closed box round the beam", "tag": "source"},
            {"k": "Next check", "v": "earth, interlocks, power into the dump (ch. 6)", "tag": "source"},
            {"k": "Allowance", "v": "1-2 days (ft_progression.py)", "tag": "estimate"}],
     auto=False)

# ------------------------------------------------------------------------------------------- FT-0
sec("FT-0 · cassette, first-track hardware")
title("FT-0: the cassette and the first-track hardware",
      "The heated Ø40 cassette, the piston rod and its gland, the nozzle, the camera and light ports",
      "FT-0 replaces the dump with the hardware for the first single tracks: a heated cassette with a 40 mm well, a "
      "piston rod held by a collar, a sealed rod gland, and ports for the camera and the lights.")
glance("FT-0", "FT-0 has the most steps of any stage, but most of them are wiring and gas, which chapter 4 shows. "
               "The mechanical part is the cassette, the rod and its gland, the box's new glands and the ports.",
       [{"text": "Allowance: 'FT-0 assembled in the box'", "value": "1-2 days (ft_progression.py)", "tag": "estimate"}])
made_parts("FT-0", "FT-0 brings the most made parts: the well block, the heater plate and substrate, the overflow "
                   "cup, the rod and its collar, the gland plate, the nozzle and collector, and the camera and light "
                   "ports.")

mark("FT-0")
sec("FT-0 · out with the dump")
beat("The dump's water lines, banjos and dump come out",
     "First the dump comes out: its water lines, its banjo fittings, then the dump itself.",
     [("FT-0-001", "FT-0-003")])

beat("The detector, glands, stand and fittings come out",
     "Then the detector and its post, the right-wall glands, the dump stand, the tees and the flowmeter.",
     [("FT-0-004", "FT-0-009")])

sec("FT-0 · the cassette")
beat("Heater and thermocouple leads, ready",
     "Before the cassette, its leads are prepared: the well block's heater and thermocouple leads on a loop "
     "clamp, and the plate heaters' leads in their sleeves.",
     [("FT-0-021", "FT-0-022")])

beat("The cassette on the table: four Macor standoffs",
     "The cassette is built on the table. Four Macor standoffs go down first. They hold the hot well block off the "
     "deck, because Macor insulates.",
     [("FT-0-023", "FT-0-027")],
     facts=[{"k": "Parts", "v": "4 × Macor standoff (H4)", "tag": "source"}])

beat("The well block and its thermocouple",
     "The well block goes on the standoffs. Its 40 mm bore is the build well, and a thermocouple goes into it.",
     [("FT-0-028", "FT-0-029")],
     facts=[{"k": "Part", "v": "well block, Ø40.00 bore (MK-03)", "tag": "source"}],
     gap="Not in the model: the block's screws (PR 473: 11 of its Ø2.5 holes are empty)")

beat("Heater plate, two heaters, thermocouple",
     "The heater plate is the piston's head. Two 50 W cartridge heaters and a thermocouple go into it.",
     [("FT-0-030", "FT-0-032")],
     facts=[{"k": "Heaters", "v": "2 × Ø6 × 20 mm, 24 V, 50 W (H1)", "tag": "source"},
            {"k": "Part", "v": "heater plate Ø39.8 × 24 (MK-04)", "tag": "source"}])

beat("The substrate disc",
     "The substrate disc goes on the heater plate. It is the build plate the powder is melted onto.",
     ["FT-0-033"],
     facts=[{"k": "Part", "v": "substrate disc Ø39.8 × 6 (MK-05)", "tag": "source"}],
     gap="Not in the model: the substrate's screws and dowels on the Ø40 (PR 473: holes empty)")

beat("The rope wiper and the overflow cup",
     "A fiberglass rope wiper seals the plate's edge so powder doesn't fall past it, and the overflow cup catches "
     "what the blade pushes past the well.",
     [("FT-0-034", "FT-0-035")],
     facts=[{"k": "Seal", "v": "fiberglass rope, 3 mm (H4)", "tag": "source"},
            {"k": "Part", "v": "overflow cup (MK-16)", "tag": "source"}])

beat("The cassette onto the deck",
     "The finished cassette is carried to the box and set on the deck plate, over the rod's hole.",
     ["FT-0-036"])

beat("The spreader bar, parked",
     "For FT-0 the powder is spread by hand, so a 48 mm ground spreader bar is parked in the box.",
     ["FT-0-037"],
     facts=[{"k": "Part", "v": "spreader bar, 48 mm, ground edge (M4)", "tag": "source"}])

beat("The block's thermocouple lead",
     "The well block's thermocouple lead is bent into place along its sheath.",
     ["FT-0-038"])

beat("The rod collar",
     "The rod collar goes on. It holds the plate at the powder plane until the piston stage arrives in FT-1.",
     ["FT-0-039"],
     facts=[{"k": "Part", "v": "rod collar (MK-17)", "tag": "source"}])

beat("Lead terminal bracket and block",
     "The lead terminal bracket goes on, with its pluggable terminal block for the heater and thermocouple leads.",
     [("FT-0-040", "FT-0-041")],
     facts=[{"k": "Part", "v": "lead terminal bracket (MK-17)", "tag": "source"}],
     gap="Floats in the model (check.md): the bracket touches nothing within 1 mm")

beat("The piston rod and its potted plug",
     "The piston rod goes up into the heater plate. Its plug, potted in vacuum epoxy, brings the heater wires out "
     "through the rod.",
     [("FT-0-042", "FT-0-043")],
     facts=[{"k": "Part", "v": "piston rod (MK-06)", "tag": "source"}])

beat("The rod gland on the table",
     "The rod gland seals the rod where it leaves the box. On the table its O-rings are seated first, then the "
     "plate is screwed up with four M5 socket heads on bonded seals, with a 4 mm key.",
     [("FT-0-044", "FT-0-047")],
     facts=[{"k": "Seals", "v": "2 × AS568-112 rod O-rings, bonded seals", "tag": "source"},
            {"k": "Part", "v": "rod gland plate (MK-07)", "tag": "source"}])

beat("The rod gland onto the box floor",
     "The gland goes onto the box floor around the rod.",
     ["FT-0-048"])

sec("FT-0 · box fittings and ports")
beat("Back to the bench: blanking plugs and a spare gland",
     "The box comes back to the bench for its FT-0 fittings. The right-wall glands get blanking plugs, and a spare "
     "M16 gland goes into the back wall.",
     [("FT-0-049", "FT-0-051")],
     facts=[{"k": "Parts", "v": "2 × M25 blanking plug (E8), M16 gland (H3)", "tag": "source"}])

beat("The lid back, and the leads' gland",
     "The lid goes back on, and an M20 gland goes into the back wall for the well block's leads.",
     [("FT-0-052", "FT-0-053")],
     facts=[{"k": "Part", "v": "IP68 M20 cable gland (H3)", "tag": "source"}])

beat("The argon feed bulkhead",
     "The argon feed bulkhead union goes through the left wall. Chapter 4 connects the feed line to it.",
     ["FT-0-054"],
     facts=[{"k": "Part", "v": "3/8 in. bulkhead union", "tag": "source"}])

beat("The slot nozzle, its feed tube and reducer",
     "The slot nozzle sits at the plate's edge, with its feed tube and reducer to the bulkhead.",
     [("FT-0-055", "FT-0-057")],
     facts=[{"k": "Part", "v": "slot nozzle, 45 × 4 mm (MK-11)", "tag": "source"}],
     gap="Not in the model: the nozzle's screws (PR 473: a Ø6.4 hole is empty)")

beat("The exhaust collector",
     "The exhaust collector sits opposite the nozzle and takes the argon, the fume and the spatter away to the "
     "filter.",
     ["FT-0-058"],
     facts=[{"k": "Part", "v": "exhaust collector (MK-11)", "tag": "source"}])

beat("Two light port rings",
     "Two light ports go into the box for the raking lights, one from the side at 15 degrees and one from the "
     "front at 30.",
     [("FT-0-065", "FT-0-066")],
     facts=[{"k": "Parts", "v": "2 × light port ring (MK-21)", "tag": "source"}],
     gap="Not in the model: each port ring's screws (PR 473: 4 × Ø3.4 and 4 × Ø6.0 holes empty)")

beat("The side light: LED, window, coupler, filter",
     "The side port gets its 25 mm window and its short-pass filter, and its LED goes on through a coupler.",
     [("FT-0-067", "FT-0-070")],
     facts=[{"k": "Parts", "v": "MCWHL7 LED, SM1T2, Ø25.4 window, FESH1000", "tag": "source"}],
     gap="Floats in the model (check.md): the LED touches nothing within 1 mm")

beat("The front light: window, filter, LED, coupler",
     "The front port gets the same: a window, a short-pass filter, its LED and a coupler.",
     [("FT-0-071", "FT-0-074")],
     gap="Floats in the model (check.md): the LED touches nothing within 1 mm")

beat("The camera post and swivel clamp",
     "The camera's post, foot and swivel clamp stand by the lid.",
     ["FT-0-075"],
     facts=[{"k": "Parts", "v": "MK-20a foot, TR50/M, SWC/M, TR30/M", "tag": "source"}])

beat("The camera port: ring, window, filter",
     "The camera port ring, bored 33.9 degrees off vertical, goes into the lid. Its window goes over a cover "
     "slide, then its short-pass filter.",
     [("FT-0-076", "FT-0-078")],
     facts=[{"k": "Part", "v": "camera port ring (MK-19)", "tag": "source"}],
     gap="Not in the model: the camera port ring's screws (PR 473: its 8 holes are empty)")

beat("The camera wedge",
     "A 2.9 degree wedge goes onto the post, to aim the camera at the plate.",
     ["FT-0-080"],
     facts=[{"k": "Part", "v": "layer camera wedge, 2.9° (MK-20c)", "tag": "source"}])

beat("The layer camera and its lens",
     "On the table, the 16 mm lens goes onto the camera. Then the camera goes onto the wedge, looking down "
     "through the port at the plate.",
     [("FT-0-081", "FT-0-084")],
     facts=[{"k": "Parts", "v": "Raspberry Pi HQ Camera, 16 mm lens (MON1)", "tag": "source"}])

# --- FT-0 summed up
kit("FT-0",
    "FT-0 drives only {n} fasteners in this chapter: the four M5 socket heads that hold the rod gland plate, on a "
    "4 mm key. Almost everything else in FT-0's mechanical steps sits in place, clamps, or threads in by hand.",
    "FT-0's tools are few: a 4 mm key for the gland screws, and a 13 mm wrench to take the dump's banjo bolts back "
    "out. The rest of FT-0's mechanical steps are done by hand.")
seals("FT-0",
      "FT-0 adds the seals around the powder bed: the potted lead plug, the rod gland with its two O-rings, the "
      "glands and plugs in the walls, the argon feed bulkhead, and three windows for the lights and the camera. "
      "The exhaust bulkheads and the box-air probe's union are chapter 4's.",
      [{"text": "Potted lead plug, vacuum epoxy", "value": "FT-0-043", "tag": "model"},
       {"text": "Rod gland plate, 2 O-rings, 4 × M5", "value": "FT-0-044", "tag": "model"},
       {"text": "Blanking plugs in the dump's water-line glands", "value": "FT-0-050", "tag": "model"},
       {"text": "IP68 cable glands: M16 spare, M20 for the leads", "value": "FT-0-051", "tag": "model"},
       {"text": "Argon feed bulkhead union, 3/8 in., left wall", "value": "FT-0-054", "tag": "model"},
       {"text": "Two light port rings with windows", "value": "FT-0-065", "tag": "model"},
       {"text": "Camera port window over a cover slide", "value": "FT-0-077", "tag": "model"},
       {"text": "Exhaust bulkheads, box-air probe union", "value": "ch. 4", "tag": "model"}])
bom_holes("FT-0",
          "At FT-0, version 4 drives no screws into the cassette. The full bill of materials gives the well block's "
          "standoffs four M3 × 35 screws, and finds the heater plate's set screw too short to reach the rod. The "
          "port rings' holes are empty in the model.",
          [["Well-block standoffs (MK-01)", "4 × M3 × 35 up through the Macor", "v4 drives none"],
           ["Heater plate set screw (MK-04)", "M3 × 8 dog point", "stops 4.5 mm short of the rod"],
           ["Rod gland (MK-07)", "4 × M5 × 25 with bonded seals", "the seals are not in v4"],
           ["Camera post (MK-20a)", "M6 × 10 set screw", "nothing drawn joins post and foot"],
           ["Camera port ring (MK-19)", "4 × Ø3.4 and 4 × Ø6.0 holes", "empty in the model"],
           ["Light port rings (MK-21)", "4 × Ø3.4 and 4 × Ø6.0 each", "empty in the model"],
           ["Well block (MK-03)", "11 × Ø2.5 holes", "empty in the model"],
           ["Lead terminal bracket (MK-17)", "no screw", "floats: nothing holds it"]])
model_check("FT-0",
            "At FT-0, the model check found seven parts that float. Three are in this chapter: the lead terminal "
            "bracket and the two raking-light LEDs. The other four are chapter 4's: the Pi node, a gas panel fitting, "
            "the argon flowmeter regulator and an exhaust union.")
time_table("FT-0",
           "FT-0's mechanical steps add up to about {t}. The schedule allows 1 to 2 days to assemble FT-0 in the box, "
           "and that includes the wiring and gas that chapter 4 shows.",
           "1-2 days")

handoff("FT-0", "Chapter 4 picks up {n} of FT-0's steps, by far the most: the Pi node and its I/O, the gas panel, "
                "the argon supply, the exhaust and its filter, the oxygen analyzers, the instruments, and the cables "
                "and hoses between them.")

beat("FT-0 reached: the hold point",
     "FT-0 ends at a hold point: a gas leak check, the oxygen monitors calibrated, the heater cutout proven, and a "
     "powder-free heat-up. Then come the first single tracks, in chapters 6 and 7.",
     ["FT-0-285"],
     facts=[{"k": "Now works", "v": "a heated Ø40 well, hand-spread powder", "tag": "source"},
            {"k": "Next check", "v": "leak, O2, heater cutout (ch. 6)", "tag": "source"},
            {"k": "Allowance", "v": "1-2 days (ft_progression.py)", "tag": "estimate"}],
     auto=False)

# ------------------------------------------------------------------------------------------- FT-1
sec("FT-1 · piston, recoater, hopper, heater")
title("FT-1: the piston, the recoater, the hopper and the heater",
      "Two Zaber stages, a riveted hopper with a cord blade, four more heaters",
      "FT-1 is the upgrade that makes layers. A stage under the box lowers the plate, a stage on the deck moves a "
      "hopper and blade across it, and four more heaters keep the well block at temperature.")
glance("FT-1", "FT-1 adds the two stages and the hopper, and takes off what FT-0 used only for hand spreading. "
               "The schedule allows 1 to 2 days for the upgrade.",
       [{"text": "Allowance: 'FT-0 -> FT-1 upgrade'", "value": "1-2 days (ft_progression.py)", "tag": "estimate"}])
made_parts("FT-1", "FT-1's made parts are the piston stage's bracket plate and rod-end block, the hopper and its "
                   "arm, and the stage shield.")

mark("FT-1")
sec("FT-1 · out with the hand-spreading parts")
beat("Gas-side parts come off",
     "The FT-0 parts the upgrade changes come off first: the argon regulator and its hose, the heater supply, and "
     "parts of the gas panel. Chapter 4 refits them.",
     [("FT-1-001", "FT-1-011")])

beat("Spreader bar, rod collar, lead bracket come off",
     "Then the spreader bar, the rod collar, the lead terminal bracket and its block come off, because the "
     "stage will hold the rod from now on.",
     [("FT-1-012", "FT-1-021")])

sec("FT-1 · the piston")
beat("Piston module on the table: bracket plate",
     "The piston module is built on the table. Its bracket plate and riser are screwed down with four M6 socket "
     "heads, with a 5 mm key. Version 4 says these screws go into the base rails, though the module is on the "
     "table.",
     [("FT-1-029", "FT-1-031")],
     facts=[{"k": "Part", "v": "bracket plate and riser (MK-15)", "tag": "source"}],
     gap="Order question: a table build whose 4 screws go 'to the base rails'")

beat("The vertical stage, its platform and knob",
     "The Zaber vertical stage goes onto the riser, with its platform and its knob.",
     [("FT-1-032", "FT-1-034")],
     facts=[{"k": "Stage", "v": "Zaber X-VSR20A-E01, 20 mm, 100 N (M2)", "tag": "source"}],
     gap="Not in the model: the stage's screws to the riser (PR 473: MK-15's holes empty)")

beat("The rod-end block and its clamp screw",
     "The rod-end block goes on the platform. An M4 clamp screw, on a 3 mm key, will grip the piston rod.",
     [("FT-1-035", "FT-1-036")],
     facts=[{"k": "Part", "v": "rod-end block (MK-15)", "tag": "source"},
            {"k": "To the platform", "v": "4 × M6 × 35 (PR 473): 1.6 mm of thread", "tag": "gap"}],
     gap="Not in the model: the block's 4 screws to the platform; PR 473: M6 × 35 too short, × 40")

beat("The acoustic emission sensor",
     "An acoustic emission sensor goes on the rod-end block under a small hold-down. It hears cracking and pores "
     "through the rod.",
     [("FT-1-037", "FT-1-038")],
     facts=[{"k": "Sensor", "v": "MISTRAS R15I-AST (MON5)", "tag": "source"}])

beat("The lead terminal block, on the module",
     "The lead terminal block moves onto the module, so the heater leads travel with the rod.",
     ["FT-1-039"])

beat("Piston module under the box",
     "The module goes under the box, and the rod is clamped in the rod-end block.",
     ["FT-1-040"])

sec("FT-1 · recoater and hopper")
beat("The recoater stage on the deck",
     "The recoater stage goes onto the deck plate inside the box, with its knob, connectors and LED.",
     [("FT-1-043", "FT-1-044")],
     facts=[{"k": "Stage", "v": "Zaber X-LSM150B-E03, 152.4 mm (M1d)", "tag": "source"}],
     gap="Not in the model: the stage's screws to the deck plate")

beat("The stage's carriage",
     "The stage's carriage is its moving block. The hopper's bracket bolts to it.",
     ["FT-1-045"])

beat("The hopper: two walls, four rivets",
     "The hopper is two bent stainless walls, joined by four 3/32 inch blind rivets. Version 4 calls the rivets "
     "nuts and gives them a wrench; they need a hand riveter.",
     [("FT-1-046", "FT-1-048")],
     facts=[{"k": "Part", "v": "hopper 20 × 46, 0.79 mm 304 (MK-08)", "tag": "source"}],
     gap="Label error in v4: the 4 rivets are typed 'nut' with a 'wrench'")

beat("The silicone cord blade",
     "A 3 mm silicone cord, 46 mm long, is the blade.",
     ["FT-1-049"],
     facts=[{"k": "Blade", "v": "silicone cord, 3 mm, 46 long", "tag": "source"}])

beat("The cord clamp",
     "Its clamp holds the cord with two tiny M2 button heads, on a 1.3 mm key.",
     [("FT-1-050", "FT-1-051")])

beat("Vibration motor saddle and ties",
     "A 4 mm saddle goes on the hopper, with two stainless cable ties for the motor.",
     ["FT-1-052"])

beat("The vibration motor and its weight",
     "The vibration motor goes in its saddle, with its weight on the shaft. It is pulsed to shake one dose out of "
     "the hopper's slit.",
     [("FT-1-053", "FT-1-054")],
     facts=[{"k": "Motor", "v": "QFF-130DHVZ-12290, 12 V (M3)", "tag": "source"}])

beat("The carriage bracket and arm",
     "The carriage bracket and arm join the hopper with three M3 button heads, on a 2 mm key.",
     [("FT-1-055", "FT-1-057")],
     facts=[{"k": "Part", "v": "carriage bracket and arm (MK-08)", "tag": "source"}])

beat("The hopper onto the carriage",
     "The hopper goes onto the stage's carriage, and four M3 socket heads hold its bracket, on a 2.5 mm key.",
     [("FT-1-058", "FT-1-059")])

beat("The stage shield",
     "The stage shield goes over the recoater stage to keep powder out of it. It waits until the hopper and its "
     "carriage screws are in, because it covers them.",
     ["FT-1-060"],
     facts=[{"k": "Part", "v": "stage shield (MK-12)", "tag": "source"}],
     gap="Not in the model: the shield's 3 screws (PR 473: its Ø3.4 holes are empty)")

sec("FT-1 · heater and fan")
beat("Four more heaters in the well block",
     "Four more 50 W cartridge heaters go into the well block, so the block and the plate can be held at the same "
     "temperature.",
     ["FT-1-062"],
     facts=[{"k": "Heaters", "v": "4 × Ø6 × 20 mm, 24 V, 50 W (H1)", "tag": "source"}])

beat("The box fan, on the table",
     "On the table, the 120 mm fan goes onto its bent bracket with its finger guard.",
     [("FT-1-064", "FT-1-066")],
     facts=[{"k": "Part", "v": "ebm-papst 4414 F, LZ30-4 guard (E7)", "tag": "source"}],
     gap="Not in the model: the fan's and bracket's screws")

beat("The box fan onto the machine",
     "The fan mounts behind the box and blows on its back wall while the machine runs.",
     ["FT-1-067"])

# --- FT-1 summed up
kit("FT-1",
    "FT-1 drives {n} fasteners, all small. They run from M6 socket heads on a 5 mm key down to M2 button heads on "
    "a 1.3 mm key. The four nuts in the table are really the hopper's blind rivets.",
    "Lay out five hex keys for FT-1, from 5 mm down to 1.3 mm, and a hand rivet tool for the hopper. Version 4 "
    "lists a wrench for the rivets.",
    more_tools=[{"text": "Hand rivet tool, for the hopper's 3/32 in. blind rivets", "value": "not in v4", "tag": "gap"}])
bom_holes("FT-1",
          "FT-1 has the most screws the model never draws: under the recoater stage, the shield's foot, the vertical "
          "stage and its riser. The rod-end block's M6 × 35 screws would catch only 1.6 mm of thread; an M6 × 40 "
          "would give 6.6.",
          [["Recoater stage base (MK-01)", "8 × M3 × 8 SHCS", "model draws none"],
           ["Stage shield foot (MK-01)", "3 × M3 × 8 SHCS", "model draws none"],
           ["Riser to bracket plate (MK-15a)", "4 × M5 × 12 SHCS", "model draws none"],
           ["Vertical stage base (MK-15b)", "4 × M6 × 30 SHCS", "model draws none"],
           ["Rod-end block to platform (MK-15c)", "4 × M6 × 35 SHCS", "1.6 mm of thread: M6 × 40"],
           ["Acoustic sensor hold-down (MK-15c)", "1 × M3 × 6 SHCS", "model draws none"],
           ["Cord clamp (MK-08c)", "2 × M2 × 3 button heads", "× 5 bottomed out (issue 349)"],
           ["Hopper walls (MK-08)", "4 × 3/32 in. blind rivets", "v4 types them as nuts"],
           ["Box fan bracket feet (E7)", "nothing", "no holes, nothing ordered"]])
model_check("FT-1",
            "At FT-1, the model check found one float, the argon regulator, which chapter 4 fits. Version 4's only "
            "access test is a straight 120 mm hex key along each screw's axis, and it found nothing blocked at FT-1. "
            "The fuller hand-operations check has not run on FT-1.",
            gap="Not run on FT-1: the hand-operations and interference check")
time_table("FT-1",
           "FT-1's steps add up to about {t}. The schedule allows 1 to 2 days for the upgrade from FT-0.",
           "1-2 days")

handoff("FT-1", "Chapter 4 picks up {n} of FT-1's steps: the stages' power and data cables, the supplies, the "
                "closed-loop box, the heater supply and controller, the new flowmeter and regulator, and the argon "
                "pigtails.")

beat("FT-1 reached: the hold point",
     "FT-1 ends at a hold point: a powder-free motion check of both stages, then a dry run of the dose and the "
     "stroke, with the shield on. The limits, home direction and cable travel are checked in chapter 6.",
     ["FT-1-136"],
     facts=[{"k": "Now works", "v": "both stages, hopper and blade, 6 heaters", "tag": "source"},
            {"k": "Next check", "v": "powder-free motion, dry dose (ch. 6)", "tag": "source"},
            {"k": "Allowance", "v": "1-2 days re-commission", "tag": "estimate"}],
     auto=False)

# ------------------------------------------------------------------------------------------- wrap-up
sec("Chapter 3 · summary")
card_table("Fasteners: v4's procedure against the full BOM",
           "Here is where version 4's procedure and the fastener-level bill of materials disagree. Some joints "
           "are counted differently, and issue 409's bench fixings are not in version 4 at all.",
           "Counts: v4 procedure.yaml vs PR 473 (fasteners-geometric.csv)",
           ["Joint", "v4", "PR 473", "Note"],
           [["Box mounting screws, M6 × 12", "8", str(n_box), "v4 drives 2 × 4"],
            ["Brace pivot screws", f"{pivot_m8} × M8", "16 (8 M8, 8 M6)", "v4: all M8"],
            ["Window-stack screws, M3 × 12", "8 'washers'", "8 (parts.csv)", "type label"],
            ["Hopper rivets, 3/32 in.", "4 'nuts'", str(fg_count(r'^Hopper rivets.*MK-08', True)), "type label"],
            ["Base-frame knee brace screws (B10)", "0", str(n_b10s), "#409"],
            ["Foot-plate through-bolts (B2)", "0", str(n_b2b), "#409"],
            ["Base-frame hold-downs (B3)", "0", str(n_b3), "#409: × 55"],
            ["Laser chock screws (B4)", "0", str(n_b4), "#409"],
            ["Cabinet stand bolts and screws (B9)", "0", str(n_b9 + n_b9s), "#409"]],
           tags=["model"] * 9, min_s=12)

card_list("Holes with no fastener (PR 473's hole check)",
          f"The full bill of materials also checked every hole in the model. Of {HOLES['holes']} holes, "
          f"{HOLES['holes_fastened']} have a fastener and {HOLES['holes_empty']} are empty; "
          f"{HOLES['holes_empty_in_made_parts']} of the empty ones are in parts we make. Those are screws the "
          "model, and so this chapter, doesn't show yet.",
          "Holes in the FT-1 model (bom-full/out/holes-summary.json)",
          [{"text": "Holes found", "value": str(HOLES["holes"]), "tag": "model"},
           {"text": "Fastened", "value": str(HOLES["holes_fastened"]), "tag": "model"},
           {"text": "Filled by another part", "value": str(HOLES["holes_filled_by_other_parts"]), "tag": "model"},
           {"text": "Empty", "value": str(HOLES["holes_empty"]), "tag": "model"},
           {"text": "Empty, in parts we make", "value": str(HOLES["holes_empty_in_made_parts"]), "tag": "gap"},
           {"text": "Fasteners with no hole", "value": str(HOLES["fasteners_no_hole"]), "tag": "model"}],
          gap="Not designed yet: the screws for 183 holes in our own parts", min_s=10)

card_list("Gaps this chapter showed",
          "To sum up the gaps: no torque is set for any joint; many plates and ports have no screws in the model; "
          "a few steps in version 4 are out of order or mislabeled; and version 4 predates issue four oh "
          "nine's bench fixings. None of the steps is given to a robot, and the hand-operations check hasn't run "
          "on FT-1.",
          "Open items for the build team",
          [{"text": "Torques for every joint", "value": "not set", "tag": "gap"},
           {"text": "Screws for MK-09, 11, 15, 19, 21, 22 and others", "value": "not in model", "tag": "gap"},
           {"text": "v4: box screws before the box (S2-009/011)", "value": "order", "tag": "gap"},
           {"text": "v4: washers, nuts for screws and rivets", "value": "labels", "tag": "gap"},
           {"text": "#409's B2, B3, B4, B9, B10", "value": "not in v4", "tag": "gap"},
           {"text": "B3 hold-down length, × 60 or × 55", "value": "open", "tag": "gap"},
           {"text": "Hinge screw size 'M?'", "value": "unknown", "tag": "gap"},
           {"text": "Hand-ops check on FT-1", "value": "not run", "tag": "gap"}],
          min_s=12)

title("Next: chapter 4, wiring and gas",
      "The cabinet, the interlocks, the sensors, the gas panel, the gas lines and the purge path",
      "That is the mechanical build. Chapter 4 goes back through the same 4 states for everything this "
      "chapter handed over: the cabinet, the interlocks, the sensors, the gas panel and the gas lines.")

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

# coverage: every S1..FT-1 assembly step is shown here or handed on
shown = USED | KEEP_HERE
rest = [s["id"] for s in STEPS if s["kind"] not in ("unpack", "pickup") and s["id"] not in shown]
print(f"{len(BEATS)} beats; v4 steps shown here: {len(shown & set(ORDER))}; handed to ch. 4/5: {len(rest)}")
