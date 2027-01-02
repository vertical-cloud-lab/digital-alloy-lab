"""P1-injector: NASA MSFC 1.2K lbf LOX/GH2 shear-coax injector (PC020) in its thrust chamber assembly.

The anchor mesh is the catalog's reconstruction (grade C). The chamber, nozzle, igniter, lines and stand are
built here from the injector's stated numbers (S1 Table 1: Dc 2.25 in, 720 psia, 1,200 lbf class) plus standard
rocket relations; their sizes are this script's estimates (grade D unless noted).

Derived sizes (est.): Cf 1.5 at sea level gives At = F / (Cf Pc) = 1.11 in2, so Dt = 1.19 in (30 mm); contraction
ratio (2.25 / 1.19)^2 = 3.6; L* 30 in gives a 175 mm barrel; an expansion ratio of 4 gives a 60 mm exit.
"""
import math

import lib
from lib import M

PART_ID = "P1-injector"
TITLE = "NASA 1.2K lbf LOX/GH2 shear-coax injector (PC020) in its thrust chamber"
SYSTEM = "1.2K lbf LOX/GH2 thrust chamber assembly on a vertical test stand"
STL = f"{lib.AERO}/nasa-1-2k-shear-coax-injector-pc020/nasa-1-2k-shear-coax-injector-pc020.stl"

MM = 0.001
RC = 57.15 / 2 * MM      # chamber radius = injector face radius (S1, stated)
RT = 15.1 * MM           # throat radius (derived, est.)
RE = 30.2 * MM           # exit radius, expansion ratio 4 (est.)
L_BARREL = 175 * MM      # L* = 30 in (est.)


