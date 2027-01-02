"""E1-h2-burner: the Stuttgart micro-tube injector (IN718, grade B) at the center of a hydrogen-ready burner head,
in one can of a 501F-class can-annular combustor, upstream of the row-1 vanes.

Anchor mesh: the energy field thread's grade B reconstruction (PR 618, ``stuttgart-am-micro-injector-porous-pilot``):
19 micro-tubes of 0.8 / 0.4 mm with 342 holes of 250 um, a 5.6 mm tip, 87 mm long, three winglets and a hex
fitting. The source (Stuttgart, E3S Web Conf. 663, 01012, CC BY 4.0) tested it in a single-nozzle rig behind a
6 mm combustor nozzle with an AM porous pilot plate. Here it is drawn as the center injector of a multi-jet burner
face (61 nozzles, the rest simplified), which is how a hydrogen burner built from such injectors would scale up:
that layout, the can, the transition duct and the casing are grade D. The two vanes the duct feeds are E2's
grade C rebuild.
"""
import math

import lib
from lib import M
import gt

PART_ID = "E1-h2-burner"
TITLE = "Stuttgart AM micro-tube injector at the center of a hydrogen-ready burner face, in a 501F-class can"
SYSTEM = ("one can of a 501F-class can-annular combustor: head-end cover, fuel plenum and injector lances, burner "
          "face with 61 jet nozzles and a porous pilot ring, basket, flow sleeve, igniter, transition duct, "
          "two row-1 vanes")
STL = f"{lib.FIELD}/energy/stuttgart-am-micro-injector-porous-pilot/stuttgart-am-micro-injector-porous-pilot.stl"
X0 = gt.X_HEAD           # burner face (hot side)
ZC = gt.R_CAN            # can axis height (the can sits at the top of the ring, phi = 0)
PITCH = 0.026            # est.: nozzle pitch on the burner face
NOZ_R = 0.003            # 6 mm combustor nozzle (stated in the source for its rig)
Y90 = (0, math.radians(90), 0)


def nozzle_sites():
    pts = [(0.0, 0.0)]
    for ring_ in range(1, 5):
        for k in range(6 * ring_):
            side, j = divmod(k, ring_)
            a0 = math.radians(60 * side)
            a1 = math.radians(60 * (side + 1))
            p0 = (ring_ * PITCH * math.cos(a0), ring_ * PITCH * math.sin(a0))
            p1 = (ring_ * PITCH * math.cos(a1), ring_ * PITCH * math.sin(a1))
            t = j / ring_
            pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t))
    return pts


