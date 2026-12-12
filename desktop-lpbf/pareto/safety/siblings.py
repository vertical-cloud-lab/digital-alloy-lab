"""The chamber run's architectures through the safety gate (issue #386).

In FT-1 the argon chamber is also the laser enclosure, so a chamber option changes LAS-01 (what the walls are), LAS-03
(windows), LAS-05/06 (which panels open without tools and carry a safety switch), LAS-13 (what a stalled beam hits)
and GAS-05 (the relief). The chamber run (issue #387, branch claude/pareto-chamber-20261212, options.csv at fdffba3d)
left 14 of its 15 rows at safety_pass = na. This script reads each row's description as the safety run understands
it, states what it assumes, and runs gate.check() on FT-1's baseline with that chamber swapped in.

    python desktop-lpbf/pareto/safety/siblings.py     -> out/sibling-chamber-gate.json, and a table on stdout

Carried over from the baseline in every case: FT-1's fixes (camera port window behind a baffle, signs, the O2 strobe,
one cylinder connected), the G9SE relay and the laser's two hardware interlock loops. A chamber with walls under
3 mm of steel or 6 mm of aluminum keeps SAF-BEAMCATCH, re-sized for that box by nhz.py's stalled-beam reach.
"""
from __future__ import annotations

import copy
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("safety_gate_siblings", HERE / "gate.py")
gate = importlib.util.module_from_spec(_spec)
sys.modules["safety_gate_siblings"] = gate
_spec.loader.exec_module(gate)

SOURCE = {"run": "chamber (issue #387)", "branch": "claude/pareto-chamber-20261212", "commit": "fdffba3d",
          "file": "desktop-lpbf/pareto/chamber/options.csv"}

D4NS = "Omron D4NS-2CF"


def _panels(*spec):
    """spec items: (name, tool_free, interlocked)."""
    return [{"name": n, "tool_free": tf, "interlocked": il} for n, tf, il in spec]


def _devices(*names, part=D4NS, kind="tongue_direct_opening"):
    return [{"part": part, "kind": kind, "channels": 2, "on": n} for n in names]


def _enc(etype="metal_box", wall="stainless", t=1.9, cone="thick_metal", panels=None, windows=None, enclosed=True):
    """A chamber's enclosure fields. Gate 1.6 asks a new enclosure type to restate every field that depends on it."""
    base = gate.baseline()["enclosure"]
    e = {"type": etype, "wall_material": wall, "wall_thickness_mm": t, "scan_cone_surfaces": cone,
         "beam_path_enclosed": enclosed,
         "access_panels": panels if panels is not None else copy.deepcopy(base["access_panels"]),
         "windows": windows if windows is not None else copy.deepcopy(base["windows"])}
    return e


FT1_PANELS = _panels(("lid", True, True), ("beam tube", True, True), ("box side panels", False, False))
FT1_DEVICES = _devices("lid", "beam tube")
FRONT_DOOR_RISER = _panels(("front door", True, True), ("head riser (bolted)", False, False))

