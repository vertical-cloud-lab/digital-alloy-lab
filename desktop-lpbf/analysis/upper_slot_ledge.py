"""The ledge of back wall left over the upper inlet slot (decisions.md item 8, 2026-12-09), checked by hand as a beam.

machining.md's 2026-12-09 re-run found 2.2 mm of metal between the slot's outer step (top z 115.18) and the floor of the lid
O-ring's groove (z 117.35), over the slot's 101 mm. What carries the lid there is the whole section of wall above the slot,
from the inner face (y 95) to the outer face (y 111), less the groove: this script takes that section from the model's
numbers, treats it as a beam fixed at both ends of the slot (the wall is full height past x +/-50.5), and loads it two ways:

  1. the bound: the ledge carries the lid's whole share of 1 bar along that edge (the chamber is pumped to 1 mbar or less
     for its leak check, A2.79) plus the O-ring's reaction;
  2. the likely case: the 16 mm lid bridges the 101 mm (a 30 mm strip of it is about 60 times stiffer than the ledge), so
     the ledge carries the O-ring's reaction and little else.

It is a hand calculation, not FEA. The O-ring's load per length is an estimate (FKM 75A, 3.53 mm cord, 25 % squeeze), not
read off a handbook chart for this run.

Superseded later on 2026-12-09 by the FEA (analysis/fea/fea.py cases 1 and 1b, read back by analysis/fea/ledge_check.py):
with the slot as one window, case 1 put 98.8 MPa at the slot's end (this script's bound, 257 MPa, treats the ledge as a 2D
beam), which failed case 1's Goodman check, so the slot is now cut as three windows with two ribs (UPPER_SLOT ribs) and
the ledge sees 17 MPa. This script still takes the slot's full 101 mm as one span; it ignores the ribs.

Run (from the repo root): python desktop-lpbf/analysis/upper_slot_ledge.py   (prints a table; writes nothing)
"""
from __future__ import annotations

import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cad"))
import lpbf_low as M  # noqa: E402

E = 68_900.0                 # MPa, 6061-T6
SY = 276.0                   # MPa, 6061-T6 yield (minimum)
U, P = M.UPPER_SLOT, M.P
iy, top = P["ch_y"] / 2, P["ch_z"]                      # the back wall's inner face (y 95) and the frame's top (z 120)
oy = iy + P["wall"]                                     # its outer face (y 111)
zc = sum(U["z"]) / 2
exit_top = U["z"][1]                                    # z 114, y iy .. iy + exit_depth
step_top = zc + U["step_h"] / 2                         # z 115.175, y iy + exit_depth .. oy
gy0, gw, gd = iy + 3.0, 4.6, 2.65                       # the lid gland: y 98 .. 102.6, floor z 117.35 (machining.md 2026-12-09)
L = 2 * (U["half"] + U["step_extra"])                   # the span: the step's length (101 mm)


def section():
    """rectangles (y0, y1, z0, z1) of wall above the slot, less the groove"""
    ys = sorted({iy, iy + U["exit_depth"], gy0, gy0 + gw, oy})
    rects = []
    for y0, y1 in zip(ys, ys[1:]):
        ym = (y0 + y1) / 2
        z0 = exit_top if ym < iy + U["exit_depth"] else step_top
        z1 = top - gd if gy0 < ym < gy0 + gw else top
        rects.append((y0, y1, z0, z1))
    A = sum((y1 - y0) * (z1 - z0) for y0, y1, z0, z1 in rects)
    zbar = sum((y1 - y0) * (z1 - z0) * (z0 + z1) / 2 for y0, y1, z0, z1 in rects) / A
    I = sum((y1 - y0) * (z1 - z0) ** 3 / 12 + (y1 - y0) * (z1 - z0) * ((z0 + z1) / 2 - zbar) ** 2 for y0, y1, z0, z1 in rects)
    c = max(max(zbar - z0, z1 - zbar) for _, _, z0, z1 in rects)
    return rects, A, zbar, I, c


def main():
    rects, A, zbar, I, c = section()
    print(f"section over the slot: {len(rects)} rectangles, A {A:.1f} mm2, centroid z {zbar:.2f}, I {I:.1f} mm4, c {c:.2f} mm; span {L:.1f} mm")
    print(f"thinnest: {min(z1 - z0 for *_, z0, z1 in rects):.2f} mm (under the groove, over the step)")
    # the lid's share of 1 bar per mm of edge: the area inside the O-ring over its perimeter
    ax, ay = P["ch_x"] / 2 + 5.15, P["ch_y"] / 2 + 5.15  # the O-ring's mean line, 3.3 + 3.7 / 2 outside the walls
    vac = 0.1 * (2 * ax) * (2 * ay) / (2 * (2 * ax + 2 * ay))         # N/mm at 0.1 MPa
    lid_strip_I = 30.0 * P["lid"] ** 3 / 12
    print(f"1 bar on the lid inside the O-ring: {0.1 * 4 * ax * ay / 1000:.2f} kN, {vac:.1f} N/mm of edge; a 30 mm strip of the lid "
          f"has I {lid_strip_I:.0f} mm4, {lid_strip_I / I:.0f} x the ledge's")
    print("| Case | w (N/mm) | stress at the slot's ends, nominal (MPa) | x 1.7 for the end radius (MPa) | sag at mid-span (mm) |")
    print("|---|---|---|---|---|")
    for name, w in (("bound: 1 bar on the ledge + O-ring 3 N/mm", vac + 3.0), ("the lid bridges, O-ring high (3 N/mm)", 3.0),
                    ("the lid bridges, O-ring low (1.5 N/mm)", 1.5)):
        s = w * L ** 2 / 12 * c / I
        d = w * L ** 4 / (384 * E * I)
        print(f"| {name} | {w:.1f} | {s:.0f} | {1.7 * s:.0f} | {d:.3f} |")
    print(f"6061-T6 yield {SY:.0f} MPa. Squeeze on the 3.53 mm cord: {3.53 - gd:.2f} mm")


if __name__ == "__main__":
    main()
