"""P4-pylonbracket: Arconic A350 XWB pylon bracket on a rib inside the engine pylon.

Anchor mesh: the catalog reconstruction (grade C). Around it, grade D unless noted: a wing segment, the pylon
primary box (spars, side panels, ribs), forward and aft engine mounts, the aft pylon fairing, and a Trent XWB
nacelle (fan diameter 118 in stated by Rolls-Royce, grade B for that number; nacelle lines est.). The bracket's
position in the pylon is not public: it is placed on a rib flange near the aft mount, as one plausible spot,
holding a harness clamp on its leg (the catalog reads the leg's three holes as a clamp mount, est.).
"""
import math

import lib
from lib import M

PART_ID = "P4-pylonbracket"
TITLE = "Arconic Ti-6Al-4V bracket inside an A350 XWB engine pylon"
SYSTEM = "A350 XWB wing, engine pylon primary structure, engine mounts and Trent XWB nacelle"
STL = f"{lib.AERO}/a350-xwb-pylon-bracket-arconic/a350-xwb-pylon-bracket-arconic.stl"
FAN_R = 118 * 0.0254 / 2   # 1.499 m
NAC_R = 1.72                # nacelle max radius (est.)
ENG_Z = 0.0                 # engine centerline
PY_Z0 = NAC_R - 0.05        # pylon lower spar sits on the nacelle top
PY_W = 0.56                 # pylon box width (est.)
BR = (1.05, 0.0, 0.0)       # bracket position inside the box (set in build)


def airfoil(chord, t, n=24):
    """Symmetric NACA 00xx-like outline (x along chord, z thickness), counter-clockwise."""
    up, lo = [], []
    for i in range(n + 1):
        x = (1 - math.cos(math.pi * i / n)) / 2
        y = 5 * t * (0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4)
        up.append((x * chord, y * chord))
        lo.append((x * chord, -y * chord))
    return lo + up[::-1][1:-1]