CHAMBERS = [
    dict(id="CH-01", short="FT-1's Saginaw 16x12x8 box (as drawn)",
         changes={}, catch=True,
         assume=["FT-1's box, lid and split beam tube as the baseline"]),
    dict(id="CH-02", short="CH-01 with the braced g4b gantry", changes={}, catch=True,
         assume=["the gantry change touches no safety item"]),
    dict(id="CH-03", short="CH-01 with a welded g4b gantry", changes={}, catch=True,
         assume=["the gantry change touches no safety item"]),
    dict(id="CH-04", short="Wiegmann SSN4161208 16x12x8, 4 clamps", catch=True,
         changes={"enclosure": _enc(t=1.9), "gas": {"chamber_volume_l": 24.0}},
         assume=["the door is the lid, with FT-1's D4NS on it; 14 ga walls (the chamber run's assumption)"]),
    dict(id="CH-05", short="Wiegmann SSN4201608 20x16x8, 4 clamps", catch=True,
         changes={"enclosure": _enc(t=1.9), "gas": {"chamber_volume_l": 40.0}},
         assume=["as CH-04"]),
    dict(id="CH-06", short="Saginaw SCE-16148CHNFSS 16x14x8, 2 clamps, 16 ga", catch=True,
         changes={"enclosure": _enc(t=1.5), "gas": {"chamber_volume_l": 26.0}},
         assume=["as CH-04, 16 ga (1.5 mm) walls"]),
    dict(id="CH-07", short="Ideal Vacuum 12 in. aluminum cube, head on a closed riser", catch=False,
         changes={"enclosure": _enc("vacuum_chamber", "aluminum", 12.7, panels=FRONT_DOOR_RISER),
                  "interlocks": {"devices": _devices("front door")}, "gas": {"chamber_volume_l": 22.2}},
         assume=["the front door on knobs opens without tools, so it carries the safety switch",
                 "the riser is bolted and encloses the beam from the head to the Ø50.8 window: no tube interlock",
                 "plates >= 6 mm aluminum (thickness not read), so no beam catch",
                 "any stock glass viewport is blanked or covered (glass passes 1070 nm)"]),
    dict(id="CH-08", short="Ideal Vacuum welded 304 chamber 12x12x16 in.", catch=False,
         changes={"enclosure": _enc("vacuum_chamber", "stainless", 4.8, panels=FRONT_DOOR_RISER),
                  "interlocks": {"devices": _devices("front door")}, "gas": {"chamber_volume_l": 35.0}},
         assume=["as CH-07; walls >= 3 mm 304 (thickness not read)"]),
    dict(id="CH-09", short="Lesker BX1616S 16 in. box chamber", catch=False,
         changes={"enclosure": _enc("vacuum_chamber", "stainless", 6.0, panels=FRONT_DOOR_RISER),
                  "interlocks": {"devices": _devices("front door")}, "gas": {"chamber_volume_l": 64.0}},
         assume=["as CH-07; the hinged aluminum door carries the switch; walls >= 3 mm 304L (not read)"]),
    dict(id="CH-10", short="LACO 18x20 in. top-loading pot, clamped lid", catch=False,
         changes={"enclosure": _enc("vacuum_chamber", "stainless", 4.8,
                                    panels=_panels(("lid", True, True), ("beam tube", True, True))),
                  "interlocks": {"devices": FT1_DEVICES}, "gas": {"chamber_volume_l": 78.0}},
         assume=["the removable lid (clamped to hold pressure) and the split tube both carry switches, as FT-1",
                 "walls >= 3 mm 304 (not read)"]),
    dict(id="CH-11", short="Cleatech 2500-2-A acrylic glovebox", catch=True,
         changes={"enclosure": _enc("clear_polymer", "acrylic", 6.0,
                                    panels=_panels(("lid", True, True), ("beam tube", True, True),
                                                   ("glove ports", True, False), ("antechamber door", True, False))),
                  "gas": {"chamber_volume_l": 59.0}},
         assume=["the glove ports and antechamber open into the beam enclosure with no switch",
                 "its 5 mbar relief is a rated relief (a function problem below the T3's running pressure, "
                 "not a gate failure)"]),
    dict(id="CH-12", short="MTI VGB-1 stainless vacuum glovebox, covered window, capped glove ports", catch=False,
         changes={"enclosure": _enc("metal_glovebox", "stainless", 3.0,
                                    panels=_panels(("beam tube", True, True), ("viewing window cover", True, True),
                                                   ("glove port caps", True, True), ("antechamber inner door", True, True))),
                  "interlocks": {"devices": _devices("beam tube", "viewing window cover", "antechamber inner door") +
                                 _devices("glove port caps", part="Banner SI-RFD (coded)", kind="coded")},
                  "gas": {"chamber_volume_l": 100.0}},
         assume=["as the chamber run says: an interlocked steel cover on the viewing window and switched caps on the "
                 "glove ports while lasing; this also assumes a switch on the antechamber's inner door",
                 "the 3 mm 304 top and walls count as thick metal for a stalled beam (3 mm is the gate's floor)"]),
    dict(id="CH-13", short="80/20 frame with 6.35 mm 6061 panels, front door", catch=False,
         changes={"enclosure": _enc("metal_box", "aluminum", 6.35,
                                    panels=_panels(("front door", True, True), ("beam tube", True, True))),
                  "interlocks": {"devices": _devices("front door", "beam tube")}, "gas": {"chamber_volume_l": 36.0}},
         assume=["a split tube encloses the beam from the bridge-mounted head to the top-panel window, as FT-1",
                 "6.35 mm 6061 panels count as thick metal, so no beam catch; the 4.5 m of gasketed seams make the "
                 "Class 1 measurement (CLASS1_MEASURE) the step to watch"]),
    dict(id="CH-14", short="Outsourced 1.9 mm 304 sheet tub, 9.5 mm 6061 lid", catch=True,
         changes={"enclosure": _enc("metal_box", "stainless", 1.9), "gas": {"chamber_volume_l": 23.0}},
         assume=["the clamped lid and the split tube carry switches, as FT-1"]),
    dict(id="CH-15", short="Outsourced welded 304 box, 6 mm top, front door, closed riser", catch=False,
         changes={"enclosure": _enc("metal_box", "stainless", 3.0, panels=FRONT_DOOR_RISER),
                  "interlocks": {"devices": _devices("front door")}, "gas": {"chamber_volume_l": 23.0}},
         assume=["as CH-07; side walls >= 3 mm 304 (only the 6 mm top is stated), else keep SAF-BEAMCATCH"]),
]


