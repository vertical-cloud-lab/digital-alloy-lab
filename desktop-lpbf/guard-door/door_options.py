"""Guard-door options on the real layout: where each kind of door goes when it opens, and what it runs into.

Answers a comment on the CB 154 installation animation (byu-vcl issue 444, YouTube OL2TOwaDejM at 1:00): "either we'd have
long rails sticking out past the enclosure ... or we'd have to manually attach and reattach them every time. Could we do a
hinge instead of rail?"

Everything is in the machine frame of cad/lpbf_low.py (mm; x toward the gas module, -y toward the aisle, z up, the chamber
floor's top at z = 0). The guard, door, rail, lock, E-stops, rack and gas module are read off the built model; the two
places the machine stands are:

  * CB 154 (byu-vcl lpbf-videos/lpbfvid/stage.py): the modules stand on a 2700 x 940 mm bench, front edge 275 mm in front
    of the guard (y = -540), the printer turned so its gas module is toward the west wall (x = +1600); the MiR docks in
    front of the rack with its back edge 180 mm off the bench (PRINTER_DOCK), so its arm base is at about (-800, -880).
  * the robot cell (analysis/robot/cell.py): the tray presented in the Kardex opening, the VLM's front skin at y = -532,
    the MiR250 parked with the arm's base at y = -772 and driven along x to each job (the guard-door jobs try arm x = 450,
    300, 150 and -450 mm; analysis/robot/ops.py VARIANTS).

Run:  /tmp/venv/bin/python desktop-lpbf/guard-door/door_options.py      (about 40 s; writes guard-door/out/)
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cad"))
sys.path.insert(0, str(HERE.parent / "analysis" / "robot"))
OUT = HERE / "out"

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon as MPoly, Rectangle, Circle  # noqa: E402
from shapely.geometry import Polygon, Point, LineString, box as sbox  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

# ---------------------------------------------------------------------------------------------------------------- model
import lpbf_low as M  # noqa: E402

PARTS = M.build(fasteners=False)


def bb(prefix):
    """(xmin, xmax, ymin, ymax, zmin, zmax) of the first part whose name starts with `prefix`."""
    for p in PARTS:
        if p.name.startswith(prefix):
            b = p.shape.BoundingBox()
            return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
    raise KeyError(prefix)


GUARD = bb("Laser guard panels")                       # outer skin of the guard: x -421.5..311.5, y -266.5..216.5
DOOR = bb("Sliding guard door")                        # x -330..190, y -272.5..-268.5, z -290..356.1
RAIL = bb("Guard door rail")                           # the model's rail: x -420..310 since 2026-12-16 (option I)
RAIL_BEFORE = (-340.0, 720.0, RAIL[2], RAIL[3], RAIL[4], RAIL[5])   # PR 266's rail until 2026-12-16 (option A), 410 mm past the guard
HANDLE = bb("Guard-door handle for the robot")         # Ø12 bar on standoffs, 52 mm proud of the door
LOCK = bb("Guard-locking door switch")
RACK = bb("19 in. rack frame")
OPANEL = bb("Operator panel box")
ESTOP_RACK = bb("E-stop")                              # the operator panel's mushroom (faces -y)
ESTOP_GR = bb("E-stops IDEC XW1E-BV402M-R, guard right side")      # faces +x, in the gap to the gas module
ESTOP_GR_BOX = bb("E-stop enclosure, guard right side")
ESTOP_O2 = bb("E-stops IDEC XW1E-BV402M-R, front of the gas module")
GAS = bb("Base plate, gas module")
GAS_TOP = max(p.shape.BoundingBox().zmax for p in PARTS if p.module == "gas")
GT = float(M.MOTION["gdoor"]["hi"])                   # 515 mm of travel
FACE = GUARD[2]                                        # -266.5: the guard's front face
OPEN_X = (-320.0, 180.0)                               # the front opening between the front panels (lpbf_low section 12)
DOOR_W = DOOR[1] - DOOR[0]                             # 520
DOOR_H = DOOR[5] - DOOR[4]                             # 646.1
HANDLE_PROUD = DOOR[2] - HANDLE[2]                     # 52 mm in front of the door's face

# ---------------------------------------------------------------------------------------------------------------- places
import cell as CELL  # noqa: E402  (constants only)

BENCH_EDGE_Y = -540.0                                  # CB 154 bench front edge (guard face 275 mm behind it)
CB154_ARM = (-800.0, -1010.0 + 130.0)                  # arm base on the MiR at PRINTER_DOCK (arm 130 mm ahead of the MiR's center)
CB154_MIR = (-1200.0, -400.0, -1300.0, -720.0)
VLM_SKIN_Y = CELL.VLM["front_y"]                      # -532
ARM_Y = CELL.ARM_Y                                     # -772
MIR_Y = CELL.MIR_Y                                     # -902
MIR_L, MIR_W = CELL.MIR["L"], CELL.MIR["W"]
JOB_ARM_X = (450.0, 300.0, 150.0, -450.0)              # ops.py VARIANTS for guard_door / guard_door_close
WORK = ((OPEN_X[0] + OPEN_X[1]) / 2, BENCH_EDGE_Y - 100.0)  # a person's shoulder, centered on the opening, 100 mm off the bench
BASE_R = 100.0                                         # UR12e base Ø190 mm, plus 5 mm
WORLD_Z = 1209.0                                       # machine z + 1209 = height above the CB 154 floor (bench top 857 + 352)
UR_REACH = 1300.0

# ---------------------------------------------------------------------------------------------------------------- options


def rect(x0, x1, y0, y1):
    return sbox(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def sector(c, r, a0, a1, n=64):
    """Plan polygon swept by a segment of length r rotating about c from angle a0 to a1 (deg, from +x, CCW)."""
    pts = [c] + [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
                 for k in range(n + 1)]
    return Polygon(pts)


def seg_poly(p0, p1, w=6.0):
    return LineString([p0, p1]).buffer(w / 2, cap_style=2)


y_door = (DOOR[2] + DOOR[3]) / 2                       # -270.5: the door's plane
hinge_r = (DOOR[1] + 6.0, DOOR[2] - 8.0)               # right-edge hinge axis, just proud of the door
hinge_l = (DOOR[0] - 6.0, DOOR[2] - 8.0)
R_SIDE = math.dist(hinge_r, (DOOR[0], y_door)) + 4.0   # tip radius, door edge + 4 mm
SWING = 100.0                                          # a side-hinged door held open at 100 deg (90 deg + margin for the opening)
TOP_SWING = 105.0                                      # a top-hinged door on gas springs, held at 105 deg
BIFOLD_LEAF = DOOR_W / 2                               # 260 mm leaves
TELE_LEAF = 270.0                                      # two leaves, 20 mm overlap
CAR_Z_TOP = (338.0, DOOR[5] + 10.0)                    # option I's carriages: above the lock (z <= 336) and in the frame's top band
CAR_Z_BOT = (DOOR[4] - 10.0, -275.0)                   # and in the bottom band, below anything that comes out of the opening
STF, STF_WALL = 0.625 * 25.4, 0.0625 * 25.4            # option I's stiffeners: 5/8 in. square aluminum tube, 1/16 in. wall
STF_Z_TOP = (DOOR[5] - STF, DOOR[5])                   # flush with the door's top edge (4.1 mm over the lock)
STF_Z_BOT = (DOOR[4], DOOR[4] + STF)                   # and with its bottom edge


def polys(items):
    """Opened items are polygons (the door's full height) or (polygon, (z0, z1))."""
    return [(it, (DOOR[4], DOOR[5])) if not isinstance(it, tuple) else it for it in items]


def opts():
    O = []
    x0, x1 = DOOR[0], DOOR[1]
    # A: as drawn on PR 266's branch
    O.append(dict(key="A", note="rails go on after both modules stand, and come off to move them", name="Slider on a 1,060 mm rail (current)",
                  sweep=rect(x0, x1 + GT, HANDLE[2], DOOR[3]),
                  closed=[rect(x0, x1, DOOR[2], DOOR[3]), rect(RAIL_BEFORE[0], RAIL_BEFORE[1], RAIL[2], RAIL[3])],
                  opened=[rect(x0 + GT, x1 + GT, DOOR[2], DOOR[3])],
                  fixed=[rect(RAIL_BEFORE[0], RAIL_BEFORE[1], RAIL[2], RAIL[3])],
                  closed_x=(min(x0, RAIL_BEFORE[0]), max(x1, RAIL_BEFORE[1])), open_x=(min(x0 + GT, RAIL_BEFORE[0]), max(x1 + GT, RAIL_BEFORE[1])),
                  motion="straight 515 mm pull (the jobs as they are)", interlock="as drawn: lock and position switch at the right jamb",
                  light="10 mm overlaps, door 2 mm off the panels (as drawn)",
                  cost="baseline: 4 roller wheels 5537T353 ($38.64), rails 2 x 1,060 mm of 20 mm T-slot",
                  parts="none", lift=None))
    # B: side-hinged, right edge (opens toward the gas module side)
    a0, a1 = 180.0, 180.0 + SWING
    tip = lambda a: (hinge_r[0] + R_SIDE * math.cos(math.radians(a)), hinge_r[1] + R_SIDE * math.sin(math.radians(a)))
    O.append(dict(key="B", note="the robot opens it on a 530 mm arc", name="Side-hinged, right edge",
                  sweep=sector(hinge_r, R_SIDE + HANDLE_PROUD * 0.2, a0, a1),
                  closed=[seg_poly(hinge_r, tip(a0))], opened=[seg_poly(hinge_r, tip(a1))], fixed=[],
                  closed_x=(x0, hinge_r[0] + 6), open_x=(min(x0, tip(a1)[0]), max(hinge_r[0] + 6, tip(a1)[0])),
                  motion=f"{R_SIDE:.0f} mm radius arc by the handle, {SWING:.0f} deg",
                  interlock="lock and position switch move to the left jamb (the swinging edge)",
                  light="new: a hinge-side gap the length of the door needs a lapped seal",
                  cost="2 hinges + a hold-open stay instead of 4 wheels and the rail (about even)",
                  parts="door (hinge holes, the robot bar), lock and switch brackets, right front panel, rail removed", lift=None))
    # C: side-hinged, left edge (opens toward the rack)
    a0, a1 = 0.0, -SWING
    tipl = lambda a: (hinge_l[0] + R_SIDE * math.cos(math.radians(a)), hinge_l[1] + R_SIDE * math.sin(math.radians(a)))
    O.append(dict(key="C", note="the robot opens it on a 530 mm arc", name="Side-hinged, left edge",
                  sweep=sector(hinge_l, R_SIDE + HANDLE_PROUD * 0.2, a1, a0),
                  closed=[seg_poly(hinge_l, tipl(a0))], opened=[seg_poly(hinge_l, tipl(a1))], fixed=[],
                  closed_x=(hinge_l[0] - 6, x1), open_x=(min(hinge_l[0] - 6, tipl(a1)[0]), max(hinge_l[0], tipl(a1)[0])),
                  motion=f"{R_SIDE:.0f} mm radius arc by the handle, {SWING:.0f} deg",
                  interlock="lock and switch stay at the right jamb (the swinging edge)",
                  light="new: a hinge-side gap the length of the door needs a lapped seal",
                  cost="2 hinges + a hold-open stay instead of 4 wheels and the rail (about even)",
                  parts="door (hinge holes), left front panel and AprilTag post, rail removed", lift=None))
    # D: top-hinged (gas springs): plan footprint is the door's horizontal projection at its widest
    reach = DOOR_H * max(math.sin(math.radians(min(TOP_SWING, 90.0))), math.sin(math.radians(TOP_SWING)))
    O.append(dict(key="D", note="the robot lifts the handle 523 mm above the opening's top", name="Top-hinged, on gas springs",
                  sweep=rect(x0, x1, DOOR[2] - 8 - DOOR_H, DOOR[3]),
                  closed=[rect(x0, x1, DOOR[2], DOOR[3])],
                  opened=[rect(x0, x1, DOOR[2] - 8 - reach, DOOR[2] - 8)], fixed=[],
                  closed_x=(x0, x1), open_x=(x0, x1),
                  motion=f"{DOOR_H:.0f} mm radius arc up and out; the handle ends {DOOR[5] + DOOR_H * math.sin(math.radians(TOP_SWING - 90)):.0f} mm up",
                  interlock="lock moves to the bottom edge or a side; switch as now",
                  light="new: a hinge gap along the top edge",
                  cost="2 hinges + 2 gas springs instead of 4 wheels and the rail (a little more)",
                  parts="door, top frame member (hinge and spring mounts), lock bracket, rail removed",
                  lift=(DOOR[5], DOOR[5] + DOOR_H * math.sin(math.radians(TOP_SWING - 90)))))
    # E: lift-off, parked on hooks in front of the gas module (where the slider's open door hangs today)
    park = rect(x0 + GT + 30, x1 + GT + 30, DOOR[2] - 14, DOOR[2] - 10)
    O.append(dict(key="E", note="carried off and hung back every time", name="Lift-off, hung on hooks",
                  sweep=unary_union([rect(x0, x1 + GT + 30, HANDLE[2] - 60, DOOR[3]), park]),
                  closed=[rect(x0, x1, DOOR[2], DOOR[3])], opened=[park], fixed=[],
                  closed_x=(x0, x1), open_x=(x0 + GT + 30, x1 + GT + 30),
                  motion="lift 20 mm, out 60 mm, carry 545 mm, hang it on hooks (and the reverse)",
                  interlock="lock re-engages only if the door is hung back true; switch as now",
                  light="as now once it is hung",
                  cost="2 hooks + 2 locating pins instead of 4 wheels and the rail (less)",
                  parts="door (hooks, pins), a parking rack on the gas module or the bench, rail removed", lift=None))
    # F: bi-fold, hinged at the right jamb, leading edge in a top track inside the opening
    xr = DOOR[1] + 4.0
    apex = lambda xl: ((xl + xr) / 2, y_door - math.sqrt(max(BIFOLD_LEAF ** 2 - ((xr - xl) / 2) ** 2, 0.0)))
    pts = [(x0, y_door)] + [apex(x0 + (xr - 12 - x0) * k / 40) for k in range(41)] + [(xr, y_door)]
    stack_x = xr - 12
    O.append(dict(key="F", note="two leaves and windows, a full-height fold seam, lock to the other jamb", name="Bi-fold, two 260 mm leaves",
                  sweep=Polygon(pts).buffer(6.0),
                  closed=[rect(x0, x1, DOOR[2], DOOR[3])],
                  opened=[seg_poly((stack_x, y_door), apex(stack_x), 14.0)], fixed=[rect(x0, xr, DOOR[2] - 10, DOOR[2] - 4)],
                  closed_x=(x0, x1), open_x=(x0, xr + 6),
                  motion="pull the leading edge 500 mm along the top track; the fold bulges out toward the robot",
                  interlock="lock and switch move to the left jamb (the leading edge closes there)",
                  light="new: a fold hinge the full height of the door",
                  cost="2 leaves + 2 windows, piano hinges, a top track and pivots (more)",
                  parts="door cut in two, second window, top track, lock and switch brackets, rail removed", lift=None))
    # G: telescoping two-leaf slider (shorter travel per leaf), both rails inside the guard's width
    la = (x0, x0 + TELE_LEAF)
    lb = (x1 - TELE_LEAF, x1)
    stack = (OPEN_X[1] + 5, OPEN_X[1] + 5 + TELE_LEAF)
    O.append(dict(key="G", note="twice the leaves, windows and rails, and a second switch", name="Two telescoping leaves",
                  sweep=rect(x0, stack[1], HANDLE[2] - 10, DOOR[3]),
                  closed=[rect(*la, DOOR[2], DOOR[3]), rect(*lb, DOOR[2] - 10, DOOR[3] - 10)],
                  opened=[rect(*stack, DOOR[2], DOOR[3]), rect(*stack, DOOR[2] - 10, DOOR[3] - 10)],
                  fixed=[rect(GUARD[0], GUARD[1], RAIL[2] - 10, RAIL[3])],
                  closed_x=(x0, x1), open_x=(x0, stack[1]),
                  motion=f"straight 515 mm pull; the front leaf picks up the back one after {TELE_LEAF - 20:.0f} mm",
                  interlock="each leaf needs its own position switch, or a positive link",
                  light="one more overlap, between the leaves",
                  cost="a second leaf, window, rail pair and 4 more wheels (more)",
                  parts="door in two, second window, second rail pair, leaf link, a second switch", lift=None))
    # H: one leaf on full-extension ball-bearing slides inside the guard's width
    O.append(dict(key="H", note="door 13 mm off the panels: the light seal and the lock move", name="Full-extension slides, one leaf",
                  sweep=rect(x0, x1 + GT, HANDLE[2] - 13, DOOR[3] - 13),
                  closed=[rect(x0, x1, DOOR[2] - 13, DOOR[3] - 13)], opened=[rect(x0 + GT, x1 + GT, DOOR[2] - 13, DOOR[3] - 13)],
                  fixed=[rect(GUARD[0] + 5, GUARD[0] + 5 + 559, FACE - 13, FACE)],
                  closed_x=(x0, x1), open_x=(x0 + GT, x1 + GT),
                  motion="straight 515 mm pull (handle 13 mm further out)",
                  interlock="lock and switch move 13 mm forward with the door",
                  light="worse: the door stands 13 mm off the panels, the 10 mm overlaps need a lip",
                  cost="2 full-extension slides with over-travel instead of 4 wheels (a little more)",
                  parts="door plane, handle, lock and switch brackets, rail removed", lift=None))
    # I: the same slider, its 4 wheels moved to a carriage at the door's left end; rails no longer than the guard
    car = M.GUARD_DOOR_CAR                               # the model's carriage plates, shut: x -415..-205
    O.append(dict(key="I", note="4 more wheels on 2 carriage plates, 2 stiffener tubes; robot jobs and lock as they are",
                  name="Slider on rails no longer than the guard (chosen)",
                  sweep=rect(car[0], x1 + GT, HANDLE[2], DOOR[3]),
                  closed=[rect(x0, x1, DOOR[2], DOOR[3]), rect(*car, DOOR[2] - 18, DOOR[2] - 6), rect(car[1], x1, DOOR[2] - STF, DOOR[2])],
                  opened=[rect(x0 + GT, x1 + GT, DOOR[2], DOOR[3]),
                          (rect(car[0] + GT, car[1] + GT, DOOR[2] - 18, DOOR[2] - 6), CAR_Z_TOP),
                          (rect(car[0] + GT, car[1] + GT, DOOR[2] - 18, DOOR[2] - 6), CAR_Z_BOT),
                          (rect(car[1] + GT, x1 + GT, DOOR[2] - STF, DOOR[2]), STF_Z_TOP),
                          (rect(car[1] + GT, x1 + GT, DOOR[2] - STF, DOOR[2]), STF_Z_BOT)],
                  fixed=[rect(RAIL[0], RAIL[1], RAIL[2], RAIL[3])],
                  closed_x=(min(car[0], GUARD[0]), max(x1, GUARD[1])), open_x=(min(car[0] + GT, GUARD[0]), x1 + GT),
                  motion="straight 515 mm pull (the jobs as they are)",
                  interlock="as now: lock and position switch at the right jamb",
                  light="as now (same door plane and overlaps)",
                  cost="8 wheels (4 more, +$38.64) on 2 small carriage plates, 2 stiffener tubes on the door ($10-20, estimate); 0.66 m less T-slot",
                  parts="rails cut to the guard's width, 2 carriage plates, 4 more wheels, 2 stiffener tubes; door, handle, lock unchanged", lift=None))
    return O


# ---------------------------------------------------------------------------------------------------------------- checks
def check(o):
    sw = o["sweep"]
    ymin = sw.bounds[1]
    r = dict(key=o["key"], name=o["name"])
    r["front_mm"] = round(FACE - ymin)
    r["past_bench_edge_mm"] = round(max(0.0, BENCH_EDGE_Y - ymin))
    r["past_vlm_skin_mm"] = round(max(0.0, VLM_SKIN_Y - ymin))
    r["past_sides_closed_mm"] = round(max(0.0, o["closed_x"][1] - GUARD[1], GUARD[0] - o["closed_x"][0]))
    r["past_sides_open_mm"] = round(max(0.0, o["open_x"][1] - GUARD[1], GUARD[0] - o["open_x"][0]))
    # the robot: the arm's base column (and, for a door that swings low enough, the MiR's deck fixtures are below z -409:
    # every option's door bottom is at z -290 or higher, so only the arm's base and links can be hit)
    hits = [] if o.get("lift") else [ax for ax in JOB_ARM_X if sw.intersects(Point(ax, ARM_Y).buffer(BASE_R))]
    r["overhangs_arm_x"] = [ax for ax in JOB_ARM_X if o.get("lift") and sw.intersects(Point(ax, ARM_Y).buffer(BASE_R))]
    r["cell_arm_x_blocked"] = hits
    r["cell_ok_arm_x"] = [ax for ax in JOB_ARM_X if ax not in hits]
    r["cb154_arm_blocked"] = (not o.get("lift")) and bool(sw.intersects(Point(*CB154_ARM).buffer(BASE_R)))
    # the opening: what the open door leaves of x -320..180 in front of the guard (reservoir U1.2 runs out at x -104..-76,
    # the plate and module need the chamber door's width, x -146..146, and the latches at +/-178)
    items = polys(o["opened"])
    opened = unary_union([g for g, _ in items])
    corridor = rect(OPEN_X[0], OPEN_X[1], FACE - 400.0, FACE)       # 400 mm in front of the opening: hands, gripper, reservoir
    blocked = opened.intersection(corridor)
    r["opening_blocked_mm2"] = round(blocked.area)
    xs = [(g.bounds[0], g.bounds[2]) for g in getattr(blocked, "geoms", [blocked]) if not g.is_empty]
    r["opening_clear_x"] = [OPEN_X[0], OPEN_X[1]] if not xs else None
    def clear(path, z0, z1):
        return not any(g.intersects(path) and zz[0] < z1 and zz[1] > z0 for g, zz in items)
    res = rect(-104.2 - 5, -75.8 + 5, -557.0, FACE)                 # U1.2: the reservoir (z 180..258) runs out 520 mm
    plate = rect(-150.0, 150.0, -560.0, FACE)                       # the chamber door is x -146..146: plate and module come out there
    overhead = o.get("lift") is not None                             # a top-hinged door is open above z 356: the paths run under it
    r["reservoir_path_clear"] = overhead or clear(res, 175.0, 265.0)
    r["plate_module_path_clear"] = overhead or clear(plate, -240.0, 140.0)
    # E-stops: can a person standing at the work position (in front of the opening, 100 mm back from the CB 154 bench edge)
    # reach each one in a straight line with the door open? Rack (faces -y), guard right side (faces +x, reached past the
    # guard's front-right corner), gas module O2 box (faces -y).
    ex = (ESTOP_RACK[0] + ESTOP_RACK[1]) / 2
    gy = (ESTOP_GR[2] + ESTOP_GR[3]) / 2
    ox = (ESTOP_O2[0] + ESTOP_O2[1]) / 2
    lines = (("rack", LineString([WORK, (ex, ESTOP_RACK[2])])),
             ("guard right side", LineString([WORK, (ESTOP_GR[1] + 30.0, gy)])),
             ("gas module", LineString([WORK, (ox, ESTOP_O2[2])])))
    r["estops_blocked_open"] = [n for n, l in lines if opened.intersects(l)] if not o.get("lift") else []
    r["shut_width_mm"] = round(max(o["closed_x"][1], GUARD[1]) - min(o["closed_x"][0], GUARD[0]))
    r["motion"], r["interlock"], r["light"], r["cost"], r["parts"] = o["motion"], o["interlock"], o["light"], o["cost"], o["parts"]
    r["note"] = o["note"]
    if o.get("lift"):
        z0, z1 = o["lift"]
        r["open_edge_height_cb154_mm"] = [round(z0 + WORLD_Z), round(z1 + WORLD_Z)]
        r["header_clear"] = z1 < CELL.VLM["header_z0"]
    return r


# ---------------------------------------------------------------------------------------------------------------- loads
WHEEL_RATING_N = 23 * 4.448                            # McMaster 5537T353: 23 lb (audit-prices.csv)
PUSH_N = 50.0                                          # a hand resting on the open door's free end, down or out


def door_loads():
    """Wheel loads of option I with the door open (515 mm): the door, window, robot handle and carriages hang from two wheel
    positions per rail at the carriages' ends (with the stiffeners). Masses from the model (volume x density), the door at the BOM's 0.063 in. sheet
    with a 2 kg floor for the whole moving set, since the model's door is a 4 mm envelope and the window's thickness is open."""
    rho = dict(al6061=2.70, pc=1.20, steel=7.85)
    mov = [p for p in PARTS if M.moves_with(p, "gdoor")]
    tot_m, mx = 0.0, 0.0
    for p in mov:
        vol = p.shape.Volume() / 1000.0                # cm3
        m = (p.mass_kg if getattr(p, "mass_kg", None) else vol * rho.get(p.mat, 2.70) / 1000.0)
        b = p.shape.BoundingBox()
        c = p.shape.Center() if hasattr(p.shape, "Center") else None
        cx = c.x if c is not None else (b.xmin + b.xmax) / 2
        tot_m += m
        mx += m * cx
    m_model = tot_m
    cm_x = mx / tot_m + GT                             # open
    m_used = max(2.0, m_model)
    W = m_used * 9.81
    car = M.GUARD_DOOR_CAR
    xl, xr = car[0] + 10.0 + GT, car[1] - 10.0 + GT    # wheel positions, open (x 110 and 300)
    s_ = xr - xl
    xc = (xl + xr) / 2
    tip = DOOR[1] + GT
    out = dict(moving_parts=[p.name for p in mov], mass_model_kg=round(m_model, 3), mass_used_kg=round(m_used, 3),
               com_x_open=round(cm_x, 1), wheel_x_open=[xl, xr], wheel_base_mm=s_, rating_n=round(WHEEL_RATING_N, 1), cases=[])
    for label, P, xp in (("door's own weight", 0.0, tip), (f"plus {PUSH_N:.0f} N down on the free end", PUSH_N, tip)):
        V = W + P
        Mz = W * (cm_x - xc) / 1000.0 + P * (xp - xc) / 1000.0          # N m about the wheel centroid, in the door's plane
        right = V / 2 + Mz / (s_ / 1000.0)
        left = V / 2 - Mz / (s_ / 1000.0)
        for n_per_pos, name in ((2, "4 wheels (1 per position per rail)"), (4, "8 wheels (2 per position per rail)")):
            out["cases"].append(dict(case=label, wheels=name, moment_nm=round(Mz, 2), worst_wheel_n=round(max(abs(right), abs(left)) / n_per_pos, 1),
                                     of_rating=round(max(abs(right), abs(left)) / n_per_pos / WHEEL_RATING_N, 2)))
    # out of plane: the same push pulling the free end toward the aisle twists the door about z; the wheels' slot takes it
    Tz = PUSH_N * (tip - xc) / 1000.0
    out["cases"].append(dict(case=f"{PUSH_N:.0f} N out of plane at the free end", wheels="8 wheels (2 per position per rail)", moment_nm=round(Tz, 2),
                             worst_wheel_n=round(Tz / (s_ / 1000.0) / 4, 1), of_rating=round(Tz / (s_ / 1000.0) / 4 / WHEEL_RATING_N, 2)))
    out["bending"] = door_bending()
    return out


E_AL, E_PC = 69000.0, 2400.0                           # MPa: 5052/6061/6063, polycarbonate


def door_bending():
    """Out of plane, open: the door hangs from its carriages, a cantilever from the carriages' right end to its free edge
    (395 mm). EI of a vertical section through the window: the sheet's top and bottom borders (0.063 in., 30 mm each, as
    drawn), the window (2 mm polycarbonate, as drawn) and the two stiffener tubes. The wheels' play in the slot comes on top."""
    L = DOOR[1] - M.GUARD_DOOR_CAR[1]
    t = 0.063 * 25.4
    i_sheet = 2 * 30.0 * t ** 3 / 12
    i_win = ((DOOR[5] - 30.0) - (DOOR[4] + 30.0)) * 2.0 ** 3 / 12
    b = STF - 2 * STF_WALL
    i_tube = (STF ** 4 - b ** 4) / 12
    ei_bare = E_AL * i_sheet + E_PC * i_win
    ei_stf = ei_bare + 2 * E_AL * i_tube
    tip_bare = PUSH_N * L ** 3 / (3 * ei_bare)
    tip_stf = PUSH_N * L ** 3 / (3 * ei_stf)
    sigma = PUSH_N * L * (STF / 2) / (2 * i_tube)      # MPa in the tubes at the carriage, the moment shared by the two
    return dict(cantilever_mm=round(L, 1), push_n=PUSH_N, ei_door_alone_nmm2=round(ei_bare), ei_with_stiffeners_nmm2=round(ei_stf),
                tip_door_alone_mm=round(tip_bare), tip_with_stiffeners_mm=round(tip_stf, 1), tube_stress_mpa=round(sigma, 1),
                tube="5/8 in. square aluminum tube, 1/16 in. wall, x 2 (top and bottom edges)")


# ---------------------------------------------------------------------------------------------------------------- figure
INK, INK2 = "#191919", "#666666"
EQUIP, EQUIP_EDGE = "#d9d9d9", "#8a8a8a"
SWEEP = "#257de0"
ROBOT = "#00b894"
BAD = "#dc3c3d"


def draw(ax, o, r):
    ax.set_aspect("equal")
    ax.set_xlim(-1250, 1150)
    ax.set_ylim(-1330, 340)
    ax.axis("off")
    # bench edge (CB 154) and the VLM skin (robot cell)
    ax.plot([-1250, 1150], [BENCH_EDGE_Y] * 2, color=INK2, lw=1.0, ls=(0, (6, 3)))
    ax.plot([-1250, 1150], [VLM_SKIN_Y] * 2, color=INK2, lw=0.6, ls=(0, (1, 2)))
    # equipment
    for b, lab in ((RACK, "rack"), (GAS, "gas module"), (GUARD, "guard")):
        ax.add_patch(Rectangle((b[0], b[2]), b[1] - b[0], b[3] - b[2], fc=EQUIP if lab != "guard" else "#eeeeee", ec=EQUIP_EDGE, lw=0.8))
        ax.text((b[0] + b[1]) / 2, (b[2] + b[3]) / 2 + (40 if lab == "guard" else 0), lab, ha="center", va="center", fontsize=6.5, color=INK2)
    for b in (OPANEL, ESTOP_GR_BOX, (ESTOP_O2[0] - 15, ESTOP_O2[1] + 15, ESTOP_O2[2], ESTOP_O2[3] + 70, 0, 0)):
        ax.add_patch(Rectangle((b[0], b[2]), b[1] - b[0], b[3] - b[2], fc="#f2a600", ec=EQUIP_EDGE, lw=0.5))
    # robot bases: the cell's job positions and the CB 154 dock
    for axx in JOB_ARM_X:
        bad = axx in r["cell_arm_x_blocked"]
        ax.add_patch(Circle((axx, ARM_Y), BASE_R, fc="none", ec=BAD if bad else ROBOT, lw=1.6 if bad else 1.0))
    ax.add_patch(Rectangle((CB154_MIR[0], CB154_MIR[2]), CB154_MIR[1] - CB154_MIR[0], CB154_MIR[3] - CB154_MIR[2],
                           fc="none", ec=ROBOT, lw=0.8, ls=(0, (3, 2))))
    ax.add_patch(Circle(CB154_ARM, BASE_R, fc="none", ec=BAD if r["cb154_arm_blocked"] else ROBOT, lw=1.0))
    ax.plot(*WORK, marker="o", ms=4, color=INK2)
    if o["key"] == "A":                                  # the key, once
        ax.text(WORK[0] + 40, WORK[1] + 20, "person", fontsize=6, color=INK2, va="bottom")
        ax.text(-800, -1290, "CB 154: MiR dock", fontsize=6, color=INK2, ha="center")
        ax.text(1000, -772, "robot cell:\narm base at\neach job\nposition", fontsize=6, color=INK2, ha="center", va="center")
        ax.text(395, -150, "E-stops", fontsize=6, color=INK2, ha="left", va="bottom")
        ax.text(1140, BENCH_EDGE_Y + 15, "bench edge", fontsize=6, color=INK2, ha="right", va="bottom")
    # the sweep, fixed hardware, closed and open positions
    for g in getattr(o["sweep"], "geoms", [o["sweep"]]):
        ax.add_patch(MPoly(np.array(g.exterior.coords), closed=True, fc=SWEEP, alpha=0.18, ec=SWEEP, lw=0.8))
    for g in o["fixed"]:
        ax.add_patch(MPoly(np.array(g.exterior.coords), closed=True, fc=INK, ec=INK, lw=0.5))
    for g in o["closed"]:
        ax.add_patch(MPoly(np.array(g.exterior.coords), closed=True, fc="none", ec=INK, lw=0.8, ls=(0, (2, 1.5))))
    for g, _ in polys(o["opened"]):
        ax.add_patch(MPoly(np.array(g.exterior.coords), closed=True, fc=SWEEP, ec=SWEEP, lw=1.0))
    # verdict lines
    notes = []
    if r["past_sides_closed_mm"]:
        notes.append((f"shut, the rail sticks out {r['past_sides_closed_mm']} mm past the guard", True))
    if r["past_bench_edge_mm"]:
        notes.append((f"{r['past_bench_edge_mm']} mm past the CB 154 bench edge", True))
    if r["cell_arm_x_blocked"]:
        notes.append(("swings into the robot's base at arm x " + ", ".join(f"{a:.0f}" for a in r["cell_arm_x_blocked"]), True))
    if r.get("overhangs_arm_x"):
        notes.append(("open, hangs over the robot at head height", True))
    if r["estops_blocked_open"] == ["guard right side"]:
        notes.append(("open, hides the guard's right-side E-stop, as today (2 others in reach)", None))
    elif r["estops_blocked_open"]:
        notes.append(("open, cuts a person off from E-stop: " + ", ".join(r["estops_blocked_open"]), True))
    if not r["reservoir_path_clear"] or not r["plate_module_path_clear"]:
        notes.append(("open, blocks the reservoir or plate path", True))
    if not any(bad for _, bad in notes):
        notes.insert(0, ("no layout conflict found", False))
    notes.append((o["note"], None))
    ax.set_title(f"{o['key']}. {o['name']}", fontsize=8.5, color=INK, loc="left", pad=3)
    for k, (t, bad) in enumerate(notes[:4]):
        mark, col = ("✖ ", BAD) if bad else (("✔ ", "#006c10") if bad is False else ("• ", INK2))
        ax.text(0.0, -0.01 - 0.075 * k, mark + t, fontsize=7, color=col, va="top", transform=ax.transAxes)


def main():
    OUT.mkdir(exist_ok=True)
    O = opts()
    R = [check(o) for o in O]
    fig, axs = plt.subplots(3, 3, figsize=(13.5, 11.0), dpi=110)
    for ax, o, r in zip(axs.ravel(), O, R):
        draw(ax, o, r)
    fig.suptitle("Guard-door options, plan view (aisle at the bottom). Blue: where the door goes; dark: fixed track; dashed: shut; "
                 "solid blue: open.\nLong dashes: CB 154 bench edge (275 mm in front of the guard); dots: the VLM's front skin. "
                 "Circles: robot arm base at the cell's guard-door job positions (arm x 450, 300, 150, -450) and at the CB 154 dock (box).",
                 fontsize=8.5, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.02, 1, 0.95), h_pad=4.5)
    fig.savefig(OUT / "options_plan.png")
    meta = dict(guard=GUARD, door=DOOR, rail=RAIL, handle=HANDLE, lock=LOCK, travel=GT, face_y=FACE, bench_edge_y=BENCH_EDGE_Y,
                vlm_skin_y=VLM_SKIN_Y, arm_y=ARM_Y, job_arm_x=JOB_ARM_X, cb154_arm=CB154_ARM, side_door_radius=round(R_SIDE, 1),
                gas_module_top_z=GAS_TOP)
    L_ = door_loads()
    (OUT / "options.json").write_text(json.dumps(dict(meta=meta, options=R, wheel_loads=L_), indent=1))
    print("wheel loads:", json.dumps(L_, indent=1))
    L = ["| | Option | In front of the guard (mm) | Past the CB 154 bench edge (mm) | Robot cell: arm positions it blocks | "
         "Past the guard's sides, shut / open (mm) | Open, a person in front can't reach | Robot motion | Interlock | Light-tightness | Cost | Parts to change |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in R:
        blk = ", ".join(f"{a:.0f}" for a in r["cell_arm_x_blocked"]) or "none"
        cov = ", ".join(r["estops_blocked_open"]) or "nothing"
        if not r["reservoir_path_clear"] or not r["plate_module_path_clear"]:
            cov += "; reservoir or plate path"
        L.append(f"| {r['key']} | {r['name']} | {r['front_mm']} | {r['past_bench_edge_mm']} | {blk} | "
                 f"{r['past_sides_closed_mm']} / {r['past_sides_open_mm']} | {cov} | {r['motion']} | {r['interlock']} | {r['light']} | "
                 f"{r['cost']} | {r['parts']} |")
    (OUT / "options.md").write_text("\n".join(L) + "\n")
    for r in R:
        print(r["key"], r["name"], "| front", r["front_mm"], "| bench", r["past_bench_edge_mm"], "| skin", r["past_vlm_skin_mm"],
              "| sides", r["past_sides_closed_mm"], "/", r["past_sides_open_mm"], "| cell blocked", r["cell_arm_x_blocked"],
              "| cb154", r["cb154_arm_blocked"], "| estops", r["estops_blocked_open"], "| res", r["reservoir_path_clear"],
              "| plate", r["plate_module_path_clear"], "|", r.get("open_edge_height_cb154_mm", ""))


if __name__ == "__main__":
    main()
