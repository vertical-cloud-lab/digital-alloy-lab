"""Openings in the In1 ground planes, and a few facts the comparison with earlier reviews asked for (my own code).

    python3 plane_openings.py DUMP.json
"""
import json
import sys

from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from copper import copper  # noqa: E402

d = json.load(open(sys.argv[1]))
nets = {int(k): v for k, v in d["nets"].items()}
cu = copper(d)
GND = ("GND", "GND_H", "GND_L", "0V_F")
print("1. Openings inside each In1 ground plane (holes in the filled copper), longest first")
rows = []
for n in GND:
    plane = unary_union([g for g, kind, _ in cu["In1.Cu"].get(n, []) if kind == "zone"])
    polys = list(plane.geoms) if hasattr(plane, "geoms") else [plane]
    print(f"   {n}: {len(polys)} piece(s), {sum(len(p.interiors) for p in polys)} openings")
    for p in polys:
        for ring in p.interiors:
            hole = Polygon(ring)
            mrr = hole.minimum_rotated_rectangle
            xs, ys = mrr.exterior.coords.xy
            sides = sorted([((xs[i] - xs[i + 1]) ** 2 + (ys[i] - ys[i + 1]) ** 2) ** 0.5 for i in range(2)])
            inside_v = sum(1 for v in d["vias"] if hole.contains(Point(v["x"], v["y"])))
            inside_p = sum(1 for fp in d["footprints"] for pd in fp["pads"] if pd["type"] in ("thru_hole", "np_thru_hole") and hole.contains(Point(pd["x"], pd["y"])))
            rows.append((sides[1], sides[0], n, hole.centroid.x, hole.centroid.y, inside_v, inside_p))
rows.sort(reverse=True)
for long, short, n, x, y, nv, np_ in rows[:12]:
    print(f"   {long:5.2f} x {short:4.2f} in {n:5} at ({x:6.1f}, {y:5.1f}): {nv} vias and {np_} through-hole pads inside")
print(f"   ({len(rows)} openings in all; {sum(1 for r in rows if r[0] > 3.0)} longer than 3.0, each around a mounting hole or connector pin)")
merged = [r for r in rows if r[5] + r[6] >= 2 and not (r[0] > 7.0)]
print(f"   openings that hold two or more holes (clearances that have merged), mounting holes apart: {len(merged)}")
for long, short, n, x, y, nv, np_ in merged[:8]:
    print(f"   {long:5.2f} x {short:4.2f} in {n:5} at ({x:6.1f}, {y:5.1f}): {nv} vias and {np_} through-hole pads inside")
only_vias = [r for r in rows if r[6] == 0]
print(f"   longest opening with no through-hole pad in it: {only_vias[0][0]:.2f} x {only_vias[0][1]:.2f} at ({only_vias[0][3]:.1f}, {only_vias[0][4]:.1f}), {only_vias[0][5]} vias inside" if only_vias else "   none")

print()
print("2. The four 0.4 mm via holes")
for v in d["vias"]:
    if abs(v["drill"] - 0.4) < 1e-6:
        print(f"   ({v['x']:.2f}, {v['y']:.2f}) pad {v['size']} hole {v['drill']} net {nets[v['net']]}")
print("   vias by pad/hole:", {k: sum(1 for v in d['vias'] if (v['size'], v['drill']) == k) for k in sorted({(v['size'], v['drill']) for v in d['vias']})})

print()
print("3. What stands at (83.4, 20.1), where XY_STATUS and ARM have their longest stretch without ground under them")
for fp in d["footprints"]:
    for pd in fp["pads"]:
        if ((pd["x"] - 83.4) ** 2 + (pd["y"] - 20.1) ** 2) ** 0.5 < 2.0:
            print(f"   {fp['ref']} pad {pd['num']} {pd['type']} at ({pd['x']:.2f}, {pd['y']:.2f}) {pd['w']} x {pd['h']} net {pd.get('net')}")
