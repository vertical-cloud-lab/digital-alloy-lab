#!/usr/bin/env python3
"""Ask KiCad's own DRC whether a net may cross somewhere: draw the crossing on a copy and read the rule-area errors.

    python3 keepout_probe.py BOARD.kicad_pcb NET X0 Y0 X1 Y1 [--via X Y] [--json out.json]

reach_check.py answers "can this net reach that pad?" from the rule areas' shapes. This is the second way: on a copy
of the board (in a fresh temporary folder, beside copies of its .kicad_pro and .kicad_dru under the copy's name) it
draws a 0.5 mm track of NET from (X0, Y0) to (X1, Y1) on each layer in --layers (default F.Cu, In2.Cu and B.Cu,
the routing layers of a four-layer board whose In1.Cu is a plane), and a via at (X, Y) if asked. It then runs kicad-cli DRC and lists the "items_not_allowed" errors, the ones KiCad
raises for copper inside a keep-out or rule area. Other errors (clearance to the copper the probe runs over) are
counted, not listed: the probe is not a route. Exit 1 if any probe item is refused.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

import pcbnew

MM = pcbnew.FromMM


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("board")
    ap.add_argument("net")
    ap.add_argument("coords", nargs=4, type=float, metavar=("X0", "Y0", "X1", "Y1"))
    ap.add_argument("--via", nargs=2, type=float, metavar=("X", "Y"))
    ap.add_argument("--layers", default="F.Cu,In2.Cu,B.Cu", help="layers to draw the track on (default: F.Cu,In2.Cu,B.Cu)")
    ap.add_argument("--json")
    a = ap.parse_args()
    src = Path(a.board).resolve()
    tmp = Path(tempfile.mkdtemp(prefix="keepout_probe_"))
    try:
        b = pcbnew.LoadBoard(str(src))
        net = b.FindNet(a.net)
        if net is None:
            raise SystemExit(f"no net {a.net}")
        x0, y0, x1, y1 = a.coords
        drawn = []
        for name in a.layers.split(","):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(pcbnew.VECTOR2I(MM(x0), MM(y0)))
            t.SetEnd(pcbnew.VECTOR2I(MM(x1), MM(y1)))
            t.SetWidth(MM(0.5))
            t.SetLayer(b.GetLayerID(name))
            t.SetNet(net)
            b.Add(t)
            drawn.append(f"track on {name}")
        if a.via:
            tpl = next(t for t in b.GetTracks() if t.GetClass() == "PCB_VIA")
            v = pcbnew.Cast_to_PCB_VIA(tpl.Duplicate())
            v.SetPosition(pcbnew.VECTOR2I(MM(a.via[0]), MM(a.via[1])))
            v.SetNet(net)
            b.Add(v)
            drawn.append(f"via at ({a.via[0]}, {a.via[1]})")
        out = tmp / "probe.kicad_pcb"
        pcbnew.SaveBoard(str(out), b)
        for ext in (".kicad_pro", ".kicad_dru"):
            if src.with_suffix(ext).exists():
                shutil.copy(src.with_suffix(ext), out.with_suffix(ext))
        subprocess.run(["kicad-cli", "pcb", "drc", "--severity-all", "--format", "json", "-o", str(tmp / "drc.json"),
                        str(out)], check=True, capture_output=True)
        d = json.loads((tmp / "drc.json").read_text())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    mine = [v for v in d["violations"] if any(f"[{a.net}]" in i["description"] for i in v["items"])]
    refused = [{"rule": v["description"], "items": [i["description"] for i in v["items"]]}
               for v in mine if v["type"] == "items_not_allowed"]
    res = {"board": src.name, "net": a.net, "track": [x0, y0, x1, y1], "via": a.via, "drawn": drawn,
           "refused": refused, "other_errors_on_the_probe": dict(Counter(v["type"] for v in mine
                                                                         if v["type"] != "items_not_allowed"))}
    for r in refused:
        print("refused:", r["items"][0], "--", r["rule"])
    print(f"{len(refused)} of {len(drawn)} probe items refused by a rule area")
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())