def run() -> list[dict]:
    out = []
    for c in CHAMBERS:
        d = gate.with_changes(c["changes"])
        d["name"] = f"{c['id']}: {c['short']}"
        r = gate.check(d)
        why = [f"{f['rule']}: {f['why']}" for a in r["areas"].values() for f in a["failed"]]
        conditions = ["FT-1's fixes carried over (camera window behind a baffle, signs, O2 strobe, one cylinder)"]
        if c["catch"]:
            conditions.append("SAF-BEAMCATCH re-sized for this box (walls under 3 mm steel)")
        dev = d["interlocks"]["devices"]
        conditions.append("safety switches on: " + ", ".join(x["on"] for x in dev))
        out.append({"option_id": c["id"], "chamber": c["short"], "safety_pass": "yes" if r["pass"] else "no",
                    "failed_rules": r["failed_rules"], "why": why, "conditions": conditions if r["pass"] else [],
                    "assumptions": c["assume"],
                    "approval_weeks": r["approval_weeks"], "changes": c["changes"]})
    return out


def main():
    res = run()
    doc = {"gate_version": gate.GATE_VERSION, "source": SOURCE,
           "note": ("the safety run's reading of each chamber row, with its assumptions; the chamber run's own "
                    "safety_pass is unchanged. 'yes' means the gate passes with the listed conditions."),
           "results": res}
    (HERE / "out").mkdir(exist_ok=True)
    with open(HERE / "out" / "sibling-chamber-gate.json", "w") as fh:
        json.dump(doc, fh, indent=1)
    for r in res:
        print(f"{r['option_id']}  {r['safety_pass']:3s}  {r['chamber'][:60]:60s}  {', '.join(r['failed_rules'])}")
    return res


def table() -> str:
    """Markdown table for the README."""
    lines = ["| Chamber row | Architecture | Gate | Failed rules, or what it needs to pass |", "|---|---|---|---|"]
    for r in run():
        if r["safety_pass"] == "yes":
            what = "; ".join(r["conditions"][1:])
        else:
            what = "; ".join(r["why"])
        lines.append(f"| {r['option_id']} | {r['chamber']} | {'pass' if r['safety_pass'] == 'yes' else 'fail'} | "
                     f"{what.replace('|', '/')} |")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