def build():
    a = lib.Asm(PART_ID, TITLE)
    sites = nozzle_sites()

    c = a.comp("casing", "Combustor casing (ghosted)", role="occluder", explode=(0, 0, 0), order=0, grade="D")
    lib.tube("casing_shell", 0.36, 0.35, 1.25, M("paint_gray"), loc=(X0 - 0.30, 0, ZC), rot=Y90, parent=c.root, seg=64)

    c = a.comp("cover", "Head-end cover and fuel inlets", role="context", explode=(-0.60, 0, 0), order=1, grade="D")
    lib.cyl("cover_plate", 0.21, 0.035, M("steel"), loc=(X0 - 0.215, 0, ZC), rot=Y90, parent=c.root, seg=64)
    for k, ang in enumerate((40, 140)):
        y, z = 0.12 * math.cos(math.radians(ang)), 0.12 * math.sin(math.radians(ang))
        lib.pipe(f"fuel_in{k}", [(X0 - 0.215, y, ZC + z), (X0 - 0.30, y, ZC + z), (X0 - 0.36, y * 1.4, ZC + z + 0.08),
                                 (X0 - 0.36, y * 1.6, ZC + z + 0.25)], 0.012, M("steel"), parent=c.root)

    c = a.comp("lances", "Fuel plenum and 60 injector lances (simplified)", role="context", explode=(-0.40, 0, 0),
               order=2, grade="D")
    lib.cyl("fuel_plenum", 0.15, 0.03, M("in718"), loc=(X0 - 0.17, 0, ZC), rot=Y90, parent=c.root, seg=64)
    lance = lib.lathe("lance_src", [(0, -0.087), (0.0055, -0.087), (0.0055, -0.076), (0.0039, -0.072),
                                    (0.0016, -0.068), (0.0016, -0.006), (0.0028, -0.004), (0.0028, 0.0), (0, 0.0)],
                      M("in718"), seg=16)
    lance.hide_render = True
    lance.hide_viewport = True
    lance["is_cutter"] = 1
    for i, (u, v) in enumerate(sites[1:], 1):
        lib.instance(lance, f"lance{i}", loc=(X0, u, ZC + v), rot=Y90, parent=c.root)

    c = a.comp("face", "Burner face: 61 nozzles of 6 mm, porous pilot ring", role="occluder", explode=(-0.16, 0, 0),
               order=3, grade="D", note="6 mm nozzle stated for the source's rig; the multi-jet layout is plausible")
    plate = lib.cyl("face_plate", gt.CAN_R - 0.002, 0.014, M("hastx"), loc=(X0 - 0.014, 0, ZC), rot=Y90,
                    parent=c.root, seg=96)
    hole = lib.cyl("face_hole", NOZ_R, 0.05, None, loc=(X0 - 0.03, 0, ZC), rot=Y90, parent=plate, seg=32)
    hole.parent = c.root
    hole.hide_render = True
    hole.hide_viewport = True
    hole["is_cutter"] = 1
    md = plate.modifiers.new("center_hole", "BOOLEAN")
    md.operation = "DIFFERENCE"
    md.object = hole
    md.solver = "EXACT"
    ring_src = lib.tube("nozzle_ring_src", NOZ_R + 0.0015, NOZ_R, 0.004, M("hastx"), seg=24)
    bore_src = lib.cyl("nozzle_bore_src", NOZ_R, 0.001, M("paint_dark"), seg=24)
    for o in (ring_src, bore_src):
        o.hide_render = True
        o.hide_viewport = True
        o["is_cutter"] = 1
    for i, (u, v) in enumerate(sites):
        lib.instance(ring_src, f"noz{i}", loc=(X0 - 0.002, u, ZC + v), rot=Y90, parent=c.root)
        if i:
            lib.instance(bore_src, f"bore{i}", loc=(X0 + 0.0005, u, ZC + v), rot=Y90, parent=c.root)
    lib.tube("pilot_ring", 0.016, NOZ_R + 0.0016, 0.003, M("oxide"), loc=(X0 - 0.0015, 0, ZC), rot=Y90,
             parent=c.root, seg=48)

    c = a.comp("liner", "Basket (liner) with cooling rings", role="occluder", explode=(0, 0, 0.42), order=4,
               grade="D")
    gt.can("can", M("hastx"), M("in625"), c.root, 0.0, with_sleeve=False)

    c = a.comp("sleeve", "Flow sleeve", role="occluder", explode=(0, 0, 0.70), order=5, grade="D")
    lib.tube("sleeve", gt.CAN_R + 0.045, gt.CAN_R + 0.040, 0.55, M("in625"), loc=(X0 + 0.06, 0, ZC), rot=Y90,
             parent=c.root, seg=64)

    c = a.comp("igniter", "Spark igniter and crossfire tubes", role="context", explode=(0, 0, 0.95), order=6,
               grade="D")
    lib.cyl("igniter", 0.009, 0.24, M("steel"), loc=(X0 + 0.09, 0, ZC + gt.CAN_R - 0.005), parent=c.root, seg=16)
    for sy in (-1, 1):
        lib.cyl(f"crossfire{sy}", 0.018, 0.10, M("in625"), loc=(X0 + 0.16, sy * (gt.CAN_R + 0.002), ZC),
                rot=(math.radians(-90 * sy), 0, 0), parent=c.root, seg=24)

    c = a.comp("duct", "Transition duct to the turbine", role="occluder", explode=(0.0, 0, -0.30), order=7,
               grade="D")
    gt.transition_duct("duct", M("hastx"), c.root, 0.0, n=12, seg=40)

    c = a.comp("vanes", "Row-1 vanes fed by this can (E2's grade C rebuild)", role="context",
               explode=(0.55, 0, -0.15), order=8, grade="C")
    src = gt.vane_mesh()
    src.hide_render = True
    src.hide_viewport = True
    src["is_cutter"] = 1
    for k in (-1, 0, 1, 2):
        lib.instance(src, f"vane{k}", rot=(-math.pi / gt.N_VANES + k * 2 * math.pi / gt.N_VANES, 0, 0),
                     parent=c.root)

    c = a.comp("injector", "Printed IN718 micro-tube injector (anchor)", role="anchor", explode=(-0.26, 0, 0.13),
               order=9, grade="B", note="energy field thread's grade B reconstruction (PR 618)")
    lib.import_stl(STL, "micro_injector", M("in718"), parent=c.root, smooth_angle=30)
    c.root.location = (X0 - 0.087 + 0.0005, 0, ZC)
    c.root.rotation_euler = Y90
    c.home = c.root.location.copy()
    return a


SHOTS = {
    "exploded": dict(az=-125, el=20, fill=0.92, lens=45, ghost=["casing"], anchor_az=-60, anchor_el=18),
    "assembly": dict(az0=-110, az1=-70, el0=20, el1=14, lens0=40, lens1=90, end_fill=0.75, end_az=-35, end_el=18,
                     always_ghost=["casing"], ghost_final=["liner", "sleeve", "face", "duct", "igniter", "lances",
                                                           "cover"],
                     ignore_fit=["vanes"], end_orbit=10),
}
