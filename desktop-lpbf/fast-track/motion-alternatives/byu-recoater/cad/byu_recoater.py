"""BYU-built recoater for FT-1 (PR 484): a parametric CadQuery model in FT-1's world frame.

Frame (cad/ft_model.py on the base branch): origin at the substrate's top center (the powder plane is z 0), +x the
recoat direction, +y toward the box's back wall, +z up. The module stands where the Zaber X-LSM150B (M1d) stands,
behind the bed, and replaces it, its shield (MK-12) and the carriage brackets of MK-28 (T3) and MK-08 (Ø40). The
hoppers, cords, cord clamps and the vibration motor stay as drawn on the base branch.

The layout, in one cross-section (looking along +x, front to back):
  rail plate (vertical 6061, faces the bed) -> two MGN12 rails on its back face, one above the other -> two MGN12H
  blocks -> carriage plate (vertical) -> nut block with the ball nut -> the ball screw: an SFU1610 (10 mm lead) on a
  BK12 (left) and a 6000 bearing in the right end plate, or the piston's SFU1204 (4 mm lead, BK10 and 608) as the
  fallback (SCREW_OPTION) -> back cover. A bent 304 top cover in two halves leaves a slot for the
  carriage plate, closed by PTFE lips. On top of the carriage plate a mount block carries a magnetic kinematic seat
  (three ball-in-V seats, two pot magnets); each hopper's arm (MK-46 T3, MK-47 Ø40) drops onto it and lets go in a
  crash. The motor (the piston's closed-loop NEMA 17 kit) is outside the left wall: a bellows coupling inside, a 304
  housing through the wall with two FKM shaft seals and two bearings, and a jaw coupling outside.

Why a vertical rail plate: the bed side of the module warms first, and a steel rail on an aluminum plate bows
toward the warm side. On a vertical plate that bow moves the blade in y (along the blade), not in z. The plate also
shields the rails from the powder.

Numbers are labeled where they're set: (catalog) is a typical seller's drawing, to be checked against the parts when
they land; (design) is a choice made here; (base) is read from the base branch's ft_model.py or config.py.

Run (CadQuery 2.8):  python byu_recoater.py  ->  step/*.step (the module at the parks, and each made part)
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass

import cadquery as cq

V = cq.Vector

# ---------------------------------------------------------------- base-branch geometry (base) ----------------
DECK = -52.7            # MK-01's top face
WALL_L_IN, WALL_L_OUT = -229.3, -231.2   # the box's left wall, inner and outer faces (0.075 in. 304)
WALL_B_IN = 195.5       # the back wall's inner face
X0 = 6.25               # the Zaber's travel center in x (RC150 x0); the module keeps it
HX_SOFT = (-69.95, 82.45)   # hopper center hx over the Zaber's 152.4 mm (ftctl: x = position - 69.95)
PARKS = {"t3": (-64.0, 76.5), "d40": (-31.1, 35.5)}   # config.py PARKS (the Ø25 shares the Ø40's)
HOPPER = {"t3": dict(hl=30.0, hw=57.0, hh=95.0, hy=8.5), "d40": dict(hl=20.0, hw=46.0, hh=35.0, hy=0.0)}

# ---------------------------------------------------------------- design numbers (design) --------------------
HX_HARD = (-74.0, 86.5)     # the carriage meets the FKM bumpers here: 4.05 mm past each end of the soft travel
HOME_TRIP, OT_TRIP = -71.0, 83.5   # where the home and over-travel sensors trip (hx)
BP_T = 6.35                 # base plate, 1/4 in. 6061
BASE_TOP = DECK + BP_T
# The kits are sold 300 mm overall, the drawn screw is 280.5 mm (thread 224.5 between the end plates). Measure the
# kit on arrival and set SCREW_EXTRA to its extra thread: the floating bearing then moves right by that much into a
# bearing block (MK-42d) on a longer base plate, and the right end plate just clears the screw. The hard stops stay.
# 26.5 mm is a 300 mm kit with the usual 39 mm BK12 and 10 mm BF12 ends. The space to x 160 is clear (fit check).
SCREW_EXTRA = float(os.environ.get("BYU_SCREW_EXTRA", "0"))
BP_X = (-145.8, 113.5 + SCREW_EXTRA + 10.0 + 2.0 if SCREW_EXTRA else 123.5)   # base plate, x (the deck ends at x 125)
RP_T = 10.0                 # rail plate, 10 mm 416 stainless (the rails' expansion; argon review)
RP_Y0 = 76.5                # its front face (the Ø40's exhaust tube reaches y 74.8, the T3's unions 65.4)
RP_Y1 = RP_Y0 + RP_T
RP_X = (-111.0, 123.5)
RP_TOP = 14.5
RAIL_Z = (-30.0, 0.0)       # rail centers, lower and upper
RAIL_X = (-101.0, 113.5)    # between the end plates: 214.5 mm, cut from a 250 mm rail
EP_T = 10.0                 # end plates
EPL_X = (RAIL_X[0] - EP_T, RAIL_X[0])
EPR_X = (RAIL_X[1], RAIL_X[1] + EP_T)
BUMP = 2.0                  # FKM bumper on each end plate
CP_T = 10.0                 # carriage plate
CP_HALF = 25.0              # half its length in x (= the nut's half length)
CP_TOP = 17.0
COVER_T = 0.8               # bent 304 covers
COVER_Z = RP_TOP            # the covers' underside

MOUNT_Z = (CP_TOP, CP_TOP + 6.0)  # the carriage's top flange (one piece with the carriage plate)
MOUNT_Y = (85.0, 117.0)
MOUNT_HX = 25.0             # its half length in x
KIN_R = 11.0                # the three seats on a circle about (hx, KIN_YC)
KIN_YC = 100.0
BALL_D, PIN_D, PIN_GAP, PIN_L = 6.0, 4.0, 5.0, 10.0   # 440C balls in pairs of hardened pins (Maxwell coupling)

# ---------------------------------------------------------------- purchased parts (catalog) ------------------
RAIL_W, RAIL_H = 12.0, 8.0                    # MGN12 rail
BLK_W, BLK_L, BLK_H, BLK_H1 = 27.0, 45.4, 13.0, 3.0   # MGN12H: width, length with seals, height over the rail's base, gap
# The two screws (catalog: typical sellers' drawings; measure on arrival). nut: body Ø, flange Ø, flange thickness,
# length, bolt circle, flats; bk: the fixed support's length along the axis, width, height, axis height; brg: the
# floating end's bearing; j: the drive journal's Ø; spacer: the plate under the fixed support.
SCREWS = {
    "sfu1610": dict(lead=10.0, d=16.0, nut=dict(d=28.0, flange_d=48.0, flange_t=10.0, length=50.0, bcd=38.0, flats=40.0),
                    bk=dict(name="BK12", L=25.0, B=60.0, H=43.0, h=25.0), brg=dict(name="6000", d=10.0, D=26.0, B=8.0),
                    j=10.0, jb=12.0, spacer=0.0),
    "sfu1204": dict(lead=4.0, d=12.0, nut=dict(d=24.0, flange_d=40.0, flange_t=10.0, length=40.0, bcd=32.0, flats=30.0),
                    bk=dict(name="BK10", L=25.0, B=60.0, H=39.0, h=22.0), brg=dict(name="608", d=8.0, D=22.0, B=7.0),
                    j=8.0, jb=10.0, spacer=3.0),
}
SCREW_OPTION = "sfu1610"


def use_screw(option: str):
    """Set the module-level screw numbers (the CAD reads them as globals)."""
    global SCREW_OPTION, NUT, SCREW_D, BK, BRG, SCREW_Y, SCREW_Z, J_D, JB_D, BACK_Y, BP_Y, SPACER
    SCREW_OPTION = option
    S = SCREWS[option]
    NUT, SCREW_D, BK, BRG, J_D, JB_D, SPACER = S["nut"], S["d"], S["bk"], S["brg"], S["j"], S["jb"], S["spacer"]
    SCREW_Y = RP_Y0 + RP_T + BLK_H + CP_T + NUT["flange_d"] / 2 + 1.0    # the flange clears the carriage plate by 1 mm
    SCREW_Z = DECK + BP_T + SPACER + BK["h"]
    BACK_Y = SCREW_Y + BK["B"] / 2 + 1.0 + COVER_T                     # the back cover's outer face
    BP_Y = (RP_Y0, BACK_Y)


use_screw(SCREW_OPTION)
BELLOWS = dict(d=25.0, L=30.0)                # all-metal bellows coupling, 10 (or 8) to 10 mm (estimate)
JAW = dict(d=25.0, L=30.0)                    # jaw coupling, 5 to 8 mm (outside the box)
MOTOR = dict(sq=42.3, L=48.0, enc=20.0, shaft_d=5.0, shaft_L=24.0, pilot_d=22.0, pilot_t=2.0)   # CL42T kit motor
HOUSING = dict(d=36.0, flange_d=76.0, flange_t=5.0, out=10.0, inn=18.0, nut_d=50.0, nut_t=6.0, hole_d=40.0)
SEAL_SHAFT_D = 10.0
SENSOR = dict(d=8.0, L=40.0)                  # M8 inductive, flush (home and over-travel)
GT2 = dict(d=20.0, w=16.0, belt_w=6.0, pitch_d=19.10, center=56.0)   # 30T pulleys (bores 10 and 5), a 172 mm belt (86 T,
#   McMaster 7947K725; no 176 mm belt is stocked): centers = (172 - 30 x 2) / 2 = 56 mm, set by sliding the motor in y
POT = dict(d=16.0, h=4.5)                     # NdFeB pot magnets, M4 stud (estimate)


@dataclass
class Part:
    name: str
    shape: cq.Shape
    color: str
    pid: str
    kind: str          # "made", "bought", "fastener", "wire"
    moving: bool = False
    material: str = ""


# ---------------------------------------------------------------- helpers -----------------------------------
def box(x0, x1, y0, y1, z0, z1) -> cq.Shape:
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, p, axis, h) -> cq.Shape:
    d = {"x": V(1, 0, 0), "y": V(0, 1, 0), "z": V(0, 0, 1)}[axis] if isinstance(axis, str) else V(*axis)
    return cq.Solid.makeCylinder(r, h, V(*p), d)


def sphere(r, p) -> cq.Shape:
    return cq.Solid.makeSphere(r, V(*p), angleDegrees1=-90, angleDegrees2=90)


def fuse(shapes) -> cq.Shape:
    s = shapes[0]
    for t in shapes[1:]:
        s = s.fuse(t)
    return s.clean()


def comp(shapes) -> cq.Shape:
    return cq.Compound.makeCompound(list(shapes))


def pipe(points, r) -> cq.Shape:
    """A round wire bundle along a polyline: cylinders with spheres at the bends."""
    segs = []
    for a, b in zip(points[:-1], points[1:]):
        va, vb = V(*a), V(*b)
        L = (vb - va).Length
        if L > 1e-6:
            segs.append(cq.Solid.makeCylinder(r, L, va, (vb - va).normalized()))
    for p in points[1:-1]:
        segs.append(sphere(r, p))
    return comp(segs)


def holes_z(shape, pts, d, z_top, depth):
    """Vertical holes of diameter d from z_top down by depth at (x, y) points."""
    for x, y in pts:
        shape = shape.cut(cyl(d / 2, (x, y, z_top - depth), "z", depth + 0.01))
    return shape


def holes_y(shape, pts, d, y0, depth):
    for x, z in pts:
        shape = shape.cut(cyl(d / 2, (x, y0, z), "y", depth))
    return shape


def slots_z(shape, pts, d, z_top, depth, L=2.0):
    """Vertical slots, d wide, with L of straight run along x (so the part can slide in x), at (x, y) points."""
    for x, y in pts:
        z0 = z_top - depth
        for xe in (x - L / 2, x + L / 2):
            shape = shape.cut(cyl(d / 2, (xe, y, z0), "z", depth + 0.01))
        shape = shape.cut(box(x - L / 2, x + L / 2, y - d / 2, y + d / 2, z0, z_top + 0.01))
    return shape


def slots_y(shape, pts, d, y0, depth, L=2.0):
    """Slots through y, d wide, with L of straight run along x, at (x, z) points."""
    for x, z in pts:
        for xe in (x - L / 2, x + L / 2):
            shape = shape.cut(cyl(d / 2, (xe, y0, z), "y", depth))
        shape = shape.cut(box(x - L / 2, x + L / 2, y0, y0 + depth, z - d / 2, z + d / 2))
    return shape


def holes_x(shape, pts, d, x0, depth):
    for y, z in pts:
        shape = shape.cut(cyl(d / 2, (x0, y, z), "x", depth))
    return shape


# ---------------------------------------------------------------- the fixed module ---------------------------
def rail_x_holes():
    """MGN12 rail holes: 25 mm pitch, the first 10 mm in from the left end (design)."""
    n = int((RAIL_X[1] - RAIL_X[0] - 20.0) // 25.0) + 1
    return [RAIL_X[0] + 10.0 + 25.0 * i for i in range(n)]


def base_plate() -> cq.Shape:
    s = box(BP_X[0], BP_X[1], BP_Y[0], BP_Y[1], DECK, BASE_TOP)
    # M5 counterbored holes to the deck (new tapped holes in MK-01): along the front and back edges
    pts = [(x, y) for x in (-130.0, -60.0, 10.0, 70.0, 112.0) for y in (BP_Y[0] + 6.5 + RP_T, BP_Y[1] - 6.0)]
    s = holes_z(s, pts, 5.5, BASE_TOP, BP_T)
    s = holes_z(s, pts, 9.5, BASE_TOP, 3.2)
    # M4 clearance up into the rail plate's bottom edge (its front strip). The 416 plate grows 13.7 um/m/K less than
    # this 6061 plate, so it is held at its left end only (a round hole, beside the BK12) and slides in four x-slots
    # under Belleville washers: its rails then bow sideways, not up and down (argon-review.md section 7, case F2)
    s = holes_z(s, [(-100.0, RP_Y0 + RP_T / 2)], 4.5, BASE_TOP, BP_T)
    s = slots_z(s, [(x, RP_Y0 + RP_T / 2) for x in (-45.0, 10.0, 65.0, 115.0)], 4.5, BASE_TOP, BP_T)
    if SCREW_EXTRA > 0:                       # M4 clearance up into the bearing block MK-42d
        s = holes_z(s, [(EPR_X[0] + SCREW_EXTRA + EP_T / 2, SCREW_Y + dy) for dy in (-14.0, 14.0)], 4.5, BASE_TOP, BP_T)
    return s


def rail_plate() -> cq.Shape:
    s = box(RP_X[0], RP_X[1], RP_Y0, RP_Y1, BASE_TOP, RP_TOP)
    # reference shoulders for the two rails: 1 mm steps below each rail (the rail's lower edge is pushed up against it)
    for zc in RAIL_Z:
        s = s.cut(box(RAIL_X[0], RAIL_X[1], RP_Y1 - 1.0, RP_Y1, zc - RAIL_W / 2, zc + RAIL_W / 2 + 0.01))
    s = holes_y(s, [(x, zc) for x in rail_x_holes() for zc in RAIL_Z], 2.5, RP_Y0, RP_T)          # M3 taps
    s = holes_y(s, [(EPL_X[0] + 5.0, zc) for zc in (-38.0, -15.0, 8.0)], 4.5, RP_Y0, RP_T)
    s = slots_y(s, [(EPR_X[0] + 5.0, zc) for zc in (-38.0, -15.0, 8.0)], 4.5, RP_Y0, RP_T)    # the right end slides
    s = holes_z(s, [(x, RP_Y0 + RP_T / 2) for x in (-100.0, -45.0, 10.0, 65.0, 115.0)], 3.3, BASE_TOP + 10.0, 10.0)
    return s


def end_plate(side: str) -> cq.Shape:
    x0, x1 = EPL_X if side == "left" else EPR_X
    s = box(x0, x1, RP_Y1, BACK_Y - COVER_T, BASE_TOP, COVER_Z)
    if side == "left":
        s = s.cut(cyl(SCREW_D / 2 + 2.0, (x0 - 1, SCREW_Y, SCREW_Z), "x", EP_T + 2))   # screw clearance
    elif SCREW_EXTRA > 0:
        s = s.cut(cyl(SCREW_D / 2 + 2.0, (x0 - 1, SCREW_Y, SCREW_Z), "x", EP_T + 2))   # the screw passes through
    else:
        s = s.cut(cyl(BRG["D"] / 2, (x0 - 1, SCREW_Y, SCREW_Z), "x", EP_T + 2))    # the floating bearing's bore
    s = holes_y(s, [((x0 + x1) / 2, zc) for zc in (-38.0, -15.0, 8.0)], 3.3, RP_Y1, 12.0)   # M4 taps from the rail plate
    return s


def bearing_block() -> cq.Shape:
    """MK-42d: the floating bearing's block when the screw is longer than drawn (SCREW_EXTRA > 0)."""
    x0 = EPR_X[0] + SCREW_EXTRA
    s = box(x0, x0 + EP_T, SCREW_Y - 20.0, SCREW_Y + 20.0, BASE_TOP, SCREW_Z + 18.0)
    s = s.cut(cyl(BRG["D"] / 2, (x0 - 1, SCREW_Y, SCREW_Z), "x", EP_T + 2))
    return holes_z(s, [(x0 + EP_T / 2, SCREW_Y + dy) for dy in (-14.0, 14.0)], 3.3, BASE_TOP + 10.0, 10.0)   # M4 from below


