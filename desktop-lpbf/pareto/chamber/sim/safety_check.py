"""Run every chamber option through the safety run's gate (issue #386, branch claude/pareto-safety-20261212).

Each option is described only by what it changes from the gate's passing baseline (FT-1 at 300 W with the gate's fixes):
the enclosure type, wall material and thickness, which panels open without tools and which are switched, the switches
themselves, the windows an eye can reach and the chamber's gas volume. Everything else (laser, room, argon supply,
powder handling, electrical) stays the baseline's, because this area doesn't change it.

The gate is read from the safety branch at run time (git show, into /tmp), not copied into this folder; the gate
version and the branch commit are written with the results.

Run:  /tmp/venv/bin/python desktop-lpbf/pareto/chamber/sim/safety_check.py    -> out/safety_check.json, out/safety_check.md
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out"
REPO = HERE.parents[3]
BRANCH = "origin/claude/pareto-safety-20261212"
GATE_PATH = "desktop-lpbf/pareto/safety/gate.py"


def load_gate():
    sha = subprocess.run(["git", "-C", str(REPO), "rev-parse", BRANCH], capture_output=True, text=True, check=True).stdout.strip()
    src = subprocess.run(["git", "-C", str(REPO), "show", f"{BRANCH}:{GATE_PATH}"], capture_output=True, text=True, check=True).stdout
    d = pathlib.Path("/tmp/pareto-chamber/safety_gate") / sha[:12]
    d.mkdir(parents=True, exist_ok=True)
    (d / "gate.py").write_text(src)
    spec = importlib.util.spec_from_file_location("gate", d / "gate.py")
    gate = importlib.util.module_from_spec(spec)
    sys.modules["gate"] = gate
    spec.loader.exec_module(gate)
    return gate, sha


D4NS = "Omron D4NS-2CF"


def sw(on):
    return {"part": D4NS, "kind": "tongue_direct_opening", "channels": 2, "on": on}


LID_PANELS = [{"name": "lid", "tool_free": True, "interlocked": True}, {"name": "beam tube", "tool_free": True, "interlocked": True},
              {"name": "box side panels", "tool_free": False, "interlocked": False}]
LID_DEVICES = [sw("lid"), sw("beam tube")]
DOOR_PANELS = [{"name": "door", "tool_free": True, "interlocked": True}, {"name": "riser panels (bolted)", "tool_free": False, "interlocked": False}]
DOOR_DEVICES = [sw("door")]


CATCH_PLATE = ("aluminum", 6.35)    # SAF-BEAMCATCH (the safety area's row): 1/4 in. 6061 in the stalled beam's reach


def lid_box(material, t, vol, typ="metal_box"):
    return {"enclosure": {"type": typ, "wall_material": material, "wall_thickness_mm": t, "access_panels": LID_PANELS},
            "interlocks": {"devices": LID_DEVICES}, "gas": {"chamber_volume_l": vol}}


def door_box(material, t, vol, typ="metal_box"):
    return {"enclosure": {"type": typ, "wall_material": material, "wall_thickness_mm": t, "access_panels": DOOR_PANELS},
            "interlocks": {"devices": DOOR_DEVICES}, "gas": {"chamber_volume_l": vol}}


def restate(gate, ch, catch):
    """Gate 1.6+ asks a changed enclosure to restate every field that depends on it, and 1.7 screens the plate a stalled
    beam reaches at the laser's power (LAS-13). catch: that plate is SAF-BEAMCATCH's 1/4 in. 6061, re-sized for this
    box; otherwise it is the chamber's own wall. The windows an eye can reach stay the baseline's (the camera port)."""
    import copy
    ch = copy.deepcopy(ch)
    e = ch["enclosure"]
    base = gate.baseline()["enclosure"]
    e.setdefault("scan_cone_surfaces", "thick_metal")
    e["scan_cone_material"], e["scan_cone_thickness_mm"] = CATCH_PLATE if catch else (e["wall_material"], e["wall_thickness_mm"])
    e.setdefault("beam_path_enclosed", True)
    e.setdefault("windows", copy.deepcopy(base["windows"]))
    return ch


OPTIONS = {
    "CH-01": ("FT-1 as drawn: Saginaw 16x12x8, lid + split tube switched", lid_box("stainless", 1.9, 24.0)),
    "CH-02": ("as CH-01, braced gantry", lid_box("stainless", 1.9, 24.0)),
    "CH-03": ("as CH-01, welded gantry", lid_box("stainless", 1.9, 24.0)),
    "CH-04": ("Wiegmann 16x12x8, lid + split tube switched", lid_box("stainless", 1.9, 24.0)),
    "CH-05": ("Wiegmann 20x16x8, lid + split tube switched", lid_box("stainless", 1.9, 40.0)),
    "CH-06": ("Saginaw 16x14x8 (16 ga), lid + split tube switched", lid_box("stainless", 1.5, 26.0)),
    "CH-07": ("12 in. aluminum cube, front door switched, riser bolted", door_box("aluminum", 12.7, 22.2, "vacuum_chamber")),
    "CH-08": ("Ideal welded 304 chamber, front door switched, riser bolted", door_box("stainless", 4.8, 35.0, "vacuum_chamber")),
    "CH-09": ("Lesker BX1616S, front door switched, riser bolted", door_box("stainless", 6.0, 64.0, "vacuum_chamber")),
    "CH-10": ("LACO pot, clamped lid + split tube switched", lid_box("stainless", 4.8, 78.0, "vacuum_chamber")),
    "CH-11": ("acrylic glovebox", {"enclosure": {"type": "polymer_glovebox", "wall_material": "acrylic", "wall_thickness_mm": 6.35,
                                                  "access_panels": LID_PANELS}, "interlocks": {"devices": LID_DEVICES},
                                    "gas": {"chamber_volume_l": 59.0}}),
    "CH-12": ("MTI VGB-1 stainless glovebox: viewing window under a switched steel cover, glove ports capped and switched, "
              "antechamber door switched, fixed beam tube",
              {"enclosure": {"type": "metal_glovebox", "wall_material": "stainless", "wall_thickness_mm": 3.0,
                             "access_panels": [{"name": "window cover", "tool_free": True, "interlocked": True},
                                               {"name": "glove port caps", "tool_free": True, "interlocked": True},
                                               {"name": "antechamber door", "tool_free": True, "interlocked": True},
                                               {"name": "beam tube (fixed)", "tool_free": False, "interlocked": False}]},
               "interlocks": {"devices": [sw("window cover"), sw("glove port caps"), sw("antechamber door")]},
               "gas": {"chamber_volume_l": 100.0}}),
    "CH-13": ("80/20 panel box: front door switched, panels and fixed tube bolted",
              {"enclosure": {"type": "metal_box", "wall_material": "aluminum", "wall_thickness_mm": 6.35,
                             "access_panels": [{"name": "door", "tool_free": True, "interlocked": True},
                                               {"name": "panels and fixed beam tube", "tool_free": False, "interlocked": False}]},
               "interlocks": {"devices": [sw("door")]}, "gas": {"chamber_volume_l": 36.0}}),
    "CH-14": ("bent 304 tub, flat 6061 lid on clamps + split tube switched", lid_box("stainless", 1.9, 23.0)),
    "CH-15": ("welded 304 box, front door switched, riser bolted", door_box("stainless", 1.9, 23.0)),
    "CH-16": ("Wiegmann 16x12x8 under a bolted portal with 3/8 in. aluminum walls: lid + split tube switched", lid_box("stainless", 1.9, 24.0)),
    "CH-17": ("stock 20x16x10 box standing upright: front door switched, riser bolted", door_box("stainless", 1.9, 48.0)),
    "CH-18": ("Wiegmann 16x12x8 under a bolted portal with steel walls: lid + split tube switched", lid_box("stainless", 1.9, 24.0)),
}


def main():
    gate, sha = load_gate()
    R = dict(gate_version=gate.GATE_VERSION, gate_branch=BRANCH.replace("origin/", ""), gate_commit=sha,
             baseline_pass=gate.passes(gate.baseline()), options={})
    for oid, (label, ch) in OPTIONS.items():
        # first on the chamber's own walls; where those don't hold a stalled beam (LAS-13), again with SAF-BEAMCATCH
        r = gate.check(gate.with_changes(restate(gate, ch, catch=False)))
        catch = False
        if not r["pass"] and ("LAS-13" in r["failed_rules"] or "LAS-00" in r["failed_rules"]):   # LAS-00: a wall the screen can't rate (acrylic)
            r_own = r
            r = gate.check(gate.with_changes(restate(gate, ch, catch=True)))
            catch = True
        failed = [f"{f['rule']}: {f['why']}" for a in r["areas"].values() for f in a["failed"]]
        own = ("" if not catch else
               " Its own walls fail LAS-13 or can't be screened (" + "; ".join(f"{f['why']}" for a in r_own["areas"].values() for f in a["failed"] if f["rule"] in ("LAS-13", "LAS-00"))[:300]
               + "), so the pass is with SAF-BEAMCATCH (1/4 in. 6061 in the stalled beam's reach, re-sized for this box).")
        R["options"][oid] = {"label": label, "pass": "yes" if r["pass"] else "no", "failed_rules": r["failed_rules"], "failed": failed,
                             "needs_beamcatch": catch, "approval_weeks": r["approval_weeks"],
                             "notes": ((f"gate {gate.GATE_VERSION} ({sha[:8]}): passes as described ({label}), on the gate's baseline otherwise." + own)
                                       if r["pass"] else f"gate {gate.GATE_VERSION} ({sha[:8]}): fails as described ({label}): " + "; ".join(failed) + own)}
        print(oid, R["options"][oid]["pass"], r["failed_rules"], "beam catch" if catch else "own walls")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "safety_check.json").write_text(json.dumps(R, indent=1))
    L = ["# Chamber options through the safety gate", "",
         f"Written by [`../sim/safety_check.py`](../sim/safety_check.py) with `gate.py` {R['gate_version']} from "
         f"`{R['gate_branch']}` at `{sha[:12]}`. Each option is the gate's passing baseline (FT-1 at 300 W with the gate's "
         "fixes) with this area's changes: enclosure type, walls, panels, switches, windows and gas volume. A pass here "
         "covers the enclosure; the gate's other areas stay as the baseline has them.", "",
         "Every option is first checked with a stalled beam landing on its own walls (LAS-13, screened at 300 W since gate 1.7). "
         "Where those walls don't hold it, the option is checked again with SAF-BEAMCATCH, the safety area's 1/4 in. 6061 "
         "plate, re-sized for that box. The safety run's own reading of these rows is its "
         "[`siblings.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/pareto-safety-20261212/desktop-lpbf/pareto/safety/siblings.py).", "",
         "| Option | Enclosure as described to the gate | Pass | Stalled beam lands on | Failed rules |", "|---|---|---|---|---|"]
    for oid, o in R["options"].items():
        L.append(f"| {oid} | {o['label']} | {o['pass']} | {'SAF-BEAMCATCH (1/4 in. 6061)' if o['needs_beamcatch'] else 'its own walls'} | {'; '.join(o['failed']) or ''} |")
    (OUT / "safety_check.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
