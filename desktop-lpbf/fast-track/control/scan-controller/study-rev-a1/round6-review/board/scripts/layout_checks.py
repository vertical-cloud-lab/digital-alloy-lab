"""Power and layout measurements from the board copper (this review's own code).

    python3 layout_checks.py DUMP.json > out/layout_checks.txt

A. track widths and via counts on every supply net            B. the buck converter's two loops
C. the nearest decoupling capacitor to every IC supply pin    D. how much of each signal track has a ground plane
E. copper cover per layer                                        under it on In1.Cu (and breaks in that plane)
"""
import collections
import json
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).parent))
from copper import pad_shape  # noqa: E402

d = json.load(open(sys.argv[1]))
nets = {int(k): v for k, v in d["nets"].items()}
fp = {f["ref"]: f for f in d["footprints"]}
GROUNDS = {"GND", "GND_H", "GND_L", "0V_F", "CHASSIS", "CHASSIS_E"}
SUPPLY = [n for n in nets.values() if n.startswith("+") or n in ("VSYS", "BUCK_SW") or n in GROUNDS]


def pad(ref, num):
    return next(p for p in fp[ref]["pads"] if p["num"] == str(num))


# ---------------------------------------------------------------- A
print("A. SUPPLY NETS: track widths, lengths and vias")
print(f"{'net':12} {'segments':>8} {'length mm':>9} {'min w':>6} {'max w':>6}  widths (mm: total length)   vias (drill: count)")
seg_by_net = collections.defaultdict(list)
for s in d["segments"]:
    seg_by_net[nets[s["net"]]].append(s)
via_by_net = collections.defaultdict(list)
for v in d["vias"]:
    via_by_net[nets[v["net"]]].append(v)
for n in sorted(SUPPLY):
    ss = seg_by_net.get(n, [])
    if not ss and not via_by_net.get(n):
        continue
    bw = collections.defaultdict(float)
    for s in ss:
        bw[s["w"]] += math.hypot(s["x2"] - s["x1"], s["y2"] - s["y1"])
    vc = collections.Counter(v["drill"] for v in via_by_net.get(n, []))
    print(f"{n:12} {len(ss):8d} {sum(bw.values()):9.1f} {min(bw, default=0):6.2f} {max(bw, default=0):6.2f}  "
          + ", ".join(f"{w}: {l:.1f}" for w, l in sorted(bw.items())) + "   " + ", ".join(f"{k}: {c}" for k, c in sorted(vc.items())))

# IPC-2221 external, 10 C rise, 35 um copper: I = 0.048 * dT^0.44 * A^0.725 (A in mil^2)
def ipc(w_mm, t_um=35, dT=10, k=0.048):
    A = (w_mm / 0.0254) * (t_um / 25.4)
    return k * dT ** 0.44 * A ** 0.725
print("\nIPC-2221 current for a 10 C rise, outer 35 um: " + ", ".join(f"{w} mm {ipc(w):.2f} A" for w in (0.2, 0.25, 0.4, 0.6, 0.8)))
print("IPC-2221 inner 17.5 um (k = 0.024): " + ", ".join(f"{w} mm {ipc(w, 17.5, 10, 0.024):.2f} A" for w in (0.2, 0.25, 0.4, 0.6, 0.8)))

# ---------------------------------------------------------------- B
print("\nB. BUCK CONVERTER (U1 LM5164, L1, C3 input, C4/C5 output, C6 boot)")
for ref, num in [("U1", 1), ("U1", 2), ("U1", 5), ("U1", 7), ("U1", 8), ("U1", 9), ("C3", 1), ("C3", 2), ("C2", 1), ("C2", 2), ("C1", 1), ("C1", 2), ("L1", 1), ("L1", 2),
                 ("C4", 1), ("C4", 2), ("C5", 1), ("C5", 2), ("C6", 1), ("C6", 2), ("R1", 1), ("R1", 2), ("R2", 1), ("R2", 2), ("R3", 1), ("R3", 2), ("C7", 1), ("C7", 2), ("C8", 1), ("C8", 2), ("R6", 1), ("R6", 2)]:
    p = pad(ref, num)
    print(f"  {ref}.{num:<2} {p['net']:10} at ({p['x']:.2f}, {p['y']:.2f}) {p['w']}x{p['h']} {p['shape']}")
def dist(a, b):
    pa, pb = pad(*a), pad(*b)
    return math.hypot(pa["x"] - pb["x"], pa["y"] - pb["y"])
print(f"  input loop, pad centers: C3(+24V)->U1.2 {dist(('C3', 1), ('U1', 2)):.2f} mm, C3(GND)->U1.1 {dist(('C3', 2), ('U1', 1)):.2f} mm, C3(GND)->U1.9 {dist(('C3', 2), ('U1', 9)):.2f} mm")
print(f"  switch node: U1.8->L1.1 {dist(('U1', 8), ('L1', 1)):.2f} mm; output: L1.2->C4.1 {dist(('L1', 2), ('C4', 1)):.2f}, L1.2->C5.1 {dist(('L1', 2), ('C5', 1)):.2f} mm")
print(f"  feedback: R1/R2 node to U1.5 {dist(('R2', 1), ('U1', 5)):.2f} mm; C8 to U1.5 {min(dist(('C8', 1), ('U1', 5)), dist(('C8', 2), ('U1', 5))):.2f} mm")
for n in ("BUCK_SW", "BUCK_FB", "BUCK_RR", "BUCK_BST", "BUCK_EN", "BUCK_RON"):
    ss = seg_by_net.get(n, [])
    L = sum(math.hypot(s["x2"] - s["x1"], s["y2"] - s["y1"]) for s in ss)
    area = sum(math.hypot(s["x2"] - s["x1"], s["y2"] - s["y1"]) * s["w"] for s in ss)
    print(f"  {n:9} tracks {L:6.1f} mm on {sorted({s['layer'] for s in ss})}, vias {len(via_by_net.get(n, []))}, track copper {area:.1f} mm2")