def bumpers() -> list[cq.Shape]:
    yz = (RP_Y1 + BLK_H + 0.5, RP_Y1 + BLK_H + CP_T - 0.5, -25.0, -5.0)
    return [box(EPL_X[1], EPL_X[1] + BUMP, yz[0], yz[1], yz[2], yz[3]),
            box(EPR_X[0] - BUMP, EPR_X[0], yz[0], yz[1], yz[2], yz[3])]


def rails() -> list[cq.Shape]:
    out = []
    for zc in RAIL_Z:
        r = box(RAIL_X[0], RAIL_X[1], RP_Y1, RP_Y1 + RAIL_H, zc - RAIL_W / 2, zc + RAIL_W / 2)
        r = holes_y(r, [(x, zc) for x in rail_x_holes()], 3.5, RP_Y1, RAIL_H)
        out.append(r)
    return out


def bk() -> cq.Shape:
    x1 = EPL_X[0]
    x0 = x1 - BK["L"]
    zb = SCREW_Z - BK["h"]
    s = box(x0, x1, SCREW_Y - BK["B"] / 2, SCREW_Y + BK["B"] / 2, zb, zb + 16.0)
    s = s.fuse(box(x0, x1, SCREW_Y - 16.0, SCREW_Y + 16.0, zb, zb + BK["H"]))
    return s.cut(cyl(JB_D / 2 + 1.0, (x0 - 1, SCREW_Y, SCREW_Z), "x", BK["L"] + 2)).clean()


