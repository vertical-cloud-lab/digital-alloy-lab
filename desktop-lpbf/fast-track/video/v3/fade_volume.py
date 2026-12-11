"""How much of the machine fades in a chapter's plan, and how much moves on checked paths (#363, v2.1).

Counting fade groups alone can mislead: joining a parts line's pieces (FT_V2_PID=lids) turned chapter 1's 33 fades
into 8, but those 8 held 89 parts and the laser's chassis. This counts each plan's fade groups, the parts in them
and their volume (each part's closed mesh volume, else its bounding box; a half-shell counts half its tube), against
the volume moved on checked paths, laid (cables) or lifted. The meshes are the render's cache under $FT_VIDEO/cache.

    python fade_volume.py 1 $FT_VIDEO/frames/ch1/plan.json [another plan.json ...]
    python fade_volume.py all              # every chapter's plan.json under $FT_VIDEO/frames, and the totals
"""
from __future__ import annotations

import glob
import json
import os
import pickle
import re
import sys

import numpy as np

FT_VIDEO = os.environ.get("FT_VIDEO", "/tmp/ft-video3")
STATES = {1: ("S1", None), 2: ("S2", "S1"), 3: ("FT-0", "S2"), 4: ("FT-1", "FT-0"), 5: ("FT-1T3", "FT-1"),
          6: ("FT-1T3D", "FT-1T3"), 7: ("FT-1V", "FT-1T3D")}
MOVES = ("adding", "taking out", "lay", "take up", "lifting out", "putting back")


def _cache(state):
    """The newest mesh cache of a state (render3's v2-<state>-<model hash>.pkl)."""
    c = sorted(glob.glob(f"{FT_VIDEO}/cache/v2-{state}-*.pkl"), key=os.path.getmtime)
    c = [p for p in c if re.fullmatch(rf"v2-{re.escape(state)}-[0-9a-f]{{12}}\.pkl", os.path.basename(p))]
    return pickle.load(open(c[-1], "rb")) if c else {}


def _vol(m):
    V, F = np.asarray(m["V"], float), np.asarray(m["F"], int)
    if len(F) == 0:
        return 0.0
    sv = abs(np.einsum("ij,ij->i", V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum() / 6.0)
    bb = float(np.prod(V.max(0) - V.min(0)))
    return sv if 0 < sv <= bb * 1.01 else bb


def measure(ch, plan_path):
    b, a = STATES[ch]
    meshes = {"B": _cache(b), "A": _cache(a) if a else {}}

    def litres(name):
        if "|" not in name:                       # a box
            return 0.0
        side, label = name.split("|", 1)
        base = re.sub(r" \((door|half \d)\)$", "", label)
        m = meshes.get(side, {}).get(base)
        if m is None:
            return 0.0
        return _vol(m) / 1e6 / (2 if re.search(r" \(half \d\)$", label) else 1)
    d = json.load(open(plan_path))
    out = dict(chapter=ch, fade_groups=0, fade_parts=0, faded_L=0.0, moved_L=0.0, swung=0, swung_L=0.0)
    for e in d["plan"]:
        v = sum(litres(n) for n in e.get("names", []))
        if e.get("what") in ("swing open", "swing shut"):      # v3: lids and doors on their hinges
            if e["what"] == "swing open":
                out["swung"] += 1
                out["swung_L"] += v
            continue
        if e.get("what") in ("fade in", "fade out"):
            out["fade_groups"] += 1
            out["fade_parts"] += len(e.get("names", []))
            out["faded_L"] += v
        elif e.get("what") in MOVES:
            out["moved_L"] += v
    out["faded_L"], out["moved_L"], out["swung_L"] = (round(out["faded_L"], 1), round(out["moved_L"], 1),
                                                      round(out["swung_L"], 1))
    return out


def main():
    if sys.argv[1:] == ["all"]:
        rows = [measure(ch, f"{FT_VIDEO}/frames/ch{ch}/plan.json") for ch in STATES
                if os.path.exists(f"{FT_VIDEO}/frames/ch{ch}/plan.json")]
        for r in rows:
            print(json.dumps(r))
        tot = {k: round(sum(r[k] for r in rows), 1) for k in ("fade_groups", "fade_parts", "faded_L", "moved_L", "swung",
                                                                   "swung_L")}
        print(json.dumps(dict(chapter="all", **tot)))
        return
    ch = int(sys.argv[1])
    for p in sys.argv[2:]:
        print(p, json.dumps(measure(ch, p)))


if __name__ == "__main__":
    main()
