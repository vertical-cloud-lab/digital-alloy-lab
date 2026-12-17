"""Collect everything the bill of materials counts from: the model's parts in every state, and the fab pieces' holes
and stock (PR 294, the full bill of materials).

    python desktop-lpbf/fast-track/bom-full/collect.py          # ~5 min on 4 cores

Writes (all in out/):
  model-parts.csv   one row per (state, bed, part): name, parts.csv id, sub-assembly, solids, volume, bounding box
  model-solids.csv  one row per solid of every hardware-like part: its oriented-box extents (sorted), volume, centroid
  fab-pieces.csv    one row per fab piece (fab/parts.py build_all()): MK number, quantity, material, stock, stock part
                    number, route, state
  fab-holes.csv     one row per hole row of every fab piece: kind (tap, clear, cbore, csk, plain, ream, press), size,
                    count, axis, callout, note
  cables.csv        the electrical model's cable runs per state: route and needed length, stock length
and /tmp/bom/brep/<key>.brep for each distinct part (for holes.py).

The configurations the bill of materials counts are unions of states, by part name (a part drawn in several states is
one part; bom_full.py takes the largest count it has in any of them):
  FT-0  = S1 + S2 + FT-0
  FT-1  = S1 + S2 + FT-0 + FT-1 on the T3 bed + FT-1 with the Ø40 and Ø25 swaps (FT-1 orders all three beds)
  FT-1V = S1 + FT-1V   (FT-1V built in place of FT-1: no box, the cube's own deck and X-LSM100B)
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import multiprocessing as mp
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
OUT = HERE / "out"
CACHE = pathlib.Path("/tmp/bom")
BREP = CACHE / "brep"

BUILDS = [  # (key, state, bed)
    ("S1", "S1", None), ("S2", "S2", None), ("FT-0", "FT-0", None),
    ("FT-1/t3", "FT-1", "t3"), ("FT-1/d40", "FT-1", "d40"), ("FT-1/d25", "FT-1", "d25"),
    ("FT-1V", "FT-1V", None),
]
# Which builds make up each configuration (the union of their parts, by name; a part in several
# builds counts once, at its largest count). This follows parts.csv's FT0/FT1/FT1V columns: FT-1
# grows from S2 and does not order FT-0's own parts (G1, G3, H2, H2c, M4 and MK-17 have FT1 = 0
# there), and orders all three of its beds. FT-1V grows from S1 and keeps S2's beam dump; bom_full.py
# drops the box-only S2 parts from it (parts.csv FT1V = 0, or a made piece named for the box).
CONFIGS = {
    "FT-0": ["S1", "S2", "FT-0"],
    "FT-1": ["S1", "S2", "FT-1/t3", "FT-1/d40", "FT-1/d25"],
    "FT-1V": ["S1", "S2", "FT-1V"],
}

# parts whose solids are worth sizing one by one (fasteners, fittings, tubes, cables, seals, small bought hardware);
# anything with a word below in its name
HW_WORDS = ("screw", "bolt", "nut", "washer", "insert", "pin", "standoff", "stud", "t-nut", "rivet", "dowel", "o-ring",
            "gasket", "seal", "gland", "fitting", "union", "tee", "elbow", "connector", "bushing", "nipple", "adapter",
            "tube", "hose", "line", "pipe", "cable", "cord", "wire", "lead", "clamp", "bracket", "anchor", "chain",
            "ferrule", "terminal", "plug", "rail", "duct", "rope", "strap", "tie", "spacer", "pivot", "support",
            "cradle", "foot", "feet", "hinge", "latch", "label", "sign", "post", "angle", "chock", "reel", "clip")


def _obb(solid):
    """oriented bounding box half-extents (sorted, largest first, mm) of a solid"""
    from OCP.Bnd import Bnd_OBB
    from OCP.BRepBndLib import BRepBndLib
    b = Bnd_OBB()
    BRepBndLib.AddOBB_s(solid.wrapped, b, True, True, False)
    return sorted((2 * b.XHSize(), 2 * b.YHSize(), 2 * b.ZHSize()), reverse=True)


def _key(name):
    return hashlib.sha1(name.encode()).hexdigest()[:16]


def build_one(args):
    key, state, bed = args
    sys.path.insert(0, str(FT / "cad"))
    import ft_model as M
    import ft_electrical as E
    t0 = time.time()
    parts = M.build(state, bed=bed) if bed else M.build(state)
    rows, solids = [], []
    BREP.mkdir(parents=True, exist_ok=True)
    for i, p in enumerate(parts):
        bb = p.shape.BoundingBox()
        try:
            sols = p.shape.Solids()
        except Exception:
            sols = []
        try:
            vol = p.shape.Volume()
        except Exception:
            vol = float("nan")
        rows.append(dict(build=key, state=state, bed=bed or "", idx=i, name=p.name, pid=p.pid, sub=p.sub, group=p.group,
                         n_solids=len(sols), volume_mm3=round(vol, 1),
                         xmin=round(bb.xmin, 2), ymin=round(bb.ymin, 2), zmin=round(bb.zmin, 2),
                         xmax=round(bb.xmax, 2), ymax=round(bb.ymax, 2), zmax=round(bb.zmax, 2)))
        f = BREP / (_key(p.name) + ".brep")
        if not f.exists():
            try:
                p.shape.exportBrep(str(f))
            except Exception:
                pass
        low = p.name.lower()
        if any(w in low for w in HW_WORDS) or p.pid.startswith(("B", "E4", "L12", "G", "MK-07", "MK-02", "MK-25",
                                                                 "MK-28", "C6", "S1", "H3", "H4")):
            for j, s in enumerate(sols[:400]):
                try:
                    e = _obb(s)
                    c = s.Center()
                    solids.append(dict(build=key, name=p.name, pid=p.pid, j=j, l0=round(e[0], 2), l1=round(e[1], 2),
                                       l2=round(e[2], 2), volume_mm3=round(s.Volume(), 2), cx=round(c.x, 2),
                                       cy=round(c.y, 2), cz=round(c.z, 2)))
                except Exception:
                    pass
    cables = []
    try:
        for c in E.cable_table(state):   # the cables of the build just made (LAST[state])
            cables.append(dict(build=key, **{k: c.get(k) for k in ("key", "name", "route_mm", "need_mm", "extra_mm",
                                                                    "fixed", "stock_mm")}))
    except Exception as ex:  # noqa: BLE001
        cables.append(dict(build=key, key="error", name=repr(ex)))
    return key, rows, solids, cables, round(time.time() - t0, 1)


def fab_pieces():
    sys.path.insert(0, str(FT / "fab"))
    sys.path.insert(0, str(FT / "cad"))
    import parts as F
    pcs = F.build_all()
    pieces, holes = [], []
    for pc in pcs:
        r = pc.record()
        pieces.append(dict(pid=r["pid"], mk=r["mk"], name=r["name"], qty=r["qty"], material=r["material"],
                           route=r["route"], state=r["state"], stock=r["stock"], stock_pn=r["stock_pn"],
                           blank=json.dumps(r["blank"]) if r["blank"] else "", seal=r["seal"],
                           buy=json.dumps(r["buy"]) if r["buy"] else "",
                           outside=json.dumps(r["outside"]) if r["outside"] else "",
                           sheet=bool(r["sheet"]), n_holes=r["n_holes"], bbox=json.dumps(r["bbox"])))
        for h in r["holes"]:
            holes.append(dict(pid=r["pid"], mk=r["mk"], piece=r["name"], piece_qty=r["qty"], hid=h["id"],
                              kind=h["kind"], size=h["size"], n=h["n"], axis=h["axis"], callout=h["callout"],
                              pts=json.dumps(h["pts"])))
    return pieces, holes


def _write(path, rows):
    if not rows:
        path.write_text("")
        return
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def main():
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    with mp.Pool(min(4, len(BUILDS))) as pool:
        fab = pool.apply_async(fab_pieces)
        res = pool.map(build_one, BUILDS, chunksize=1)
        pieces, holes = fab.get()
    allp, alls, allc = [], [], []
    for key, rows, solids, cables, dt in res:
        print(f"{key}: {len(rows)} parts, {len(solids)} sized solids, {len(cables)} cables in {dt} s")
        allp += rows
        alls += solids
        allc += cables
    _write(OUT / "model-parts.csv", allp)
    _write(OUT / "model-solids.csv", alls)
    _write(OUT / "cables.csv", allc)
    _write(OUT / "fab-pieces.csv", pieces)
    _write(OUT / "fab-holes.csv", holes)
    (OUT / "configs.json").write_text(json.dumps(CONFIGS, indent=1))
    print(f"fab: {len(pieces)} pieces, {len(holes)} hole rows ({sum(int(h['n']) for h in holes)} holes in all)")
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