def bk_spacer() -> cq.Shape:
    x1 = EPL_X[0]
    return box(x1 - BK["L"] - 1.0, x1, SCREW_Y - BK["B"] / 2, SCREW_Y + BK["B"] / 2, BASE_TOP, SCREW_Z - BK["h"])


def screw_x_range():
    """The screw's ends: the Ø8 drive journal's tip (left) and the floating journal's tip (right)."""
    return EPL_X[0] - BK["L"] - 8.0 - 15.0, EPR_X[0] + SCREW_EXTRA + 8.0


def screw() -> cq.Shape:
    xl, xr = screw_x_range()
    thr = cyl(SCREW_D / 2, (EPL_X[0], SCREW_Y, SCREW_Z), "x", EPR_X[0] + SCREW_EXTRA - EPL_X[0])
    jb = cyl(JB_D / 2, (EPL_X[0] - BK["L"] - 8.0, SCREW_Y, SCREW_Z), "x", BK["L"] + 8.0)   # bearing seat + locknut
    jd = cyl(J_D / 2, (xl, SCREW_Y, SCREW_Z), "x", 15.0)                                      # drive journal
    jr = cyl(BRG["d"] / 2, (EPR_X[0] + SCREW_EXTRA, SCREW_Y, SCREW_Z), "x", 8.0)               # floating journal
    return fuse([thr, jb, jd, jr])