def build():
    a = lib.Asm(PART_ID, TITLE)
    # axes: X aft, Y outboard, Z up; engine centerline on X

    c = a.comp("nacelle", "Trent XWB nacelle and fan (118 in, 22 blades)", role="context", explode=(0, 0, -1.2), order=0,
               grade="D", note="fan diameter stated; nacelle lines est.")
    nac = lib.lathe("nacelle", [(FAN_R + 0.02, -2.6), (NAC_R - 0.05, -2.75), (NAC_R, -2.2), (NAC_R, 0.6),
                                (1.45, 2.1), (1.38, 2.1), (FAN_R + 0.03, -2.2), (FAN_R + 0.02, -2.6)], M("paint_white"),
                    seg=96, parent=c.root, rot=(0, math.radians(90), 0))
    lib.lathe("core_nozzle", [(0.95, 2.0), (0.80, 3.2), (0.70, 3.2), (0.85, 2.0), (0.95, 2.0)], M("in625"),
              seg=64, parent=c.root, rot=(0, math.radians(90), 0))
    lib.cyl("exhaust_cone", 0.5, 1.2, M("in625"), r2=0.05, parent=c.root, rot=(0, math.radians(90), 0),
            loc=(3.0, 0, 0), seg=48)
    lib.cyl("spinner", 0.45, 0.6, M("paint_white"), r2=0.02, rot=(0, math.radians(-90), 0), loc=(-2.0, 0, 0),
            parent=c.root, seg=48)
    # the fan: 22 swept titanium blades (Rolls-Royce's stated count), twisted about their span (shape est.)
    for b in range(22):
        th = 2 * math.pi * b / 22
        r_mid = 0.5 * (0.46 + FAN_R - 0.01)
        bl = lib.box(f"fan_blade{b}", (0.34, 0.018, FAN_R - 0.47), M("ti64"),
                     loc=(-1.93, r_mid * math.cos(th), r_mid * math.sin(th)), parent=c.root)
        bl.rotation_mode = "ZYX"
        bl.rotation_euler = (th - math.pi / 2, 0, math.radians(48))
    lib.cyl("fan_hub", 0.47, 0.30, M("ti64"), rot=(0, math.radians(90), 0), loc=(-2.08, 0, 0), parent=c.root, seg=48)

    c = a.comp("wing", "Wing segment (front spar to trailing edge)", role="occluder", explode=(0, 0, 1.2), order=1,
               grade="D")
    wz = PY_Z0 + 1.05
    lib.prism("wing", airfoil(6.4, 0.11), 3.6, M("paint_white"), loc=(-0.9, 1.8, wz), rot=(math.radians(90), 0, 0),
              parent=c.root)

    c = a.comp("pylon_box", "Pylon primary box: spars and ribs", role="context", explode=(0, 0, 0.0), order=2,
               grade="D")
    x0, x1 = -1.8, 2.6
    h0, h1 = 0.75, 1.15
    def zt(x):
        return PY_Z0 + h0 + (h1 - h0) * (x - x0) / (x1 - x0)
    lib.box("lower_spar", (x1 - x0, PY_W, 0.03), M("ti64"), loc=((x0 + x1) / 2, 0, PY_Z0), parent=c.root)
    up = lib.box("upper_spar", (x1 - x0 + 0.02, PY_W, 0.03), M("ti64"), loc=((x0 + x1) / 2, 0, (zt(x0) + zt(x1)) / 2),
                 parent=c.root)
    up.rotation_euler[1] = -math.atan((h1 - h0) / (x1 - x0))
    for i, x in enumerate([x0 + 0.05 + k * (x1 - x0 - 0.1) / 9 for k in range(10)]):
        h = zt(x) - PY_Z0
        lib.box(f"rib{i}", (0.012, PY_W - 0.02, h), M("ti64"), loc=(x, 0, PY_Z0 + h / 2), parent=c.root)
        lib.box(f"rib{i}_flange", (0.06, PY_W - 0.02, 0.006), M("ti64"), loc=(x + 0.03, 0, PY_Z0 + 0.018),
                parent=c.root)

    c = a.comp("side_outboard", "Pylon side panel (outboard)", role="occluder", explode=(0, -0.9, 0), order=6,
               grade="D")
    sp = lib.prism("side_out", [(x0, 0), (x1, 0), (x1, h1), (x0, h0)], 0.012, M("ti64"),
                   loc=(0, -PY_W / 2, PY_Z0), rot=(math.radians(90), 0, 0), parent=c.root)
    c = a.comp("side_inboard", "Pylon side panel (inboard)", role="context", explode=(0, 0.9, 0), order=3,
               grade="D")
    lib.prism("side_in", [(x0, 0), (x1, 0), (x1, h1), (x0, h0)], 0.012, M("ti64"),
              loc=(0, PY_W / 2 + 0.012, PY_Z0), rot=(math.radians(90), 0, 0), parent=c.root)

    c = a.comp("mounts", "Forward and aft engine mounts", role="context", explode=(0, 0, -0.5), order=4, grade="D")
    lib.box("fwd_mount", (0.25, 0.5, 0.18), M("in625"), loc=(-1.6, 0, PY_Z0 - 0.08), parent=c.root, bevel=0.01)
    lib.box("aft_mount", (0.30, 0.55, 0.20), M("in625"), loc=(1.4, 0, PY_Z0 - 0.09), parent=c.root, bevel=0.01)
    lib.pipe("thrust_link_l", [(-1.4, -0.18, PY_Z0 - 0.1), (0.2, -0.22, PY_Z0 - 0.35)], 0.025, M("ti64"),
             parent=c.root)
    lib.pipe("thrust_link_r", [(-1.4, 0.18, PY_Z0 - 0.1), (0.2, 0.22, PY_Z0 - 0.35)], 0.025, M("ti64"),
             parent=c.root)

    c = a.comp("fairings", "Forward fairing and aft pylon fairing", role="occluder", explode=(0, 0, 0.6), order=7,
               grade="D")
    lib.lathe("aft_fairing", [(0, 0), (0.30, 0.2), (0.28, 2.2), (0.12, 3.6), (0, 3.7)], M("paint_white"), seg=24,
              loc=(2.6, 0, PY_Z0 + 0.4), rot=(0, math.radians(90), 0), parent=c.root)
    lib.prism("fwd_fairing", [(x0 - 0.9, 0), (x0, 0), (x0, h0), (x0 - 0.3, h0 * 0.6)], PY_W, M("paint_white"),
              loc=(0, PY_W / 2, PY_Z0), rot=(math.radians(90), 0, 0), parent=c.root)

    # anchor on the flange of rib 6, leg along the rib, carrying a harness clamp
    bx = x0 + 0.05 + 6 * (x1 - x0 - 0.1) / 9 + 0.03
    c = a.comp("bracket", "Printed Ti-6Al-4V bracket (anchor)", role="anchor", explode=(0, -0.6, 0.45), order=5,
               grade="C", note="catalog reconstruction; position in the pylon est.")
    lib.import_stl(STL, "bracket", M("ti64"), parent=c.root)
    c.root.location = (bx + 0.06, -0.10, PY_Z0 + 0.021)
    c.root.rotation_euler = (0, 0, math.radians(90))
    c.home = c.root.location.copy()

    c = a.comp("harness", "Harness and clamp", role="context", explode=(0, -0.7, 0.0), order=6, grade="D")
    lib.pipe("harness", [(x0 + 0.3, -0.10, PY_Z0 + 0.075), (bx, -0.10, PY_Z0 + 0.075), (x1 - 0.2, -0.10, PY_Z0 + 0.085)],
             0.012, M("cable"), parent=c.root)
    lib.tube("clamp", 0.017, 0.012, 0.012, M("rubber"), loc=(bx + 0.06, -0.10, PY_Z0 + 0.075),
             rot=(0, math.radians(90), 0), parent=c.root)
    return a


SHOTS = {
    "exploded": dict(az=-118, el=18, fill=0.92, lens=40, ghost=["side_outboard"]),
    "assembly": dict(az0=-120, az1=-95, el0=18, el1=24, lens0=35, lens1=60, end_fill=0.45,
                     ghost_final=["wing", "fairings", "side_outboard", "nacelle", "mounts", "side_inboard", "pylon_box"],
                     ghost_on_arrive=["fairings", "wing"], always_ghost=["side_outboard"], end_az=-105, end_el=32),
}
