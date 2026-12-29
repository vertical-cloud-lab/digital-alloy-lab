"""What does the carrier have on its top layer under each bare test point of a Pico 2 soldered flat?

Pico 2 data sheet, Figure 5: seven test points, 1.5 x 1.5 mm, centers (origin at the module's lower-left corner, USB end up):
(9.5, 49.8), (11.5, 49.8), (10.5, 46.5), (8, 43), (8, 40.5), (8, 38) and (11.5, 30.5). The KiCad library footprint used on
the board was drawn for the first Pico, which has six.

    python3 check_pico_tp.py board.kicad_pcb out.json
"""
import json, math, sys
import numpy as np, pcbnew
from shapely.geometry import box, Point
from shapely import affinity
from geom import Board, mm

B = Board(sys.argv[1]); b = B.b
f = B.fp["A1"]
pads = {}
for p in f.Pads():
    pads.setdefault(p.GetNumber(), []).append(p)
named = {n: [(round(mm(p.GetPosition().x), 3), round(mm(p.GetPosition().y), 3), round(mm(p.GetSize().x), 2), round(mm(p.GetSize().y), 2), p.GetNetname(), p.GetAttribute()) for p in v] for n, v in pads.items() if not n.isdigit() or int(n) > 40}
print("non-edge pads of A1:", json.dumps(named))
# module frame -> board frame from the 40 edge pads: pin 1 is at module (x=1.61 nominal, y=51-1.37-...)...
# use the pin pitch instead: pins 1..20 run down the left edge (x = 0 side), 21..40 up the right edge; pin n center y = 51 - 1.37 - 2.54*(n-1)
src, dst = [], []
for n in range(1, 41):
    cands = [p for p in pads[str(n)] if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD] or pads[str(n)]
    p = cands[0]
    if n <= 20: mx, my = 0.0, 51 - 1.37 - 2.54 * (n - 1)
    else: mx, my = 21.0, 51 - 1.37 - 2.54 * (40 - n)
    src.append((mx, my)); dst.append((mm(p.GetPosition().x), mm(p.GetPosition().y)))
src, dst = np.array(src), np.array(dst)
# similarity fit on y (along the rows) and the row-to-row direction: solve dst = c + R @ (src - s0) allowing an x offset of the pad centers from the module edge
A = np.c_[src, np.ones(len(src))]
Mx, *_ = np.linalg.lstsq(A, dst[:, 0], rcond=None); My, *_ = np.linalg.lstsq(A, dst[:, 1], rcond=None)
# pad centers are inset/outset from the module edge by the same amount on both rows, so rescale the across-module axis to unit length
ex = np.array([Mx[0], My[0]]); ey = np.array([Mx[1], My[1]])
print("axis lengths (across, along):", round(float(np.hypot(*ex)), 4), round(float(np.hypot(*ey)), 4))
center_board = dst.mean(axis=0); center_mod = np.array([10.5, src[:, 1].mean()])
ux, uy = ex / np.hypot(*ex), ey / np.hypot(*ey)
def to_board(x, y):
    d = np.array([x, y]) - center_mod
    return center_board + ux * d[0] + uy * d[1]
TPS = {"near USB a": (9.5, 49.8), "near USB b": (11.5, 49.8), "near USB c": (10.5, 46.5), "column 43": (8, 43), "column 40.5": (8, 40.5), "column 38": (8, 38), "seventh (11.5, 30.5)": (11.5, 30.5)}
out = {}
for name, (x, y) in TPS.items():
    c = to_board(x, y); sq = box(c[0] - 0.75, c[1] - 0.75, c[0] + 0.75, c[1] + 0.75)
    hits = []
    for net, kind, shp in B.copper("F.Cu", with_zones=False):
        d = shp.distance(sq)
        if d < 0.5: hits.append(dict(what=kind, net=net, gap_mm=round(d, 3)))
    for net, shp in B.zones["F.Cu"]:
        if shp.intersects(sq): hits.append(dict(what="pour under solder mask", net=net, gap_mm=0.0))
    for v in B.vias:
        d = v["ring"].distance(sq)
        if d < 0.5: hits.append(dict(what="via (tented)", net=v["net"], gap_mm=round(d, 3), at=[round(v["x"], 2), round(v["y"], 2)]))
    out[name] = dict(board_xy=[round(float(c[0]), 2), round(float(c[1]), 2)], copper_within_0p5mm=hits)
json.dump(out, open(sys.argv[2], "w"), indent=1)
for k, v in out.items(): print(k, v["board_xy"], v["copper_within_0p5mm"])