def bk_locknut() -> cq.Shape:
    x1 = EPL_X[0] - BK["L"]
    return cyl(JB_D / 2 + 4.0, (x1 - 8.0, SCREW_Y, SCREW_Z), "x", 8.0).cut(cyl(JB_D / 2, (x1 - 9.0, SCREW_Y, SCREW_Z), "x", 10.0))


def bearing() -> cq.Shape:
    x0 = EPR_X[0] + SCREW_EXTRA + 0.5
    r = cyl(BRG["D"] / 2, (x0, SCREW_Y, SCREW_Z), "x", BRG["B"])
    return r.cut(cyl(BRG["d"] / 2, (x0 - 1, SCREW_Y, SCREW_Z), "x", BRG["B"] + 2))


def covers() -> list[tuple[str, cq.Shape]]:
    z0, z1 = COVER_Z, COVER_Z + COVER_T
    cp_y0 = RP_Y1 + BLK_H
    front = box(BP_X[0], RP_X[1], RP_Y0, cp_y0 - 0.7, z0, z1)
    back = box(BP_X[0], RP_X[1], cp_y0 + CP_T + 0.7, BACK_Y, z0, z1)
    back = back.fuse(box(BP_X[0], RP_X[1], BACK_Y - COVER_T, BACK_Y, BASE_TOP, z1))              # back flange
    left = box(BP_X[0], BP_X[0] + COVER_T, RP_Y0, BACK_Y, BASE_TOP, z1)                           # left end
    left = left.cut(cyl(J_D / 2 + 2.0, (BP_X[0] - 1, SCREW_Y, SCREW_Z), "x", 3.0))
    front_l = box(BP_X[0], RP_X[0], RP_Y0, RP_Y0 + COVER_T, BASE_TOP, z1)                         # front, left of the rail plate
    right = box(RP_X[1], RP_X[1] + COVER_T, SCREW_Y - 16.0, SCREW_Y + 16.0, SCREW_Z - 16.0, SCREW_Z + 16.0)  # over the bearing
    if SCREW_EXTRA > 0:                       # a 304 hood over the screw's extension and the bearing block
        x1 = EPR_X[0] + SCREW_EXTRA + EP_T + COVER_T + 0.5
        outer = box(RP_X[1], x1, SCREW_Y - 21.5, SCREW_Y + 21.5, BASE_TOP, SCREW_Z + 19.5)
        inner = box(RP_X[1] - 1.0, x1 - COVER_T, SCREW_Y - 20.7, SCREW_Y + 20.7, BASE_TOP - 1.0, SCREW_Z + 18.7)
        right = outer.cut(inner)
    return [("Top cover, front half (MK-49a)", front), ("Top cover, back half and back wall (MK-49b)", back.clean()),
            ("End cover, left, and front closer (MK-49c)", left.fuse(front_l).clean()),
            ("End cap over the floating bearing, right (MK-49d)", right)]


def lips(hx) -> list[cq.Shape]:
    """PTFE lips (0.25 mm film) over the slot, drawn open where the carriage plate is."""
    z0 = COVER_Z + COVER_T
    cp_y0 = RP_Y1 + BLK_H
    out = []
    for xa, xb in ((BP_X[0] + 2.0, hx - CP_HALF - 2.0), (hx + CP_HALF + 2.0, RP_X[1] - 2.0)):
        if xb - xa > 1.0:
            out.append(box(xa, xb, cp_y0 - 6.0, cp_y0 + CP_T / 2 - 0.1, z0, z0 + 0.25))
            out.append(box(xa, xb, cp_y0 + CP_T / 2 + 0.1, cp_y0 + CP_T + 6.0, z0, z0 + 0.25))
    return out


SENSOR_Z = 6.5                                                         # above the nut block, under the cover
SENSOR_X = {"home": HOME_TRIP - CP_HALF, "over-travel": OT_TRIP + CP_HALF}   # the flags sit at the carriage plate's ends
FLAG_T = 0.8


def sensor_y0():
    return RP_Y1 + BLK_H + CP_T + FLAG_T + 1.0                             # the faces: 1 mm from the 430 flags


def sensors() -> list[tuple[str, cq.Shape]]:
    out = []
    y0 = sensor_y0()
    for nm, x in SENSOR_X.items():
        out.append((f"Inductive sensor, M8 flush, {nm}", cyl(SENSOR["d"] / 2, (x, y0, SENSOR_Z), "y", SENSOR["L"])))
    yb = y0 + SENSOR["L"] - 8.0
    brk = box(EPL_X[1], EPR_X[0], yb, yb + 8.0, SENSOR_Z - 5.0, SENSOR_Z + 5.0)
    for x in SENSOR_X.values():
        brk = brk.cut(cyl(SENSOR["d"] / 2, (x, yb - 1, SENSOR_Z), "y", 10.0))
    out.append(("Sensor holder bar, 304, M8 tapped, slit clamps (MK-44b)", brk))
    return out


def ground_braid_fixed() -> cq.Shape:
    """The braid's fixed lug on the holder bar; its other lug is on the carriage plate's back face (moving_parts)."""
    yb = sensor_y0() + SENSOR["L"] - 8.0
    return box(X0 - 6.0, X0 + 6.0, yb - 1.0, yb, SENSOR_Z - 4.0, SENSOR_Z + 4.0)


# ---------------------------------------------------------------- the moving carriage -------------------------
def blocks(hx) -> list[cq.Shape]:
    out = []
    for zc in RAIL_Z:
        b = box(hx - BLK_L / 2, hx + BLK_L / 2, RP_Y1 + BLK_H1, RP_Y1 + BLK_H, zc - BLK_W / 2, zc + BLK_W / 2)
        b = b.cut(box(hx - BLK_L / 2 - 1, hx + BLK_L / 2 + 1, RP_Y1 - 1, RP_Y1 + RAIL_H + 0.3,
                      zc - RAIL_W / 2 - 0.3, zc + RAIL_W / 2 + 0.3))
        out.append(b)
    return out