print("  +24V vias near C3/U1 and GND vias within 4 mm of U1:")
u1 = fp["U1"]
for v in d["vias"]:
    if math.hypot(v["x"] - u1["x"], v["y"] - u1["y"]) < 6 and nets[v["net"]] in ("+24V", "GND", "+5V", "BUCK_SW"):
        print(f"    via {nets[v['net']]:6} ({v['x']:.2f}, {v['y']:.2f}) drill {v['drill']}")

# ---------------------------------------------------------------- C
print("\nC. DECOUPLING: for every supply pin of every IC, the nearest capacitor between that rail and the IC's ground")
caps = [f for f in d["footprints"] if f["ref"].startswith("C") and not f["dnp"]]
rows = []
for f in d["footprints"]:
    if not f["ref"].startswith(("U", "A", "PS")) or f["dnp"]:
        continue
    padnets = {p["net"] for p in f["pads"]}
    gnds = padnets & GROUNDS
    for p in f["pads"]:
        if not (p["net"].startswith("+") or p["net"] == "VSYS"):
            continue
        best = None
        for c in caps:
            cn = [q["net"] for q in c["pads"]]
            if p["net"] in cn and (set(cn) & gnds):
                q = next(q for q in c["pads"] if q["net"] == p["net"])
                dd = math.hypot(q["x"] - p["x"], q["y"] - p["y"])
                if best is None or dd < best[0]:
                    best = (dd, c["ref"], c["value"])
        rows.append((best[0] if best else 999, f["ref"], f["value"], p["num"], p["net"], best[1] if best else "NONE", best[2] if best else ""))
seen = set()
for r in sorted(rows, reverse=True):
    key = (r[1], r[4])
    if key in seen:
        continue
    seen.add(key)
    print(f"  {r[1]:5} {r[2][:22]:22} pin {r[3]:>3} {r[4]:8} nearest capacitor {r[5]:5} {r[6]:12} {r[0]:6.2f} mm (pad center to pad center)")

# ---------------------------------------------------------------- D
print("\nD. GROUND PLANE UNDER SIGNAL TRACKS (In1.Cu fills)")
plane = {}
for z in d["zones"]:
    for fl in z["fills"]:
        if fl["layer"] == "In1.Cu" and z.get("net_name"):
            plane.setdefault(z["net_name"], []).append(Polygon(fl["pts"]).buffer(0))
plane = {n: unary_union(g) for n, g in plane.items()}
allplane = unary_union(list(plane.values()))
print("  In1.Cu plane area by net: " + ", ".join(f"{n} {g.area:.0f} mm2" for n, g in plane.items()), f"(board {166 * 100} mm2)")
# holes in each plane larger than a via antipad
for n, g in plane.items():
    polys = list(g.geoms) if g.geom_type == "MultiPolygon" else [g]
    holes = sorted(((Polygon(h).area, Polygon(h).bounds) for p in polys for h in p.interiors), reverse=True)
    big = [(round(a, 1), tuple(round(x, 1) for x in b)) for a, b in holes if a > 3.0]
    print(f"  {n}: {len(polys)} piece(s), {len(holes)} openings, openings over 3 mm2: {big[:12]}")
unc = collections.defaultdict(float)
tot = collections.defaultdict(float)
wrong = collections.defaultdict(float)
dom_gnd = {}
for f in d["footprints"]:
    g = {p["net"] for p in f["pads"]} & {"GND", "GND_H", "GND_L", "0V_F"}
    for p in f["pads"]:
        if p["net"] and len(g) == 1:
            dom_gnd.setdefault(p["net"], set()).update(g)
spots = collections.defaultdict(list)
for s in d["segments"]:
    n = nets[s["net"]]
    if n in GROUNDS:
        continue
    ln = LineString([(s["x1"], s["y1"]), (s["x2"], s["y2"])])
    if ln.length == 0:
        continue
    tot[n] += ln.length
    out = ln.difference(allplane)
    if out.length > 1e-6:
        unc[n] += out.length
        spots[n].append((round(out.length, 2), s["layer"], tuple(round(x, 2) for x in out.bounds)))
print("  signal and supply tracks with no In1.Cu plane of any net under part of their length (net: mm of total):")
for n, l in sorted(unc.items(), key=lambda kv: -kv[1]):
    print(f"    {n:14} {l:6.2f} of {tot[n]:6.1f} mm   {sorted(spots[n], reverse=True)[:4]}")

# ---------------------------------------------------------------- E
print("\nE. COPPER COVER PER LAYER (tracks, pads and fills; share of the 166 x 100 mm board)")
from copper import copper  # noqa: E402
cu = copper(d)
board = box(0, 0, 166, 100)
for L in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu"):
    g = unary_union([x[0] for lst in cu[L].values() for x in lst])
    halves = [g.intersection(box(0, 0, 83, 100)).area / 8300, g.intersection(box(83, 0, 166, 100)).area / 8300,
              g.intersection(box(0, 0, 166, 50)).area / 8300, g.intersection(box(0, 50, 166, 100)).area / 8300]
    print(f"  {L:7} {100 * g.intersection(board).area / board.area:5.1f} %   left {100 * halves[0]:.0f} %, right {100 * halves[1]:.0f} %, top {100 * halves[2]:.0f} %, bottom {100 * halves[3]:.0f} %")
