"""Fit check of the BYU-built recoater (byu_recoater.py) in FT-1, against the base branch's FT-1 model.

What it does:
  1. Loads FT-1 as the base branch's ft_model.build("FT-1", pz=0.5, hx=park, bed=...) draws it, cached as BREP by
     ../../cad/_build_cache.py's sibling build (one cache per bed and park; see CACHE below).
  2. Takes the Zaber out: the stage and its carriage, knob and M8 cable (M1d), the cordset (M1e), the shield (MK-12),
     the carriage bracket and its screws (MK-28's and MK-08's), and the vibration motor's cable (re-routed). The
     well-block leads (H1, H3, MON6's block TC) are cut at y 25 and re-routed (byu_recoater.wire_routes). The box
     gets the two new holes in its left wall: Ø40 for the seal housing and Ø12 for the purge branch's bulkhead.
  3. Clashes: the exact boolean volume of every module part with every FT-1 part whose bounding boxes overlap, at
     the hard stops, the soft ends, both parks of each bed and the middle; the moving parts are moved along x with
     the hopper, cord, clamp and vibration motor (FT-1's "recoater" group).
  4. Self-clearance: the moving module parts against the fixed ones over the same positions.
  5. The tightest clearances (BRepExtrema) of each module part at the parks.

Run (CadQuery 2.8, after the caches exist):  python fit_check.py [sfu1204]  ->  ../out/fit_check[_sfu1204].md and .json
A longer screw:  BYU_SCREW_EXTRA=26.5 python fit_check.py  ->  ../out/fit_check_extra26.5.md
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

import cadquery as cq
from OCP.BRep import BRep_Builder
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import byu_recoater as B  # noqa: E402

CACHE = pathlib.Path("/tmp/ftcache")
OUT = HERE.parent / "out"
V = cq.Vector
CLASH_MM3 = 0.05            # a common volume above this is a clash; touching faces give ~0
NEAR = 8.0                  # mm: report clearances under this

REMOVE_PIDS = {"M1d", "M1e", "MK-12"}
REMOVE_PREFIX = ("Carriage bracket and arm", "Bracket screws to the carriage", "Arm screws", "Vibration motor cable")
CUT_Y = {"Well-block heater and TC leads", "Well-block heaters: leads"}     # cut at y 25, the rest re-routed


def load(d: pathlib.Path):
    idx = json.loads((d / "index.json").read_text())
    out = []
    for e in idx:
        s = TopoDS_Shape()
        BRepTools.Read_s(s, str(d / e["file"]), BRep_Builder())
        e["shape"] = cq.Shape.cast(s)
        out.append(e)
    return out


def bb(shape):
    b = shape.BoundingBox()
    return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


def overlap(a, b, m=0.0):
    return a[0] < b[1] + m and a[1] > b[0] - m and a[2] < b[3] + m and a[3] > b[2] - m and a[4] < b[5] + m and a[5] > b[4] - m


def common_volume(a, b) -> float:
    try:
        return a.intersect(b).Volume()
    except Exception:
        return float("nan")


def distance(a, b) -> float:
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value() if d.IsDone() else float("nan")


def ft1_parts(bed: str, hx_cache: float):
    d = CACHE / f"{bed}-hx{hx_cache:+.1f}-pz+0.5"
    parts = load(d)
    keep = []
    for e in parts:
        if e["pid"] in REMOVE_PIDS or e["name"].startswith(REMOVE_PREFIX):
            continue
        if any(e["name"].startswith(k) for k in CUT_Y) or (e["pid"] == "MON6" and e["name"].startswith("Well-block")):
            e["shape"] = e["shape"].intersect(B.box(-400, 400, -400, 25.0, -400, 400))
        if e["name"].startswith("Saginaw SCE-16EL1208SSLP"):
            e["shape"] = (e["shape"].cut(B.cyl(B.HOUSING["hole_d"] / 2, (B.WALL_L_OUT - 2, B.SCREW_Y, B.SCREW_Z), "x", 6.0))
                          .cut(B.cyl(6.0, (B.WALL_L_OUT - 2, 175.0, -40.0), "x", 6.0)))
        try:
            e["bb"] = bb(e["shape"])
        except Exception:
            continue            # nothing left in front of y 25
        keep.append(e)
    return keep


def positions(bed):
    lo, hi = B.PARKS[bed]
    return sorted({B.HX_HARD[0], B.HX_SOFT[0], lo, 0.0, (lo + hi) / 2, hi, B.HX_SOFT[1], B.HX_HARD[1]})


def run_bed(bed: str, report: dict):
    t0 = time.time()
    hx_c = B.PARKS[bed][0]
    ft = ft1_parts(bed, hx_c)
    ft_static = [e for e in ft if e["group"] != "recoater"]
    ft_moving = [e for e in ft if e["group"] == "recoater"]
    fixed = B.fixed_parts() + B.purge_branch() + B.wire_routes(bed)
    for p in fixed:
        p.bb = bb(p.shape)
    clashes, self_clashes, tight = [], [], {}
    for hx in positions(bed):
        mov = B.moving_parts(hx, bed) + [B.vib_cable(hx, bed)]
        hop = [dict(e, shape=e["shape"].translate(V(hx - hx_c, 0, 0))) for e in ft_moving]
        for e in hop:
            e["bb"] = bb(e["shape"])
        for p in mov:
            p.bb = bb(p.shape)
        # moving module parts and the moved hopper against FT-1's static parts
        for p in mov:
            for e in ft_static:
                if overlap(p.bb, e["bb"], 0.1):
                    v = common_volume(p.shape, e["shape"])
                    if v > CLASH_MM3:
                        clashes.append(dict(hx=hx, a=p.name, b=e["name"], mm3=round(v, 2)))
        # fixed module parts against FT-1 (static parts once, the hopper at every position)
        for p in fixed:
            pool = hop + (ft_static if hx == positions(bed)[0] else [])
            for e in pool:
                if p.name.startswith("Well-block leads, re-routed") and e["name"].startswith("Well-block"):
                    continue            # the joint at y 25, where the base branch's bundle is cut
                if overlap(p.bb, e["bb"], 0.1):
                    v = common_volume(p.shape, e["shape"])
                    if v > CLASH_MM3:
                        clashes.append(dict(hx=hx, a=p.name, b=e["name"], mm3=round(v, 2)))
        # moving module parts against the fixed module parts
        for p in mov:
            for q in fixed:
                if overlap(p.bb, q.bb, 0.1):
                    v = common_volume(p.shape, q.shape)
                    if v > CLASH_MM3:
                        self_clashes.append(dict(hx=hx, a=p.name, b=q.name, mm3=round(v, 2)))
        # clearances at the parks
        if hx in B.PARKS[bed]:
            for p in mov + fixed:
                best = (1e9, "")
                for e in ft_static + hop:
                    if e["name"].startswith(("Saginaw", "Bench", "Gantry", "Frame", "Brace", "Bracket screws, M6",
                                             "Drop-in T-nuts", "Deck plate")):
                        continue        # the box, bench, frame and deck: the walls and posts are checked by the clash
                    if overlap(p.bb, e["bb"], NEAR):
                        dd = distance(p.shape, e["shape"])
                        if dd < best[0]:
                            best = (dd, e["name"])
                if best[0] < NEAR and not (p.name.startswith("Well-block leads, re-routed")
                                           and best[1].startswith("Well-block")):
                    k = (p.name, best[1])
                    tight[k] = min(tight.get(k, 1e9), round(best[0], 2))
    report[bed] = dict(positions=positions(bed), clashes=clashes, self_clashes=self_clashes,
                       tight=[dict(part=a, nearest=b, mm=v) for (a, b), v in sorted(tight.items(), key=lambda kv: kv[1])],
                       seconds=round(time.time() - t0, 1))
    print(f"{bed}: {len(clashes)} clashes with FT-1, {len(self_clashes)} inside the module, {time.time() - t0:.0f} s",
          flush=True)


def walls_and_frame(report: dict):
    """The drive outside the left wall against the frame's posts and braces, the bench and the fiber (T3 cache)."""
    ft = ft1_parts("t3", B.PARKS["t3"][0])
    drive = B.drive_parts() + B.purge_branch()
    out = []
    for p in drive:
        pb = bb(p.shape)
        best = (1e9, "")
        for e in ft:
            if overlap(pb, e["bb"], 30.0):
                dd = distance(p.shape, e["shape"])
                if dd < best[0]:
                    best = (dd, e["name"])
        out.append(dict(part=p.name, nearest=best[1], mm=round(best[0], 2)))
    report["drive"] = out