def wipers(hx) -> list[cq.Shape]:
    """FKM wipers (1.5 mm) in 304 retainers (1 mm) at both ends of each block, cut to the rail's profile."""
    out = []
    for zc in RAIL_Z:
        for xa in (hx - BLK_L / 2 - 2.5, hx + BLK_L / 2):
            w = box(xa, xa + 2.5, RP_Y1 + 0.5, RP_Y1 + BLK_H - 0.5, zc - BLK_W / 2 + 1, zc + BLK_W / 2 - 1)
            w = w.cut(box(xa - 1, xa + 3.5, RP_Y1 - 1, RP_Y1 + RAIL_H + 0.05, zc - RAIL_W / 2 - 0.05, zc + RAIL_W / 2 + 0.05))
            out.append(w)
    return out


def nut_block(hx) -> cq.Shape:
    """6061 block on the carriage plate's back face; the SFU1204's body in a bore, its flange on the +x face."""
    y0 = RP_Y1 + BLK_H + CP_T
    y1 = SCREW_Y + NUT["d"] / 2 + 5.0
    xb0, xb1 = hx - NUT["length"] / 2, hx + NUT["length"] / 2 - NUT["flange_t"]
    s = box(xb0, xb1, y0, y1, SCREW_Z - NUT["d"] / 2 - 7.0, SCREW_Z + NUT["d"] / 2 + 7.0)
    s = s.cut(cyl(NUT["d"] / 2 + 0.1, (xb0 - 1, SCREW_Y, SCREW_Z), "x", xb1 - xb0 + 2))
    dzh = NUT["d"] / 2 + 2.5
    s = holes_y(s, [(hx + dx, SCREW_Z + dz) for dx in (-12.0, 2.0) for dz in (-dzh, dzh)], 3.3, y0, 8.0)
    ang = [math.radians(a) for a in (45, 135, 225, 315)]                     # 4 screws on the flange's bolt circle
    s = holes_x(s, [(SCREW_Y + NUT["bcd"] / 2 * math.cos(a), SCREW_Z + NUT["bcd"] / 2 * math.sin(a)) for a in ang],
                3.3, xb1 - 10.0, 10.0)
    return s


def carriage_plate(hx) -> cq.Shape:
    """The carriage, one 6061 piece: the vertical plate on the two blocks and its top flange, which carries the
    kinematic seat (three pairs of pins) and the two pot magnets."""
    y0 = RP_Y1 + BLK_H
    z0 = RAIL_Z[0] - BLK_W / 2
    s = box(hx - CP_HALF, hx + CP_HALF, y0, y0 + CP_T, z0, MOUNT_Z[0])
    s = s.fuse(box(hx - MOUNT_HX, hx + MOUNT_HX, MOUNT_Y[0], MOUNT_Y[1], MOUNT_Z[0], MOUNT_Z[1])).clean()
    blk_holes = [(hx + dx, zc + dz) for zc in RAIL_Z for dx in (-10.0, 10.0) for dz in (-10.0, 10.0)]
    s = holes_y(s, blk_holes, 3.4, y0, CP_T)                                                # M3 to the blocks
    dzh = NUT["d"] / 2 + 2.5
    s = holes_y(s, [(hx + dx, SCREW_Z + dz) for dx in (-12.0, 2.0) for dz in (-dzh, dzh)], 4.5, y0, CP_T)  # M4 to the nut block
    z1 = MOUNT_Z[1]
    for xm in (hx - MAG_X, hx + MAG_X):                                     # magnet pockets and M4 stud holes
        s = s.cut(cyl(POT["d"] / 2 + 0.25, (xm, MAG_Y, z1 - 3.5), "z", 3.6))
        s = s.cut(cyl(2.25, (xm, MAG_Y, MOUNT_Z[0] - 0.01), "z", z1 - MOUNT_Z[0] + 0.02))
    for th in (90.0, 210.0, 330.0):                                          # half-depth grooves for the pin pairs
        c, sn = math.cos(math.radians(th)), math.sin(math.radians(th))
        for side in (-1, 1):
            px = hx + KIN_R * c - side * PIN_GAP / 2 * sn
            py = KIN_YC + KIN_R * sn + side * PIN_GAP / 2 * c
            p0 = V(px - PIN_L / 2 * c, py - PIN_L / 2 * sn, z1)
            s = s.cut(cq.Solid.makeCylinder(PIN_D / 2 + 0.01, PIN_L, p0, V(c, sn, 0)))
    return s


def nut(hx) -> cq.Shape:
    x0 = hx - NUT["length"] / 2
    xf = hx + NUT["length"] / 2 - NUT["flange_t"]
    body = cyl(NUT["d"] / 2, (x0, SCREW_Y, SCREW_Z), "x", NUT["length"] - NUT["flange_t"])
    fl = cyl(NUT["flange_d"] / 2, (xf, SCREW_Y, SCREW_Z), "x", NUT["flange_t"])
    f = NUT["flats"] / 2
    fl = fl.cut(box(xf - 1, xf + NUT["flange_t"] + 1, SCREW_Y - 30, SCREW_Y + 30, SCREW_Z + f, SCREW_Z + 30))
    fl = fl.cut(box(xf - 1, xf + NUT["flange_t"] + 1, SCREW_Y - 30, SCREW_Y + 30, SCREW_Z - 30, SCREW_Z - f))
    return body.fuse(fl).cut(cyl(SCREW_D / 2, (x0 - 1, SCREW_Y, SCREW_Z), "x", NUT["length"] + 2)).clean()


def flags(hx) -> cq.Shape:
    """Two 430 tabs (0.8 mm) on the carriage plate's back face, above the nut block: home at its left end, over-travel
    at its right end. The sensors face them across 1 mm."""
    y0 = RP_Y1 + BLK_H + CP_T
    a = box(hx - CP_HALF, hx - CP_HALF + 6.0, y0, y0 + FLAG_T, SENSOR_Z - 4.0, SENSOR_Z + 4.0)
    b = box(hx + CP_HALF - 6.0, hx + CP_HALF, y0, y0 + FLAG_T, SENSOR_Z - 4.0, SENSOR_Z + 4.0)
    lug = box(hx - 6.0, hx + 6.0, y0, y0 + 1.0, SENSOR_Z - 4.0, SENSOR_Z + 4.0)     # the ground braid's moving lug
    return comp([a, b, lug])


MAG_X, MAG_Y = 16.5, 108.0          # pot magnets at (hx +- MAG_X, MAG_Y)


def kin_pins(hx) -> list[cq.Shape]:
    out = []
    z1 = MOUNT_Z[1]
    for th in (90.0, 210.0, 330.0):
        c, sn = math.cos(math.radians(th)), math.sin(math.radians(th))
        for side in (-1, 1):
            px = hx + KIN_R * c - side * PIN_GAP / 2 * sn
            py = KIN_YC + KIN_R * sn + side * PIN_GAP / 2 * c
            p0 = V(px - PIN_L / 2 * c, py - PIN_L / 2 * sn, z1)
            out.append(cq.Solid.makeCylinder(PIN_D / 2, PIN_L, p0, V(c, sn, 0)))
    return out


