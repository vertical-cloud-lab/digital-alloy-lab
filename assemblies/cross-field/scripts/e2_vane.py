"""E2-cooled-vane: the grade C 501F-class row-1 vane (PSM GTOP7, its own nickel superalloy) in its first turbine stage.

Anchor: the rebuilt vane (``assemblies/cross-field/vane``, grade C). Around it: the other 31 vanes of the ring
(grade B for the count and the flow path, EPRI 1011622), and grade D surroundings sized to that flow path: the
transition-duct exits of the 16 cans, the inner casing and outer vane carrier, the row-1 blades on their disc, the
ring segments over the blades and the turbine casing. A camera-side sector is left open.
"""
import math

import lib
from lib import M
import gt

PART_ID = "E2-cooled-vane"
TITLE = "Row-1 cooled vane (501F class, PSM GTOP7, proprietary nickel superalloy) in its first turbine stage"
SYSTEM = ("501F-class first turbine stage: 32 row-1 vanes on stated radii, transition-duct exits, inner casing, "
          "outer vane carrier, row-1 blades and disc, ring segments, casing")
ANCHOR_PHI = math.radians(22.5)     # the last vane before the open sector, seen side-on from the camera


def build():
    a = lib.Asm(PART_ID, TITLE)
    src = gt.vane_mesh()
    src.hide_render = True
    src.hide_viewport = True
    src["is_cutter"] = 1      # template only: not part of any component

    c = a.comp("casing", "Turbine casing (ghosted)", role="occluder", explode=(0, 0, 0), order=0, grade="D")
    gt.ring("casing", 1.16, 1.20, -0.35, 0.55, M("paint_gray"), c.root, seg=128)

    c = a.comp("carrier", "Outer vane carrier", role="occluder", explode=(0, 0, 0.45), order=1, grade="D")
    gt.ring("carrier", gt.R_TIP + 0.03, 1.10, -0.06, 0.18, M("hastx"), c.root, seg=128)
    gt.ring("carrier_flange", 1.09, 1.15, -0.06, -0.03, M("hastx"), c.root, seg=128)

    c = a.comp("inner_casing", "Inner casing (vane support)", role="context", explode=(-0.55, 0, 0), order=2,
               grade="D")
    gt.ring("inner_casing", 0.70, gt.R_HUB - 0.04, -0.06, 0.17, M("hastx"), c.root, seg=128)

    c = a.comp("vanes", "Row-1 vanes (31 more; 32 in all, EPRI 1011622)", role="context", explode=(-0.40, 0, 0),
               order=3, grade="B", note="count and flow path stated (EPRI 1011622); each vane the grade C rebuild")
    for i in range(gt.N_VANES):
        phi = ANCHOR_PHI + 2 * math.pi * i / gt.N_VANES
        if i == 0 or gt.in_cut(phi):
            continue
        lib.instance(src, f"vane{i}", rot=(phi, 0, 0), parent=c.root)

    c = a.comp("ducts", "Transition-duct exits (16 cans)", role="occluder", explode=(-1.0, 0, 0.0), order=4,
               grade="D")
    for k in range(gt.N_CANS):
        phi = ANCHOR_PHI + math.pi / gt.N_VANES + 2 * math.pi * k / gt.N_CANS
        if gt.in_cut(phi):
            continue
        gt.transition_duct(f"duct{k}", M("hastx"), c.root, phi, x0=-0.55, x1=-0.035, n=6, seg=28)

    c = a.comp("rotor", "Row-1 blades and disc", role="context", explode=(0.55, 0, 0), order=5, grade="D")
    blade_root, _ = gt.blade_mesh("blade_src", M("in718"))
    blade_objs = [o for o in blade_root.children]
    for o in blade_objs:
        o.hide_render = True
        o.hide_viewport = True
        o["is_cutter"] = 1
    for i in range(gt.N_BLADES):
        phi = 2 * math.pi * i / gt.N_BLADES
        if gt.in_cut(phi):
            continue
        holder = lib.empty(f"bl{i}", parent=c.root)
        holder.rotation_euler = (phi, 0, 0)
        holder.location = (gt.X_BLADE, 0, 0)
        for o in blade_objs:
            ob = lib.instance(o, f"bl{i}_{o.name}", loc=o.location, rot=o.rotation_euler, parent=holder)
            ob.data.materials.clear()
            ob.data.materials.append(M("in718"))
    gt.ring("disc", 0.40, gt.R_HUB - 0.055, gt.X_BLADE - 0.005, gt.X_BLADE + 0.125, M("steel"), c.root, seg=128)

    c = a.comp("seals", "Ring segments over the blades", role="occluder", explode=(0, 0, 0.40), order=6,
               grade="D")
    gt.ring("ring_segments", gt.R_TIP + 0.004, gt.R_TIP + 0.03, gt.X_BLADE - 0.01, gt.X_BLADE + 0.13,
            M("hastx"), c.root, seg=128)

    c = a.comp("vane", "Printed row-1 vane, nickel superalloy (anchor)", role="anchor", explode=(0, 0, 0.55), order=7,
               grade="C", note="rebuilt here from EPRI 1011622 (flow path, count, Fig. 2-5 section)")
    v = lib.instance(src, "anchor_vane", rot=(ANCHOR_PHI, 0, 0), parent=c.root)
    v.data = src.data.copy()          # its own mesh, so the anchor can be sampled and exported on its own
    # explode radially outward along the anchor's own radius
    c.explode = gt.ang_vec(ANCHOR_PHI, 0.55)
    return a


SHOTS = {
    "exploded": dict(az=-150, el=18, fill=0.9, lens=45, ghost=["casing"], target_offset=(0, 0, 0.0),
                     anchor_az=-140, anchor_el=20),
    "assembly": dict(az0=-150, az1=-125, el0=22, el1=14, lens0=38, lens1=55, end_fill=0.55, end_az=-128, end_el=8,
                     always_ghost=["casing"], ghost_final=["carrier", "ducts", "seals", "inner_casing", "rotor"], end_orbit=10),
}
