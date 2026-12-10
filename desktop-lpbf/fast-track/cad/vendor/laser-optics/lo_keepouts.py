"""Where the head's and the laser's mating plugs and hoses go, for #352's harnesses (#348, extension E3).

    python desktop-lpbf/fast-track/cad/vendor/laser-optics/lo_keepouts.py [state ...]     (default: FT-1 FT-1V)

The model draws a keep-out for each plug, backshell and hose end on the bought parts' sockets and fittings
(lo_parts.hurryscan25()["keepout"], lo_parts.ylr_sm_6u()["keepout"]): the room the mating half needs, measured from
the panel, with its cable or hose leaving straight. This lists each one in the model's frame (mm; z = 0 on the
substrate's top face, +y to the back): the socket's center, the way the plug leaves, the room it needs, and its
bounding box. The cables themselves, their routes and the supplies are #352's.

Writes out/keepouts.md and out/keepouts.json next to this file.
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parents[1]
sys.path.insert(0, str(CAD))
import ft_model as M  # noqa: E402

OUT = HERE / "out"

# the keep-out compounds' solids in the order lo_parts builds them: (name, what mates, room needed from the panel)
HEAD = [("DIGITAL_IN (DB-25 female on the head)", "DB-25 male plug and backshell: XY2-100 from the RTC4", 50.0),
        ("POWER IN (DE-9 male on the head)", "DE-9 female plug and backshell: +-15 V supply", 45.0),
        ("WATER (push-in elbow)", "Ø6 tube, up", 40.0),
        ("WATER (push-in elbow)", "Ø6 tube, up", 40.0),
        ("AIR (straight push-in)", "Ø6 tube, up", 40.0)]
LASER = [("INTERLOCK (M12-type receptacle)", "M12-type plug", 55.0),
         ("RESET (M12-type receptacle)", "M12-type plug", 55.0),
         ("MODULATION INPUT (BNC-type)", "BNC plug", 45.0),
         ("RS-232 (DE-9)", "DE-9 plug and backshell", 45.0),
         ("ANALOG CONTROL (DA-15)", "DA-15 plug and backshell", 45.0),
         ("Mains (IEC C14 inlet)", "C13 plug", 60.0)]


def _rows(part, labels, water_names=()):
    sol = part.shape.Solids()
    labels = list(labels) + [(f"WATER {n} (on the rear block)", "hose end", 60.0) for n in water_names]
    assert len(sol) == len(labels), (part.name, len(sol), len(labels))
    out = []
    for s, (name, mate, room) in zip(sol, labels):
        bb = s.BoundingBox()
        c = s.Center()
        out.append(dict(socket=name, mates=mate, room_mm=room,
                        center_mm=[round(c.x, 1), round(c.y, 1), round(c.z, 1)],
                        bbox_mm=[round(v, 1) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]))
    return out


def measure(state):
    parts = M.build(state)
    head = next(p for p in parts if p.name.startswith("Keep-out: the head's"))
    laser = next(p for p in parts if p.name.startswith("Keep-out: the laser's"))
    water = list(M.LO.YLR_VARIANTS[M.P["laser"]]["water"])
    return dict(state=state, laser=M.P["laser"], head=_rows(head, HEAD), laser_rear=_rows(laser, LASER, water))


def write(res):
    OUT.mkdir(exist_ok=True)
    (OUT / "keepouts.json").write_text(json.dumps(res, indent=1))
    L = ["# Plugs and hoses on the head and the laser: where they go and the room they need (#348, for #352)", "",
         "Written by `lo_keepouts.py`. Frame: the model's (mm; z = 0 on the substrate's top face, +x to the right, +y to "
         "the back). Each row is a keep-out drawn on a socket or fitting: the mating half from the panel out to the room "
         "given, its cable or hose leaving straight. Bend radii and routes are #352's.", ""]
    for r in res:
        for key, title in (("head", "the hurrySCAN 25's entrance face and top"), ("laser_rear", f"the laser's back ({r['laser']})")):
            L += [f"## {r['state']}: {title}", "", "| Socket | Mates with | Room (mm) | Center x, y, z | Box x | Box y | Box z |",
                  "|---|---|---:|---|---|---|---|"]
            for k in r[key]:
                b = k["bbox_mm"]
                L.append(f"| {k['socket']} | {k['mates']} | {k['room_mm']:g} | {k['center_mm'][0]}, {k['center_mm'][1]}, "
                         f"{k['center_mm'][2]} | {b[0]} to {b[1]} | {b[2]} to {b[3]} | {b[4]} to {b[5]} |")
            L.append("")
    (OUT / "keepouts.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    states = sys.argv[1:] or ["FT-1", "FT-1V"]
    res = [measure(s) for s in states]
    write(res)
    for r in res:
        print(r["state"], len(r["head"]), "head,", len(r["laser_rear"]), "laser", flush=True)