def ball_center_z():
    return MOUNT_Z[1] + math.sqrt((BALL_D / 2 + PIN_D / 2) ** 2 - (PIN_GAP / 2) ** 2)


FOOT_Z0 = ball_center_z() - 0.3     # the foot's underside: the balls sit 0.3 mm past their equator in it


def kin_balls(hx) -> list[cq.Shape]:
    zc = ball_center_z()
    out = []
    for th in (90.0, 210.0, 330.0):
        c, sn = math.cos(math.radians(th)), math.sin(math.radians(th))
        out.append(sphere(BALL_D / 2, (hx + KIN_R * c, KIN_YC + KIN_R * sn, zc)))
    return out


STRIKER_T, MAG_GAP = 2.0, 0.5


def pot_magnets(hx) -> list[cq.Shape]:
    zt = FOOT_Z0 - STRIKER_T - MAG_GAP                    # the 416 strikers hang 2 mm under the foot
    return [cyl(POT["d"] / 2, (xm, MAG_Y, zt - POT["h"]), "z", POT["h"]) for xm in (hx - MAG_X, hx + MAG_X)]


def magnet_shims(hx) -> list[cq.Shape]:
    """304 shims under each magnet set the gap, and so the release force (bench test T1b)."""
    zt = FOOT_Z0 - STRIKER_T - MAG_GAP - POT["h"]
    z0 = MOUNT_Z[1] - 3.5
    return [cyl(POT["d"] / 2, (xm, MAG_Y, z0), "z", zt - z0) for xm in (hx - MAG_X, hx + MAG_X) if zt - z0 > 0.05]


# ---------------------------------------------------------------- the arms (one per hopper) -------------------
def arm(hx, bed) -> tuple[str, cq.Shape, list[cq.Shape]]:
    """The arm assembly that drops onto the kinematic seat: foot, riser (T3) and arm in one 6061 piece, and two 416
    strikers. Its front end is where the base branch has MK-28's and MK-08's arm (16 x 8, from the hopper's back wall
    at y hy + hw/2), so the hopper, its rivets and the vibration motor's saddle bolt on as drawn there."""
    H = HOPPER[bed]
    arm_z0 = H["hh"] - 8.0
    y_front = H["hy"] + H["hw"] / 2
    foot = box(hx - MOUNT_HX, hx + MOUNT_HX, MOUNT_Y[0], MOUNT_Y[1], FOOT_Z0, arm_z0 + 8.0 if bed == "d40" else FOOT_Z0 + 8.0)
    parts = [foot]
    if bed == "t3":
        parts.append(box(hx - 20.0, hx + 20.0, MOUNT_Y[0], MOUNT_Y[0] + 8.0, FOOT_Z0 + 8.0, arm_z0 + 8.0))     # riser
        parts.append(box(hx - 8.0, hx + 8.0, y_front, MOUNT_Y[0] + 8.0, arm_z0, arm_z0 + 8.0))                  # arm
        parts.append(box(hx - 4.0, hx + 4.0, MOUNT_Y[0] - 22.0, MOUNT_Y[0], arm_z0 - 22.0, arm_z0))           # gusset
        name = "Arm, T3: foot, riser and arm (MK-46)"
    else:
        parts.append(box(hx - 8.0, hx + 8.0, y_front, MOUNT_Y[0], arm_z0, arm_z0 + 8.0))
        name = "Arm, Ø40: foot and arm (MK-47)"
    s = fuse(parts)
    for th in (90.0, 210.0, 330.0):                                         # ball seats (press fit)
        c, sn = math.cos(math.radians(th)), math.sin(math.radians(th))
        s = s.cut(sphere(BALL_D / 2, (hx + KIN_R * c, KIN_YC + KIN_R * sn, ball_center_z())))
    strikers = []
    for xm in (hx - MAG_X, hx + MAG_X):                                      # 416 strikers (S01 offcut), in pockets
        s = s.cut(box(xm - 8.0, xm + 8.0, MAG_Y - 8.0, MAG_Y + 8.0, FOOT_Z0 - 0.01, FOOT_Z0 + 1.0))
        strikers.append(box(xm - 8.0, xm + 8.0, MAG_Y - 8.0, MAG_Y + 8.0, FOOT_Z0 - STRIKER_T, FOOT_Z0 + 1.0))
    return name, s.clean(), strikers


# ---------------------------------------------------------------- the drive outside the left wall --------------
DRIVE = {}


