"""Two checks from the board file (this review's own code):
1. what bare metal of the carrier board lies under the Pico 2 module (its underside has bare test pads);
2. the resistance of each supply path from its source pin to each load pin, solved on the track and via network.

    python3 under_parts_and_drops.py DUMP.json
"""
import collections
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point, box

sys.path.insert(0, str(Path(__file__).parent))
from copper import pad_shape  # noqa: E402

d = json.load(open(sys.argv[1]))
nets = {int(k): v for k, v in d["nets"].items()}
fp = {f["ref"]: f for f in d["footprints"]}

print("1. BARE METAL UNDER THE PICO 2 (module body 51 x 21 mm; anything with a mask opening that is not one of its own pads)")
a1 = fp["A1"]
xs = [p["x"] for p in a1["pads"] if p["num"].isdigit()]
ys = [p["y"] for p in a1["pads"] if p["num"].isdigit()]
body = box(a1["x"] - 25.5, a1["y"] - 10.5, a1["x"] + 25.5, a1["y"] + 10.5)
print(f"   A1 at ({a1['x']}, {a1['y']}), pads span x {min(xs):.2f}..{max(xs):.2f}, y {min(ys):.2f}..{max(ys):.2f}; body box {tuple(round(v, 2) for v in body.bounds)}")
inner = box(a1["x"] - 25.5, a1["y"] - 8.0, a1["x"] + 25.5, a1["y"] + 8.0)  # inside the two rows of edge pads
hits = []
for f in d["footprints"]:
    if f["ref"] == "A1":
        continue
    for p in f["pads"]:
        if any(L in ("F.Mask", "*.Mask") for L in p["layers"]) and pad_shape(p).intersects(body):
            hits.append((f["ref"], p["num"], p["net"], round(p["x"], 2), round(p["y"], 2), "fitted" if not f["dnp"] else "not fitted"))
print("   pads of other parts with a mask opening inside the body box:", hits or "none")
vias_under = [(round(v["x"], 2), round(v["y"], 2), nets[v["net"]]) for v in d["vias"] if body.contains(Point(v["x"], v["y"]))]
print(f"   vias under the module: {len(vias_under)} (all vias on this board are covered by mask; none has a mask opening of its own)")
print("   A1's own pads without a number or with TP names:", sorted({(p["num"], p["net"], tuple(p["layers"])) for p in a1["pads"] if not p["num"].isdigit()}))
tp = [(p["num"], round(p["x"] - a1["x"], 2), round(p["y"] - a1["y"], 2)) for p in a1["pads"] if p["num"].startswith("TP")]
print("   TP pads of the footprint relative to A1's center:", tp)
print("   texts or silkscreen under the module do not matter; tracks under it on F.Cu:", sum(1 for s in d["segments"] if s["layer"] == "F.Cu" and inner.contains(Point((s["x1"] + s["x2"]) / 2, (s["y1"] + s["y2"]) / 2))))

print("\n2. SUPPLY PATH RESISTANCE (tracks: 35 um outer, 17.5 um inner copper, 1.72e-8 ohm m; a via: 0.3 mm hole, 18 um plating, 1.6 mm long = about 1.6 mohm)")
RHO = 1.72e-8
TH = {"F.Cu": 35e-6, "B.Cu": 35e-6, "In1.Cu": 17.5e-6, "In2.Cu": 17.5e-6}