def write(report: dict):
    OUT.mkdir(exist_ok=True)
    sfx = "" if B.SCREW_OPTION == "sfu1610" else f"_{B.SCREW_OPTION}"
    if B.SCREW_EXTRA > 0:
        sfx += f"_extra{B.SCREW_EXTRA:g}"
    (OUT / f"fit_check{sfx}.json").write_text(json.dumps(report, indent=1))
    L = ["# BYU-built recoater: fit check in FT-1", "",
         f"Written by [`../cad/fit_check.py`](../cad/fit_check.py) from the base branch's FT-1 model (pz +0.5, both beds), "
         f"with the Zaber, its shield and its bracket taken out, and the module of [`../cad/byu_recoater.py`]"
         f"(../cad/byu_recoater.py) put in. Screw: {B.SCREW_OPTION.upper()}"
         f"{f', {B.SCREW_EXTRA:g} mm longer than drawn (BYU_SCREW_EXTRA: the bearing block MK-42d)' if B.SCREW_EXTRA else ''}. A clash is a common volume over "
         f"{CLASH_MM3} mm3.", ""]
    for bed in ("t3", "d40"):
        r = report[bed]
        L += [f"## {'T3 bed' if bed == 't3' else 'Ø40 bed'}", "",
              f"Positions checked (hopper center hx, mm): {', '.join(f'{h:g}' for h in r['positions'])}.", ""]
        L.append(f"- **Clashes with FT-1:** {len(r['clashes'])}" + ("" if r["clashes"] else " (none)"))
        for c in r["clashes"][:40]:
            L.append(f"  - hx {c['hx']:g}: {c['a']} with {c['b']}, {c['mm3']} mm3")
        L.append(f"- **Clashes inside the module (moving against fixed):** {len(r['self_clashes'])}"
                 + ("" if r["self_clashes"] else " (none)"))
        for c in r["self_clashes"][:40]:
            L.append(f"  - hx {c['hx']:g}: {c['a']} with {c['b']}, {c['mm3']} mm3")
        L += ["", "Tightest clearances at the parks (module part, nearest FT-1 part, mm):", "",
              "| module part | nearest FT-1 part | mm |", "|---|---|---:|"]
        for t in r["tight"][:25]:
            L.append(f"| {t['part']} | {t['nearest'][:70]} | {t['mm']:.2f} |")
        L.append("")
    L += ["## Outside the left wall", "", "| drive part | nearest FT-1 part | mm |", "|---|---|---:|"]
    for t in report["drive"]:
        L.append(f"| {t['part']} | {t['nearest'][:70]} | {t['mm']:.2f} |")
    L.append("")
    (OUT / f"fit_check{sfx}.md").write_text("\n".join(L) + "\n")
    print("wrote", OUT / f"fit_check{sfx}.md")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        B.use_screw(sys.argv[1])
    rep = {}
    for bed in ("t3", "d40"):
        run_bed(bed, rep)
    walls_and_frame(rep)
    write(rep)
