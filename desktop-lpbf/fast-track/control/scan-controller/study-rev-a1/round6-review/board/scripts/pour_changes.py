"""Where the filled pours of round 6 differ from round 4's (this review's own code).

    python3 pour_changes.py ROUND4_DUMP.json ROUND6_DUMP.json

For each layer and ground net: the area that is copper in one round and not in the other, split into pieces, with
the box that holds all pieces larger than 0.02 mm2. A change away from the gate parts would show here.
"""
import json
import sys

from shapely.ops import unary_union

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from copper import copper  # noqa: E402

a = copper(json.load(open(sys.argv[1])))
b = copper(json.load(open(sys.argv[2])))
print(f"{'layer':7} {'net':6} {'round 4':>9} {'round 6':>9} {'differs':>8}  pieces over 0.02 mm2, and the box that holds them")
allbig = []
for L in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu"):
    for n in ("GND", "GND_H", "GND_L", "0V_F"):
        za = unary_union([g for g, kind, _ in a[L].get(n, []) if kind == "zone"])
        zb = unary_union([g for g, kind, _ in b[L].get(n, []) if kind == "zone"])
        sd = za.symmetric_difference(zb)
        pieces = list(sd.geoms) if hasattr(sd, "geoms") else ([sd] if not sd.is_empty else [])
        big = [p for p in pieces if p.area > 0.02]
        if big:
            u = unary_union(big).bounds
            box = f"x {u[0]:.1f} to {u[2]:.1f}, y {u[1]:.1f} to {u[3]:.1f}"
            allbig += [(L, n, p) for p in big]
        else:
            box = "-"
        print(f"{L:7} {n:6} {za.area:9.2f} {zb.area:9.2f} {sd.area:8.3f}  {len(big):3d}  {box}")
if allbig:
    u = unary_union([p for _, _, p in allbig]).bounds
    print(f"\nall pieces over 0.02 mm2 lie within x {u[0]:.1f} to {u[2]:.1f}, y {u[1]:.1f} to {u[3]:.1f}")
    out = [(L, n, p) for L, n, p in allbig if not (76 <= p.centroid.x <= 112 and 36 <= p.centroid.y <= 86)]
    print(f"pieces whose center is outside the gate area (x 76 to 112, y 36 to 86): {len(out)}")
    for L, n, p in sorted(out, key=lambda t: -t[2].area)[:12]:
        print(f"   {L} {n} {p.area:.3f} mm2 at ({p.centroid.x:.1f}, {p.centroid.y:.1f})")