def solve(net, src, loads):
    """Resistance from src (ref, pad) to each load (ref, pad) through tracks and vias of the net only (no pours)."""
    nid = next(k for k, v in nets.items() if v == net)
    nodes = {}

    def node(layer, x, y):
        return nodes.setdefault((layer, round(x, 3), round(y, 3)), len(nodes))
    edges = []
    for s in d["segments"]:
        if s["net"] != nid:
            continue
        L = math.hypot(s["x2"] - s["x1"], s["y2"] - s["y1"])
        if L == 0:
            continue
        r = RHO * (L * 1e-3) / (s["w"] * 1e-3 * TH[s["layer"]])
        edges.append((node(s["layer"], s["x1"], s["y1"]), node(s["layer"], s["x2"], s["y2"]), r))
    # vias join the layers at one point
    for v in d["vias"]:
        if v["net"] != nid:
            continue
        ls = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]
        prev = None
        for L in ls:
            n = node(L, v["x"], v["y"])
            if prev is not None:
                edges.append((prev, n, 0.0016 / 3))
            prev = n
    # pads: join every node inside the pad's copper (its layers) with a tiny resistance to a pad node
    padnode = {}
    keys = list(nodes.items())
    for f in d["footprints"]:
        for p in f["pads"]:
            if p["net"] != net:
                continue
            g = pad_shape(p).buffer(0.02)
            pn = len(nodes) + len(padnode)
            padnode[(f["ref"], p["num"])] = pn
            layers = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"] if "*.Cu" in p["layers"] else [L for L in p["layers"] if L.endswith(".Cu")]
            for (L, x, y), n in keys:
                if L in layers and g.contains(Point(x, y)):
                    edges.append((pn, n, 1e-5))
    # T-junctions: a segment end that lies on another segment's body (not at its ends)
    segs = [s for s in d["segments"] if s["net"] == nid]
    for (L, x, y), n in keys:
        for s in segs:
            if s["layer"] != L:
                continue
            x1, y1, x2, y2 = s["x1"], s["y1"], s["x2"], s["y2"]
            dx, dy = x2 - x1, y2 - y1
            LL = dx * dx + dy * dy
            if LL == 0:
                continue
            t = ((x - x1) * dx + (y - y1) * dy) / LL
            if 0.02 < t < 0.98 and math.hypot(x - (x1 + t * dx), y - (y1 + t * dy)) < 0.02:
                # split: connect n to both ends in proportion
                Ls = math.sqrt(LL)
                r = RHO * 1e-3 / (s["w"] * 1e-3 * TH[L])
                edges.append((n, node(L, x1, y1), r * t * Ls))
                edges.append((n, node(L, x2, y2), r * (1 - t) * Ls))
    N = len(nodes) + len(padnode)
    G = np.zeros((N, N))
    for a, b, r in edges:
        g = 1.0 / max(r, 1e-7)
        G[a, a] += g; G[b, b] += g; G[a, b] -= g; G[b, a] -= g
    s = padnode[src]
    out = {}
    keep = [i for i in range(N) if i != s]
    idx = {n: i for i, n in enumerate(keep)}
    Gr = G[np.ix_(keep, keep)] + np.eye(len(keep)) * 1e-9
    for ld in loads:
        if ld not in padnode:
            out[ld] = None
            continue
        I = np.zeros(len(keep)); I[idx[padnode[ld]]] = 1.0
        try:
            V = np.linalg.solve(Gr, I)
            out[ld] = float(V[idx[padnode[ld]]])
        except np.linalg.LinAlgError:
            out[ld] = None
    return out


CASES = [
    ("+24V_IN", ("J1", "1"), [("F1", "1")], 0.5),
    ("+24V", ("D1", "1"), [("U1", "2"), ("C3", "1"), ("C1", "1"), ("C2", "1")], 0.5),
    ("+5V", ("L1", "2"), [("PS1", "2"), ("PS2", "2"), ("D3", "2"), ("C4", "1"), ("R1", "1"), ("R7", "1")], 0.3),
    ("VSYS", ("D3", "1"), [("A1", "39"), ("C10", "1")], 0.2),
    ("+3V3", ("A1", "36"), [("U20", "2"), ("U23", "1"), ("U31", "1"), ("U32", "1"), ("U10", "8"), ("U57", "5"), ("R66", "1")], 0.1),
    ("+5V_H", ("PS1", "4"), [("U30", "3"), ("C19", "1")], 0.2),
    ("+3V3_H", ("U30", "2"), [("U33", "8"), ("U34", "8"), ("U35", "8"), ("U36", "8"), ("U38", "8"), ("U31", "16"), ("U32", "8"), ("C20", "1")], 0.2),
    ("+12V_L", ("PS2", "4"), [("U20", "8"), ("U27", "1"), ("U26", "7"), ("U22", "3"), ("C34", "1")], 0.1),
    ("+5V_L", ("U22", "1"), [("U23", "16"), ("U24", "1"), ("U25", "1"), ("U21", "8")], 0.05),
]
for net, src, loads, amps in CASES:
    r = solve(net, src, loads)
    print(f"   {net:8} from {src[0]}.{src[1]}: " + "; ".join(f"{a}.{b} " + (f"{1000 * v:.0f} mohm ({1000 * v * amps:.0f} mV at {amps} A)" if v is not None and v < 1e3 else "NOT REACHED BY TRACKS (pour or plane?)") for (a, b), v in r.items()))