def drive_parts() -> list[Part]:
    """Outside the left wall the side brace's lower pivot (80/20 14014) sits 42 mm out at y 108-156, z -15.5 up, right
    in line with the screw. So the motor sits 56 mm in front of the screw's axis, below the brace, and drives the seal
    shaft through a 1:1 GT2 belt that runs between the wall and the pivot."""
    out = []
    y, z = SCREW_Y, SCREW_Z
    ym = y - GT2["center"]                                  # the motor's axis
    b_right = BP_X[0] - 0.5                                 # the bellows' right end, just outside the left end cover
    b_left = b_right - BELLOWS["L"]
    bel = cyl(BELLOWS["d"] / 2, (b_left, y, z), "x", BELLOWS["L"])
    out.append(Part(f"Bellows coupling, all-metal, {J_D:g} to 10 mm", bel, "steel", "RB10", "bought"))
    hx_in = WALL_L_IN + HOUSING["inn"]
    hx_out = WALL_L_OUT - HOUSING["out"]
    body = cyl(HOUSING["d"] / 2, (hx_out, y, z), "x", hx_in - hx_out)
    fl = cyl(HOUSING["flange_d"] / 2, (WALL_L_OUT - HOUSING["flange_t"], y, z), "x", HOUSING["flange_t"])
    hous = body.fuse(fl).cut(cyl(SEAL_SHAFT_D / 2 + 0.5, (hx_out - 1, y, z), "x", hx_in - hx_out + 2)).clean()
    for dy in (-16.0, 16.0):                                 # M4 taps for the motor plate's standoffs
        for dz in (-22.0, 22.0):
            hous = hous.cut(cyl(1.65, (WALL_L_OUT - HOUSING["flange_t"] - 0.01, y + dy, z + dz), "x", 4.0))
    out.append(Part("Wall seal housing, turned 303: 2 x 6000-2Z 440C, 2 x FKM shaft seals 10x22x7 (MK-48)", hous, "ss",
                    "MK-48", "made", material="303"))
    bn = cyl(HOUSING["nut_d"] / 2, (WALL_L_IN + 0.3, y, z), "x", HOUSING["nut_t"])
    bn = bn.cut(cyl(HOUSING["d"] / 2, (WALL_L_IN, y, z), "x", HOUSING["nut_t"] + 2))
    out.append(Part("Housing backing nut, M36 x 1.5, 303 (MK-48n)", bn, "ss", "MK-48", "made", material="303"))
    oring = cyl(27.0, (WALL_L_OUT - 0.3, y, z), "x", 0.3).cut(cyl(24.0, (WALL_L_OUT - 1, y, z), "x", 2))
    out.append(Part("Face O-ring on the wall, FKM 2-030 (in the flange's groove)", oring, "black", "RB11", "bought"))
    px1 = hx_out - 0.8                                      # the pulleys: from just outside the housing
    px0 = px1 - GT2["w"]
    sx_in = b_left + 12.0                                   # 12 mm into the bellows' left hub
    sh = cyl(SEAL_SHAFT_D / 2, (px0 + 0.5, y, z), "x", sx_in - px0 - 0.5)
    out.append(Part("Seal shaft, Ø10 h6, hardened 420 stainless (MK-48s)", sh, "steel", "MK-48", "made",
                    material="420 stainless, HRC 52"))
    pul = [cyl(GT2["d"] / 2, (px0, yy, z), "x", GT2["w"]) for yy in (y, ym)]
    out.append(Part("GT2 pulleys, 30T, bores 10 and 5 mm (outside the box)", comp(pul), "alu", "RB12", "bought"))
    bx = px0 + 2.0
    r = GT2["pitch_d"] / 2
    belt = comp([box(bx, bx + GT2["belt_w"], ym, y, z + r, z + r + 1.4), box(bx, bx + GT2["belt_w"], ym, y, z - r - 1.4, z - r)])
    out.append(Part("GT2 belt, 6 mm, 172 mm closed loop (outside the box)", belt, "black", "RB12", "bought"))
    mp0 = px0 - 6.0                                          # the motor plate, its inner face on the pulleys' outer side
    mx1 = mp0                                                # the motor's face against the plate's outer face
    mot = box(mx1 - MOTOR["L"], mx1, ym - MOTOR["sq"] / 2, ym + MOTOR["sq"] / 2, z - MOTOR["sq"] / 2, z + MOTOR["sq"] / 2)
    enc = box(mx1 - MOTOR["L"] - MOTOR["enc"], mx1 - MOTOR["L"], ym - 19.0, ym + 19.0, z - 19.0, z + 19.0)
    shaft = cyl(MOTOR["shaft_d"] / 2, (mx1, ym, z), "x", MOTOR["shaft_L"])
    out.append(Part("Closed-loop NEMA 17 (a second 1-CL42T-S05-V41 kit), outside the box", comp([mot, enc, shaft]), "black",
                    "RB15", "bought"))
    mp = box(mp0, mp0 + 6.0, ym - 26.0, y + 20.5, z - 28.0, z + 28.0)      # stops short of the back post (y 155.8)
    # the motor slides +-2.5 mm in y to tension the belt: its pilot and its four M3 screws all sit in y-slots
    # (a round pilot hole would lock it in place)
    rp = MOTOR["pilot_d"] / 2 + 0.2
    mp = mp.cut(fuse([cyl(rp, (mp0 - 1, ym + dy, z), "x", 8.0) for dy in (-2.5, 2.5)]
                     + [box(mp0 - 1, mp0 + 7, ym - 2.5, ym + 2.5, z - rp, z + rp)]))
    for dy in (-15.5, 15.5):
        for dz in (-15.5, 15.5):
            mp = mp.cut(box(mp0 - 1, mp0 + 7, ym + dy - 4.2, ym + dy + 4.2, z + dz - 1.7, z + dz + 1.7))
    stand = [cyl(3.0, (mp0 + 6.0, y + dy, z + dz), "x", WALL_L_OUT - HOUSING["flange_t"] - mp0 - 6.0)
             for dy in (-16.0, 16.0) for dz in (-22.0, 22.0)]
    out.append(Part("Motor plate and 4 standoffs, 6061 (outside the box) (MK-48m)", fuse([mp] + stand), "alu", "MK-48",
                    "made", material="6061"))
    DRIVE.update(bellows=(b_left, b_right), shaft=(px0 + 0.5, sx_in), pulleys=(px0, px1), motor_face=mx1,
                 motor_axis=(ym, z), housing=(hx_out, hx_in))
    return out


# ---------------------------------------------------------------- the wires, re-routed -------------------------
def wire_routes(bed) -> list[Part]:
    """The well-block heater and TC leads (H1, H3 and MON6's block TC) as one Ø12 bundle, re-routed: from y 25 (where
    the base branch's bundle runs at x -101, z -12) out to x -134, left of the exhaust union, up over the module's
    left end at z 24 (the carriage's sweep ends at x -94) and down behind the back cover to the M20 gland (x -95,
    z -10). The base branch's bundle is cut at y 25 in the fit check. The leads' lengths change by about 90 mm."""
    pts = [(-101.0, 25.0, -12.0), (-122.0, 34.0, 6.0), (-134.0, 40.0, 24.0), (-134.0, 172.0, 24.0),
           (-118.0, 180.0, 2.0), (-95.0, 186.0, -10.0), (-95.0, 197.0, -10.0)]
    return [Part("Well-block leads, re-routed over the module's left end (H1, H3, MON6), Ø12 bundle", pipe(pts, 6.0),
                 "cable", "H3", "wire")]


def purge_branch() -> list[Part]:
    """Argon review: tee 1.5 L/min off the purge line into the covered module, so its pocket purges with the box. A
    1/8 in. 316 line from a new bulkhead in the left wall to a port in the left end cover, under the exhaust line."""
    pts = [(BP_X[0], 160.0, -35.0), (-170.0, 168.0, -38.0), (-205.0, 175.0, -40.0), (WALL_L_IN, 175.0, -40.0)]
    tube = pipe(pts, 3.175 / 2)
    bh = cyl(6.0, (WALL_L_IN, 175.0, -40.0), "x", 10.0).fuse(cyl(6.0, (WALL_L_OUT - 12.0, 175.0, -40.0), "x", 12.0))
    return [Part("Purge branch into the module, 1/8 in. 316 tube (G9t)", tube, "ss", "G9t", "wire"),
            Part("Purge branch bulkhead, 1/8 in., left wall (G9t)", bh, "ss", "G9t", "bought")]


