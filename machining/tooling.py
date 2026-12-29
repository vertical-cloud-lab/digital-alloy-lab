"""Tools and holders: the shapes the checks use, read from the program's own tool table where it has one.

Holders are stacks of (length, diameter) from the holder's nose up to the spindle's gauge line, then the spindle
nose. Dimensions are typical catalog values for CAT40 holders (marked approximate on screen until a maker's
model of the shop's own holder replaces them; see README).
"""
from __future__ import annotations

import re

# (length mm, diameter mm), nose first, up to the gauge line; then the spindle nose (role holder too)
HOLDERS = {
    "ER32": dict(name="CAT40 ER32 collet chuck, 2.36 in. gauge length (approximate)",
                 stack=[(28.0, 50.0), (20.0, 44.0), (12.0, 63.5)], approx=True),
    "ER16": dict(name="CAT40 ER16 mini-nut collet chuck, 2.75 in. gauge length (approximate)",
                 stack=[(40.0, 22.0), (14.0, 32.0), (12.0, 63.5)], approx=True),
    "EM12.7": dict(name="CAT40 1/2 in. end mill holder, 2.5 in. gauge length (approximate)",
                   stack=[(38.0, 38.1), (14.0, 44.0), (12.0, 63.5)], approx=True),
    "EM19.05": dict(name="CAT40 3/4 in. end mill holder, 2.5 in. gauge length (approximate)",
                    stack=[(38.0, 44.45), (14.0, 50.0), (12.0, 63.5)], approx=True),
    "BAND": dict(name="bandsaw blade guides (approximate)", stack=[], approx=True),
    "ARBOR": dict(name="CAT40 1 in. shell-mill arbor carrying the slitting saw (approximate)",
                  stack=[(40.0, 44.45), (12.0, 63.5)], approx=True),
}
SPINDLE_NOSE = [(40.0, 120.0)]          # the spindle cartridge's nose below the head (approximate)


def holder_for(tool: dict, choice: str | None = None) -> dict:
    """the holder a tool goes in: the job's choice, else an end mill holder for 1/2 and 3/4 in. end mills,
    a saw arbor for a saw, else an ER32 collet chuck"""
    key = choice
    if key is None:
        if tool.get("shape") == "saw":
            key = "ARBOR"
        elif tool.get("shape") == "band":
            key = "BAND"
        elif tool.get("shape") in ("endmill", "ball") and abs(tool["d"] - 12.7) < 0.05:
            key = "EM12.7"
        elif tool.get("shape") in ("endmill", "ball") and abs(tool["d"] - 19.05) < 0.05:
            key = "EM19.05"
        else:
            key = "ER32"
    h = dict(HOLDERS[key])
    h["key"] = key
    h["stack_full"] = list(h["stack"]) + SPINDLE_NOSE
    return h


def gauge_length(tool: dict, holder: dict) -> float:
    return tool.get("stickout", 40.0) + sum(L for L, _ in holder["stack"])


def parse_tool_comment(text: str) -> dict:
    """a tool from a header comment such as
    'LIBRARY T2 1/2 IN. [12.7 MM] 3-FLUTE CARBIDE END MILL, D12.700, STICK-OUT 45, FLUTES 32.0'"""
    t = text.upper()
    out = dict(name=text.strip())
    m = re.search(r"\bD\s*(\d+\.?\d*)", t)
    if m:
        out["d"] = float(m.group(1))
    m = re.search(r"STICK-?OUT\s*(\d+\.?\d*)", t)
    if m:
        out["stickout"] = float(m.group(1))
    m = re.search(r"FLUTES\s*(\d+\.?\d*)", t)
    if m:
        out["edge"] = float(m.group(1))
    if "BANDSAW" in t:
        out["shape"] = "band"
        m = re.search(r"KERF\s*(\d+\.?\d*)", t)
        out["w"] = float(m.group(1)) if m else 1.4
    elif "SAW" in t:
        out["shape"] = "saw"
        m = re.search(r"\[D(\d+\.?\d*)\s*X\s*(\d+\.?\d*)\]", t)
        if m:
            out["d"], out["w"] = float(m.group(1)), float(m.group(2))
        m = re.search(r"COLLAR D(\d+\.?\d*)", t)
        if m:
            out["hub_d"] = float(m.group(1))
        m = re.search(r"SCREW HEAD D(\d+\.?\d*)\s*X\s*(\d+\.?\d*)", t)
        if m:
            out["nut_d"], out["nut_h"] = float(m.group(1)), float(m.group(2))
    elif "SPOT" in t or "CHAMFER" in t or "COUNTERSINK" in t:
        out["shape"] = "spot"
        out["angle"] = 90.0
    elif "TAP" in t and "TAPER" not in t:
        out["shape"] = "tap"
    elif "DRILL" in t:
        out["shape"] = "drill"
        out["angle"] = 118.0
    elif "BALL" in t:
        out["shape"] = "ball"
    elif "FACE MILL" in t or "FACEMILL" in t:
        out["shape"] = "facemill"
    else:
        out["shape"] = "endmill"
    m = re.search(r"(\d)-FLUTE", t)
    out["flutes"] = int(m.group(1)) if m else (2 if out["shape"] in ("drill", "spot") else 3)
    if "d" not in out:
        m = re.search(r"\[(\d+\.?\d*)\s*MM\]", t) or re.search(r"(\d+\.\d+)\s*MM", t)
        if m:
            out["d"] = float(m.group(1))
    return out


def tools_from_program(prog, overrides: dict | None = None) -> dict:
    """T number -> tool dict, from the program's header, with the job's overrides on top"""
    tools = {}
    for tn, txt in prog.tools.items():
        tools[tn] = parse_tool_comment(txt)
    for k, v in (overrides or {}).items():
        tn = int(str(k).lstrip("T"))
        tools[tn] = {**tools.get(tn, {}), **v}
    for tn, v in tools.items():
        v.setdefault("stickout", v.get("length", 40.0))
        v.setdefault("edge", v["stickout"])
    return tools
