#!/usr/bin/env python3
"""Tool access along each drawn screw's axis in the CURRENT model (cad/ft_model.py at 499a3a4, built in memory by
/tmp/helperB/build_model.py and saved as BREP; the committed cad/out/ft-1.step is from Dec 9 and predates the model's
3/8-16 studs, moved latches and the bench fixtures, so it was not used).

For every solid of the chosen fastener parts: its long bounding-box axis is taken as the screw axis; five parallel rays
are cast outward from both ends, up to 250 mm, against every other part: one on the axis from the screw's end (the key
or bit), and four at 4 mm radius that start 8 mm out (an 8 mm bit holder; starting 8 mm out skips a counterbore's own
wall). The end with the longer clear run is taken as the head side (the thread end runs into metal). Reported:
the clear length over the head and the first part in the way.
    /tmp/venv/bin/python access_check.py /tmp/helperB/out/model-FT-1 access.csv
"""
import csv, json, math, pathlib, sys
import cadquery as cq
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Lin, gp_Pnt, gp_Dir

model = pathlib.Path(sys.argv[1])
out = pathlib.Path(__file__).resolve().parent / sys.argv[2]
idx = json.load(open(model / "index.json"))
PAT = ["screw", "bolt", "M3 x", "M4 x", "M5 x", "M6 x", "M8 x", "stud nut", "Stud nuts", "banjo", "flat head"]
SKIP = ["cable", "plug", "jackscrew", "terminal", "breaker", "PC with", "RTC4", "DIN rail", "[screws]", "dsub", "Thumb",
        "T-nuts", "cabinet", "Cabinet", "HDR-", "relay", "supply"]
MAXL, R, SKIP_OUT = 250.0, 4.0, 8.0
shapes = {}
def shape(i):
    if i not in shapes:
        shapes[i] = cq.Shape.importBrep(idx[i]["file"])
    return shapes[i]
inter = {}
def hit(i, p, d):
    """first hit distance of the ray p + t d on part i (None if none)"""
    if i not in inter:
        s = IntCurvesFace_ShapeIntersector(); s.Load(shape(i).wrapped, 1e-4); inter[i] = s
    s = inter[i]
    s.Perform(gp_Lin(gp_Pnt(*p), gp_Dir(*d)), 0.05, MAXL)
    ts = [s.WParameter(k) for k in range(1, s.NbPnt() + 1)]
    return min(ts) if ts else None

def box_hit(bb, p, d):
    """does the segment's (inflated) bounding box touch bb?"""
    q = [p[k] + MAXL * d[k] for k in range(3)]
    for k in range(3):
        lo, hi = min(p[k], q[k]) - R - 1, max(p[k], q[k]) + R + 1
        if bb[k + 3] < lo or bb[k] > hi:
            return False
    return True

rows = []
for r in idx:
    nm = r["name"]
    if not any(k in nm for k in PAT) or any(k in nm for k in SKIP):
        continue
    sols = shape(r["i"]).Solids()
    if not sols or len(sols) > 80:
        continue
    for n, s in enumerate(sols):
        b = s.BoundingBox()
        dims = [b.xlen, b.ylen, b.zlen]
        ax = max(range(3), key=lambda k: dims[k])
        oth = [dims[k] for k in range(3) if k != ax]
        if dims[ax] > 95 or dims[ax] < 4 or max(oth) > 32 or abs(oth[0] - oth[1]) > 0.4 * max(oth) + 0.5:
            continue
        c = [(b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2, (b.zmin + b.zmax) / 2]
        best = None
        for sgn in (-1, 1):
            d = [0, 0, 0]; d[ax] = sgn
            p0 = list(c); p0[ax] = (b.xmax, b.ymax, b.zmax)[ax] if sgn > 0 else (b.xmin, b.ymin, b.zmin)[ax]
            u = [0, 0, 0]; u[(ax + 1) % 3] = 1
            v = [0, 0, 0]; v[(ax + 2) % 3] = 1
            ring = [[p0[k] + SKIP_OUT * d[k] + R * (cu * u[k] + cv * v[k]) for k in range(3)]
                    for cu, cv in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            free, who = MAXL, ""
            for o in idx:
                if o["i"] == r["i"] or not box_hit(o["bbox"], p0, d):
                    continue
                t = hit(o["i"], p0, d)
                if t is not None and t < free:
                    free, who = t, o["name"]
                for p in ring:
                    t = hit(o["i"], p, d)
                    if t is not None and t + SKIP_OUT < free:
                        free, who = t + SKIP_OUT, o["name"]
            if best is None or free > best[0]:
                best = (free, who, sgn)
        rows.append(dict(part=nm[:110], pid=r["pid"], n=n, at=[round(x, 1) for x in c], axis="xyz"[ax],
                         head_side=("+" if best[2] > 0 else "-") + "xyz"[ax], screw_len_mm=round(dims[ax], 1),
                         clear_mm=round(best[0], 1), blocked_by=best[1][:90]))
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows), "screws checked")
agg = {}
for x in rows:
    a = agg.setdefault(x["part"], [0, 1e9, "", 0])
    a[0] += 1
    if x["clear_mm"] < a[1]:
        a[1], a[2] = x["clear_mm"], x["blocked_by"]
    a[3] += x["clear_mm"] < 60
for k, a in sorted(agg.items(), key=lambda kv: kv[1][1]):
    print(f"{a[1]:6.1f} mm min clear | {a[3]:2d}/{a[0]:2d} under 60 | {k[:95]} | by: {a[2][:60]}")
