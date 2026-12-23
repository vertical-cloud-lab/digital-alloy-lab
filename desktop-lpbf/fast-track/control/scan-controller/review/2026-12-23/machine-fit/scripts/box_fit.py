"""Board-in-box fit: the released Gerbers' outline and M3 holes (measured) against Hammond's 1590D drawing
(data sheet: https://www.hammfg.com/files/parts/pdf/1590D.pdf, one page). Usage: python -I box_fit.py <gerber dir>
Box frame: x along the length, y across, origin at the box center, front wall (connector side) at -y."""
import math, re, sys
from pathlib import Path

g = Path(sys.argv[1])
# --- measured: outline and arcs from Edge_Cuts (Gerber frame, 1e-6 mm units, FSLAX46Y46)
edge = (g / "scan-controller-Edge_Cuts.gm1").read_text()
pts = [(int(x) / 1e6, int(y) / 1e6) for x, y in re.findall(r"X(-?\d+)Y(-?\d+)D0[12]", edge)]
xs, ys = [p[0] for p in pts], [p[1] for p in pts]
W, H = max(xs) - min(xs), max(ys) - min(ys)
arc = re.search(r"G02\*\s*X(-?\d+)Y(-?\d+)I(-?\d+)J(-?\d+)D01", edge)
# the arc's start point is the point before it
pre = re.findall(r"X(-?\d+)Y(-?\d+)D02\*\s*(?:G75\*\s*)?G02", edge)[0]
sx, sy = int(pre[0]) / 1e6, int(pre[1]) / 1e6
ncx, ncy = sx + int(arc.group(3)) / 1e6, sy + int(arc.group(4)) / 1e6
nr = math.hypot(sx - ncx, sy - ncy)
print(f"outline {W:.2f} x {H:.2f} mm; notch r {nr:.2f} mm centered x {ncx:.2f}, {abs(ncy - min(ys)):.2f} mm outside the edge y={min(ys):.0f} (measured)")
# measured: 3.2 mm plated holes
drl = (g / "scan-controller-PTH.drl").read_text().splitlines()
tools, cur, holes = {}, None, []
for ln in drl:
    m = re.match(r"^T(\d+)C([\d.]+)", ln)
    if m: tools[m.group(1)] = float(m.group(2)); continue
    m = re.match(r"^T(\d+)$", ln)
    if m: cur = m.group(1); continue
    m = re.match(r"^X(-?[\d.]+)Y(-?[\d.]+)$", ln)
    if m and cur and abs(tools.get(cur, 0) - 3.2) < 0.01: holes.append((float(m.group(1)), float(m.group(2))))
print("3.2 mm plated holes (measured, Gerber frame):", holes)

# --- data sheet (Hammond 1590D drawing): inside 111.61 wide at the floor (section A-A), 115.00 at the rim
# (inside box view); 6 lid bosses on 178.00 x 110.00 centers; the two mid bosses leave 100.11 clear;
# inside height 51.00; floor 2.50
IN_W_FLOOR, IN_W_RIM, IN_H, FLOOR = 111.61, 115.00, 51.00, 2.50
BOSS_C = [(sx * 89.0, sy * 55.0) for sx in (-1, 1) for sy in (-1, 1)] + [(0.0, -55.0), (0.0, 55.0)]
BOSS_R = 55.0 - 100.11 / 2          # 4.94 (derived from the data sheet)
# --- estimate: board on M3 x 8 standoffs (README), board top z = FLOOR + 8 + 1.6; connector edge GAP to the wall
z_top = FLOOR + 8.0 + 1.6
half_w = IN_W_FLOOR / 2 + (IN_W_RIM - IN_W_FLOOR) / 2 * (z_top - FLOOR) / IN_H
for GAP in (0.0, 1.0, 2.0):
    y_front = -half_w + GAP                  # connector edge (Gerber y = min)
    to_box = lambda x, y: (x - (min(xs) + W / 2), y_front + (y - min(ys)))
    # boss clearances: board corners/edges vs boss circles (board polygon minus notch)
    worst = []
    for bx, by in BOSS_C:
        # nearest point of the board rectangle to the boss center
        X0, X1 = -W / 2, W / 2
        Y0, Y1 = y_front, y_front + H
        nx, ny = min(max(bx, X0), X1), min(max(by, Y0), Y1)
        d = math.hypot(bx - nx, by - ny) - BOSS_R
        if bx == 0.0 and by < 0:             # the front mid boss sits in the notch
            ncb = to_box(ncx, ncy)
            d = nr - (math.hypot(bx - ncb[0], by - ncb[1]) + BOSS_R)
        worst.append((round(d, 2), (bx, by)))
    back_gap = half_w - (y_front + H)
    print(f"GAP {GAP:.1f} mm (estimate): boss clearances (mm, + = clear) {sorted(worst)[:3]}; back wall gap {back_gap:.2f}")
