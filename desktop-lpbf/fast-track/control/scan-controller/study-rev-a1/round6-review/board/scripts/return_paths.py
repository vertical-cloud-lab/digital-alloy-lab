"""Return paths and side-by-side runs of the fast nets (this review's own code).

    python3 return_paths.py DUMP.json

The stack assumed is JLCPCB's JLC04161H-7628 (the order form names it): F.Cu / 0.21 prepreg / In1.Cu / 1.065 core /
In2.Cu / 0.21 prepreg / B.Cu. All four layers carry a ground pour of each domain. So a top-layer track returns in
In1, 0.21 under it; an In2 track returns in the bottom pour 0.21 away where that is whole, and in In1 through the
core otherwise; a bottom track returns in In2's pour or, failing that, In1.

Part 1: for each fast net and layer, the length with ground of any domain on the nearest layer, on In1, and the
longest stretch with ground on neither.
Part 2: every pair of fast nets that run side by side on one layer closer than 0.5 mm edge to edge: the length of
the run and the smallest gap.
"""
import json
import sys

from shapely.geometry import LineString
from shapely.ops import unary_union

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from copper import copper  # noqa: E402

d = json.load(open(sys.argv[1]))
nets = {int(k): v for k, v in d["nets"].items()}
GND = {"GND", "GND_H", "GND_L", "0V_F"}
cu = copper(d)
plane = {L: unary_union([g for n, items in cu[L].items() if n in GND for g, kind, _ in items if kind == "zone"])
         for L in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu")}
NEAR = {"F.Cu": "In1.Cu", "In2.Cu": "B.Cu", "B.Cu": "In2.Cu"}
FAST = ["XY_CLK", "XY_SYNC", "XY_X", "XY_Y", "XY_Z", "XY_STATUS", "H_CLK", "H_SYNC", "H_X", "H_Y", "H_STATUS",
        "CLK_P", "CLK_N", "SYNC_P", "SYNC_N", "X_P", "X_N", "Y_P", "Y_N", "ST_P", "ST_N",
        "DAC_SCLK", "DAC_MOSI", "DAC_CS", "L_SCLK", "L_MOSI", "L_CS",
        "GATE_REQ", "GATE_DRV", "GATE_FINAL", "GATE_IN", "GATE_ISO_OUT", "GATE_L", "GATE_DRV_L", "GATE_OUT", "NARM", "ARM",
        "BUCK_SW", "WD_HB"]
known = set(nets.values())
missing = [n for n in FAST if n not in known]
print("fast nets not on the board by that name:", missing or "none")
print()
print("Part 1. Ground under each fast net's tracks")
print(f"{'net':13} {'layer':7} {'length':>7}  {'nearest layer':>24}  {'In1':>14}  longest stretch with ground on neither (and where)")
tot = {}
lines = {}
for net in FAST:
    for L in ("F.Cu", "In2.Cu", "B.Cu"):
        segs = [(LineString([(s["x1"], s["y1"]), (s["x2"], s["y2"])]), s["w"]) for s in d["segments"] if nets[s["net"]] == net and s["layer"] == L]
        if not segs:
            continue
        lines[(net, L)] = segs
        line = unary_union([g for g, _ in segs])
        length = line.length
        near = line.intersection(plane[NEAR[L]]).length
        on1 = line.intersection(plane["In1.Cu"]).length
        bare = line.difference(plane[NEAR[L]]).difference(plane["In1.Cu"])
        pieces = list(bare.geoms) if hasattr(bare, "geoms") else ([bare] if not bare.is_empty else [])
        worst = max(pieces, key=lambda p: p.length, default=None)
        where = f"{worst.length:5.2f} at ({worst.centroid.x:.1f}, {worst.centroid.y:.1f})" if worst is not None else " 0.00"
        print(f"{net:13} {L:7} {length:7.1f}  {NEAR[L]:7} {near:7.1f} ({100 * near / length:3.0f} %)  {on1:7.1f} ({100 * on1 / length:3.0f} %)  {where}")
        t = tot.setdefault(L, [0.0, 0.0, 0.0, 0.0])
        t[0] += length
        t[1] += near
        t[2] += on1
        t[3] = max(t[3], worst.length if worst is not None else 0.0)
print()
for L, (a, b, c, w) in tot.items():
    print(f"all fast nets on {L}: {a:.0f} mm; ground on {NEAR[L]} for {100 * b / a:.0f} %; ground on In1 for {100 * c / a:.0f} %; longest stretch with neither {w:.2f}")

print()
print("Part 2. Fast nets side by side on one layer, closer than 0.5 edge to edge")
print(f"{'layer':7} {'net':13} {'beside':13} {'run closer than 0.5':>20} {'closer than 0.25':>17} {'smallest gap':>13}")
rows = []
keys = sorted(lines)
for i, (na, La) in enumerate(keys):
    for nb, Lb in keys[i + 1:]:
        if La != Lb or na == nb:
            continue
        A = unary_union([g for g, _ in lines[(na, La)]])
        wa = max(w for _, w in lines[(na, La)])
        Bcu = unary_union([g.buffer(w / 2) for g, w in lines[(nb, Lb)]])
        if A.distance(Bcu) - wa / 2 >= 0.5:
            continue
        run50 = A.intersection(Bcu.buffer(0.5 + wa / 2)).length
        run25 = A.intersection(Bcu.buffer(0.25 + wa / 2)).length
        gap = A.distance(Bcu) - wa / 2
        rows.append((run50, La, na, nb, run25, gap))
for run50, La, na, nb, run25, gap in sorted(rows, reverse=True):
    if run50 >= 5:
        print(f"{La:7} {na:13} {nb:13} {run50:20.1f} {run25:17.1f} {gap:13.3f}")
print(f"({sum(1 for r in rows if r[0] < 5)} more pairs run side by side for under 5 mm)")

print()
print("Part 3. What stands beside the gate nets (the copper round 6 rerouted): every other net's tracks, pads and vias")
print("closer than 0.5 to the gate net's own tracks, pads and vias, pours left out. Run: length of the gate net's")
print("track that lies within 0.5 of the other net.")
print(f"{'layer':7} {'net':13} {'beside':13} {'smallest gap':>13} {'track run closer than 0.5':>26}")
GATE = [n for n in ("GATE_FINAL", "GATE_IN", "GATE_ISO_OUT", "GATE_L", "GATE_DRV_L", "GATE_OUT", "NARM") if n in known]
for net in GATE:
    for L in ("F.Cu", "In2.Cu", "B.Cu"):
        own = [g for g, kind, _ in cu[L].get(net, []) if kind != "zone"]
        if not own:
            continue
        Acu = unary_union(own)
        A = unary_union([g for g, _ in lines[(net, L)]]) if (net, L) in lines else None
        wa = max(w for _, w in lines[(net, L)]) if (net, L) in lines else 0.0
        out = []
        for other, items in cu[L].items():
            if other == net or not other:
                continue
            gs = [g for g, kind, _ in items if kind != "zone"]
            if not gs:
                continue
            B = unary_union(gs)
            gap = Acu.distance(B)
            if gap < 0.5:
                run = A.intersection(B.buffer(0.5 + wa / 2)).length if A is not None else 0.0
                out.append((gap, other, run))
        for gap, other, run in sorted(out):
            print(f"{L:7} {net:13} {other:13} {gap:13.3f} {run:26.1f}")