def build():
    a = lib.Asm(PART_ID, TITLE)

    # 1 anchor: the injector, face at z = 0 firing toward -Z, rear boss up
    c = a.comp("injector", "Printed injector (IN625, anchor)", role="anchor", explode=(0, 0, 0.16), order=6,
               grade="C", note="catalog reconstruction")
    lib.import_stl(STL, "injector", M("in625"), parent=c.root)

    # 2 thrust chamber: GRCop liner inside a jacket, flange at the top
    c = a.comp("chamber", "Channel-cooled chamber (GRCop-84 liner, est.)", role="occluder", explode=(0, 0, -0.10),
               order=1, grade="D", note="Dc stated; length, throat and jacket derived (est.)")
    conv_len = 38 * MM
    z_thr = -L_BARREL - conv_len
    noz_len = 0.8 * (RE - RT) / math.tan(math.radians(15))
    z_exit = z_thr - noz_len
    jacket = 7 * MM
    prof = [(RC, 0.0), (RC, -L_BARREL), (RT, z_thr), (RT * 1.04, z_thr - 0.15 * noz_len), (RE, z_exit),
            (RE + 3 * MM, z_exit), (RT + jacket, z_thr - 0.1 * noz_len), (RC + jacket, -L_BARREL + 12 * MM),
            (RC + jacket, -14 * MM), (55 * MM, -14 * MM), (55 * MM, 0.0), (RC, 0.0)]
    ch = lib.lathe("chamber_liner", prof, M("grcop"), seg=96, parent=c.root)
    lib.cut(ch, (0.3, 0.3, 0.6), (-0.15, -0.15, -0.1))
    # chamber flange bolt holes shown as bolt heads (separate component)

    # 3 coolant manifolds (inlet near the nozzle, outlet near the injector)
    c = a.comp("manifolds", "Coolant inlet and outlet manifolds", role="context", explode=(0.09, 0.0, 0.0),
               order=2, grade="D")
    lib.torus("manifold_in", RT + jacket + 9 * MM, 6 * MM, M("steel"), loc=(0, 0, z_thr + 6 * MM), parent=c.root)
    lib.torus("manifold_out", RC + jacket + 7 * MM, 6 * MM, M("steel"), loc=(0, 0, -30 * MM), parent=c.root)
    lib.pipe("coolant_in", [(RT + jacket + 15 * MM, 0, z_thr + 6 * MM), (0.09, 0, z_thr + 6 * MM),
                            (0.13, 0, z_thr + 60 * MM), (0.13, 0, 0.30)], 5 * MM, M("steel"), parent=c.root)
    lib.pipe("coolant_out", [(-(RC + jacket + 13 * MM), 0, -30 * MM), (-0.09, 0, -30 * MM), (-0.12, 0, 0.0),
                             (-0.12, 0, 0.30)], 5 * MM, M("steel"), parent=c.root)

    # 4 flange bolts (8 on a 94 mm circle)
    c = a.comp("bolts", "Flange bolts (8)", role="context", explode=(0, 0, 0.10), order=7, grade="D")
    for i in range(8):
        ang = 2 * math.pi * (i + 0.5) / 8
        x, y = 0.047 * math.cos(ang), 0.047 * math.sin(ang)
        lib.cyl(f"bolt{i}", 3.2 * MM, 0.030, M("steel"), loc=(x, y, -0.016), parent=c.root, seg=16)
        lib.cyl(f"nut{i}", 5.5 * MM, 5 * MM, M("steel"), loc=(x, y, 0.010), parent=c.root, seg=6)

    # 5 torch igniter on the rear boss axis (the CT shows a central tube the full length)
    c = a.comp("igniter", "Spark-torch igniter", role="context", explode=(0, 0, 0.30), order=9, grade="D")
    lib.lathe("igniter_body", [(0, 0.070), (11 * MM, 0.070), (11 * MM, 0.105), (8 * MM, 0.112), (8 * MM, 0.128),
                               (5 * MM, 0.128), (5 * MM, 0.150), (0, 0.150)], M("steel"), parent=c.root)
    lib.pipe("igniter_feed", [(8 * MM, 0, 0.095), (0.04, 0, 0.10), (0.06, 0.02, 0.16), (0.06, 0.02, 0.30)],
             2.4 * MM, M("steel"), parent=c.root)
    lib.cyl("spark_lead", 2.5 * MM, 0.05, M("cable"), loc=(0, 0, 0.15), parent=c.root, seg=12)

    # 6 propellant lines: LOX into the rear boss, GH2 into the side port on the cone
    c = a.comp("lox_line", "LOX feed line and valve", role="context", explode=(0.0, -0.13, 0.07), order=8,
               grade="D")
    lib.pipe("lox_pipe", [(0, -0.012, 0.062), (0, -0.05, 0.062), (0, -0.10, 0.09), (0, -0.10, 0.20),
                          (0, -0.10, 0.30)], 6.35 * MM, M("steel"), parent=c.root)
    lib.box("lox_valve", (0.04, 0.05, 0.05), M("paint_blue"), loc=(0, -0.10, 0.22), parent=c.root, bevel=0.004)
    c = a.comp("gh2_line", "GH2 feed line and valve", role="context", explode=(0.0, 0.13, 0.06), order=8,
               grade="D")
    lib.pipe("gh2_pipe", [(0.02, 0.02, 0.045), (0.05, 0.05, 0.05), (0.07, 0.08, 0.10), (0.07, 0.08, 0.30)],
             4.8 * MM, M("steel"), parent=c.root)
    lib.box("gh2_valve", (0.04, 0.05, 0.05), M("red"), loc=(0.07, 0.08, 0.22), parent=c.root, bevel=0.004)

    # 7 chamber pressure transducer
    c = a.comp("pc_transducer", "Chamber pressure transducer", role="context", explode=(-0.08, -0.08, 0.0),
               order=3, grade="D")
    lib.cyl("pc_tap", 2.5 * MM, 0.035, M("steel"), loc=(-0.035, -0.035, -0.06),
            rot=(math.radians(90), 0, math.radians(-45)), parent=c.root, seg=12)
    lib.cyl("pc_body", 9 * MM, 0.04, M("steel"), loc=(-0.058, -0.058, -0.06),
            rot=(math.radians(90), 0, math.radians(-45)), parent=c.root)

    # 8 thrust takeout plate and stand frame (context)
    c = a.comp("stand", "Thrust takeout plate and stand frame", role="context", explode=(0, 0, 0.45), order=0,
               grade="D")
    lib.box("thrust_plate", (0.36, 0.36, 0.02), M("paint_yellow"), loc=(0, 0, 0.32), parent=c.root, bevel=0.003)
    lib.box("load_cell", (0.07, 0.07, 0.05), M("steel"), loc=(0, 0, 0.355), parent=c.root, bevel=0.004)
    lib.tube("thrust_ring", 0.06, 0.045, 0.04, M("paint_yellow"), loc=(0, 0, 0.0), parent=c.root, z0=0.28)
    for i in range(3):
        ang = 2 * math.pi * i / 3 + 0.3
        lib.pipe(f"strut{i}", [(0.05 * math.cos(ang), 0.05 * math.sin(ang), 0.28),
                               (0.055 * math.cos(ang), 0.055 * math.sin(ang), 0.05),
                               (0.052 * math.cos(ang), 0.052 * math.sin(ang), -0.012)], 5 * MM, M("paint_yellow"),
                 parent=c.root)
    # MSFC fires these thrusters horizontally: turn the stack so the nozzle points along -X
    a.orient((0, math.radians(90), 0))
    # floor-mounted support under the (now vertical) thrust plate, built in the world frame
    c = a.comp("frame", "Stand posts and floor", role="context", explode=(0, 0, 0), order=0, grade="D")
    for sy in (-1, 1):
        lib.box(f"post_{sy}", (0.05, 0.05, 0.30), M("paint_yellow"), loc=(0.32, 0.14 * sy, -0.33), parent=c.root)
    lib.box("floor", (1.6, 0.9, 0.03), M("concrete"), loc=(0.0, 0, -0.495), parent=c.root)
    return a


SHOTS = {
    # exploded still: three-quarter view from the cut side, a little above
    "exploded": dict(az=-72, el=16, fill=0.92, lens=50, hide=["frame", "stand"]),
    # assembly animation: start wide on the exploded stack, end on the injector through the chamber cut
    "assembly": dict(az0=-110, az1=-70, el0=18, el1=22, lens0=45, lens1=60, end_fill=0.6,
                     ghost_final=["stand", "frame", "lox_line", "gh2_line", "igniter", "bolts", "pc_transducer", "manifolds"],
                     ghost_on_arrive=["stand"], end_target_offset=(0, 0, 0.0), ignore_fit=["frame"]),
}