def vib_cable(hx, bed) -> Part:
    """The vibration motor's cable: back along the arm, down behind the riser (T3), over the foot and the back cover
    in a loose loop, and out where the base branch's leaves the box (x -123, z 40)."""
    if bed == "t3":
        pts = [(hx + 4.0, 76.0, 100.0), (hx + 4.0, 97.0, 96.0), (hx + 4.0, 97.0, 46.0), (hx + 4.0, 104.0, 42.0)]
    else:
        pts = [(hx + 4.0, 62.0, 46.0), (hx + 4.0, 80.0, 44.0), (hx + 4.0, 104.0, 42.0)]
    pts += [(hx + 4.0, 125.0, 40.0), ((hx - 123.0) / 2, 160.0, 40.0), (-123.0, 182.0, 40.0), (-123.0, 197.0, 40.0)]
    return Part("Vibration motor cable, re-routed (M3)", pipe(pts, 2.0), "cable", "M3", "wire", moving=True)


# ---------------------------------------------------------------- assembly -----------------------------------
def fixed_parts() -> list[Part]:
    out = [Part("Base plate, 1/4 in. 6061 (MK-40)", base_plate(), "alu", "MK-40", "made", material="6061"),
           Part("Rail plate, 10 mm 416 stainless (MK-41)", rail_plate(), "ss", "MK-41", "made", material="416"),
           Part("End plate, left (MK-42a)", end_plate("left"), "alu", "MK-42", "made", material="6061"),
           Part("End plate, right, with the floating bearing's bore (MK-42b)", end_plate("right"), "alu", "MK-42", "made",
                material="6061"),
           Part(f"{BK['name']} fixed support (angular-contact pair)", bk(), "steel", "RB03", "bought"),
           Part(f"{BK['name']} locknut", bk_locknut(), "steel", "RB03", "bought"),
           Part(f"{BRG['name']}-2Z bearing, 440C, floating end", bearing(), "steel", "RB04", "bought"),
           Part(f"Ball screw {SCREW_OPTION.upper()}, C7, ends machined for {BK['name']}", screw(), "steel", "RB02", "bought")]
    if SPACER > 0:
        out.append(Part(f"{BK['name']} spacer, 6061 (MK-42c)", bk_spacer(), "alu", "MK-42", "made", material="6061"))
    if SCREW_EXTRA > 0:
        out[3] = Part("End plate, right, the screw passing through (MK-42b)", end_plate("right"), "alu", "MK-42", "made",
                      material="6061")
        out.append(Part("Floating bearing block, 6061 (MK-42d)", bearing_block(), "alu", "MK-42", "made",
                        material="6061"))
    for i, r in enumerate(rails()):
        out.append(Part(f"MGN12 rail, 214.5 mm ({'lower' if i == 0 else 'upper'})", r, "steel", "RB01", "bought"))
    for b in bumpers():
        out.append(Part("FKM bumper, 2 mm", b, "black", "RB13", "bought"))
    for nm, s in covers():
        out.append(Part(nm, s, "ss", "MK-49", "made", material="304"))
    for nm, s in sensors():
        out.append(Part(nm, s, "steel" if "bracket" not in nm else "ss",
                        "RB09" if "bracket" not in nm else "MK-44", "bought" if "bracket" not in nm else "made"))
    out.append(Part("Ground braid's fixed end on the base plate (S17)", ground_braid_fixed(), "copper", "RB14", "bought"))
    out += drive_parts()
    return out


def moving_parts(hx, bed) -> list[Part]:
    out = []
    for i, b in enumerate(blocks(hx)):
        out.append(Part(f"MGN12H block ({'lower' if i == 0 else 'upper'}), PFPE-greased", b, "steel", "RB01", "bought",
                        True))
    for w in wipers(hx):
        out.append(Part("FKM wiper in a 304 retainer (MK-44w)", w, "black", "MK-44", "made", True, "FKM + 304"))
    out.append(Part("Carriage: plate and top flange with the kinematic seat, 6061 (MK-43)", carriage_plate(hx), "alu",
                    "MK-43", "made", True, "6061"))
    out.append(Part("Nut block, 6061 (MK-44)", nut_block(hx), "alu", "MK-44", "made", True, "6061"))
    out.append(Part(f"{SCREW_OPTION.upper()} ball nut", nut(hx), "steel", "RB02", "bought", True))
    out.append(Part("Sensor flags and the ground braid's lug, 430 stainless (MK-44f)", flags(hx), "ss", "MK-44", "made",
                    True, "430"))
    for p in kin_pins(hx):
        out.append(Part("Seat pin, Ø4 x 10 hardened dowel (6)", p, "steel", "RB06", "bought", True))
    for m in pot_magnets(hx):
        out.append(Part("Pot magnet, NdFeB in a nickel-plated cup, Ø16, M4 stud (2)", m, "steel", "RB07", "bought", True))
    for s in magnet_shims(hx):
        out.append(Part("Magnet shim, 304", s, "ss", "MK-43", "made", True, "304"))
    for b in kin_balls(hx):
        out.append(Part("Ball, 440C Ø6 (3)", b, "steel", "RB05", "bought", True))
    name, s, strikers = arm(hx, bed)
    pid = "MK-46" if bed == "t3" else "MK-47"
    out.append(Part(name, s, "alu", pid, "made", True, "6061"))
    for st in strikers:
        out.append(Part(f"Striker plate, 416 stainless ({pid})", st, "ss", pid, "made", True, "416"))
    out += lips_parts(hx)
    return out


def lips_parts(hx) -> list[Part]:
    return [Part("PTFE lip, 0.25 mm film over the slot", s, "white", "RB08", "bought") for s in lips(hx)]


def module(hx, bed) -> list[Part]:
    return fixed_parts() + purge_branch() + moving_parts(hx, bed) + wire_routes(bed) + [vib_cable(hx, bed)]


if __name__ == "__main__":
    import pathlib
    out = pathlib.Path(__file__).resolve().parent / "step"
    out.mkdir(exist_ok=True)
    colors = {"alu": (0.75, 0.77, 0.80), "steel": (0.45, 0.47, 0.50), "ss": (0.62, 0.64, 0.66), "black": (0.12, 0.12, 0.12),
              "white": (0.95, 0.95, 0.95), "copper": (0.80, 0.50, 0.30), "cable": (0.15, 0.15, 0.15)}
    for bed in ("t3", "d40"):
        hx = PARKS[bed][0]
        asm = cq.Assembly(name=f"byu_recoater_{bed}")
        for i, p in enumerate(module(hx, bed)):
            asm.add(p.shape, name=f"{i:03d}_{p.pid}", color=cq.Color(*colors.get(p.color, (0.7, 0.7, 0.7))))
        asm.export(str(out / f"byu-recoater_{bed}_left-park.step"))
        print("wrote", out / f"byu-recoater_{bed}_left-park.step")
