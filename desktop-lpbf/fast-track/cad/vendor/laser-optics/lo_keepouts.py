"""Where the head's and the laser's mating plugs and hoses go, for #352's harnesses (#348, extension E3).

    python desktop-lpbf/fast-track/cad/vendor/laser-optics/lo_keepouts.py [state ...]     (default: FT-1 FT-1V)

The model draws a keep-out for each plug, backshell and hose end on the bought parts' sockets and fittings
(lo_parts.hurryscan25()["keepout"], lo_parts.ylr_sm_6u()["keepout"]): the room the mating half needs, measured from
the panel, with its cable or hose leaving straight. This lists each one in the model's frame (mm; z = 0 on the
substrate's top face, +y to the back): the socket's center, the way the plug leaves, the room it needs, and its
bounding box. The cables themselves, their routes and the supplies are #352's.

It also measures the room the laser's back takes behind the bench: the laser stands with its back near the bench's
back edge, so its rear block, its water hoses, the process fiber's riser and the fiber's spare coil (a keep-out) reach
past that edge, and the bench can't stand against a wall.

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
        ("WATER (push-in elbow)", "Ø6 tube, +x (the elbow swivels)", 40.0),
        ("WATER (push-in elbow)", "Ø6 tube, +x (the elbow swivels)", 40.0),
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


BEHIND = [("the laser's chassis (rear block and water fittings)", "IPG YLR"),
          ("its plugs and water-hose ends (keep-out)", "Keep-out: the laser's"),
          ("the process fiber (its riser)", "Process fiber"),
          ("the fiber's spare coil (keep-out)", "Keep-out: the process fiber's spare coil")]


def behind(parts):
    """how far each item reaches past the bench's back edge (+y), and the fiber's highest point over the bench"""
    bench = next(p for p in parts if p.name == "Bench top").shape.BoundingBox()
    rows = []
    for what, key in BEHIND:
        bb = next(p for p in parts if p.name.startswith(key)).shape.BoundingBox()
        rows.append(dict(item=what, y_max_mm=round(bb.ymax, 1), past_edge_mm=round(bb.ymax - bench.ymax, 1),
                         x_mm=[round(bb.xmin, 1), round(bb.xmax, 1)], z_mm=[round(bb.zmin, 1), round(bb.zmax, 1)]))
    fib = next(p for p in parts if p.name == "Process fiber").shape.BoundingBox()
    return dict(bench_back_edge_y_mm=round(bench.ymax, 1), bench_top_z_mm=round(bench.zmax, 1), rows=rows,
                need_mm=max(r["past_edge_mm"] for r in rows),
                fiber_top_above_bench_mm=round(fib.zmax - bench.zmax, 1))


def measure(state):
    parts = M.build(state)
    head = next(p for p in parts if p.name.startswith("Keep-out: the head's"))
    laser = next(p for p in parts if p.name.startswith("Keep-out: the laser's"))
    water = list(M.LO.YLR_VARIANTS[M.P["laser"]]["water"])
    return dict(state=state, laser=M.P["laser"], head=_rows(head, HEAD), laser_rear=_rows(laser, LASER, water),
                behind=behind(parts), fiber=M.FIBER.get(state))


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
        b, f = r["behind"], r["fiber"] or {}
        L += [f"## {r['state']}: the room behind the bench", "",
              f"The bench's back edge is at y {b['bench_back_edge_y_mm']:g}. The laser stands with its back near it, so these "
              f"reach past it (the frame's +y):", "", "| Item | Reaches y | Past the bench's back edge (mm) | x | z |",
              "|---|---:|---:|---|---|"]
        for k in b["rows"]:
            L.append(f"| {k['item']} | {k['y_max_mm']:g} | **{k['past_edge_mm']:g}** | {k['x_mm'][0]:g} to {k['x_mm'][1]:g} | "
                     f"{k['z_mm'][0]:g} to {k['z_mm'][1]:g} |")
        L += ["", f"So the bench needs **{b['need_mm']:.0f} mm clear behind its back edge** at its left end (more with a "
              f"hand's room to reach the plugs), or the laser stands on a cart behind it. The fiber's riser and its high "
              f"run: the run is {f.get('high_run_above_bench_mm', 0):.0f} mm above the bench top, with "
              f"{f.get('length_mm', 0):.0f} mm of fiber from the strip to the collimator. The supports hold the riser and the "
              f"run's corner over the laser, so the fiber's own weight doesn't hang on the collimator (#363 integration, "
              f"parts.csv L12: an 80/20 mast on the bench top right of the laser, a boom along the run, a drop beside the "
              f"riser, five cushioned loop clamps, and a reel on the mast for the spare). With a 5 m fiber (IPG's shortest; L1's isn't listed), {f.get('spare_at_5m_mm', 0) / 1000:.1f} m is "
              f"spare.", ""]
    (OUT / "keepouts.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    states = sys.argv[1:] or ["FT-1", "FT-1V"]
    res = [measure(s) for s in states]
    write(res)
    for r in res:
        print(r["state"], len(r["head"]), "head,", len(r["laser_rear"]), "laser", flush=True)
