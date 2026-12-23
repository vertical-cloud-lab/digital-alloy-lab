"""P3-fuelnozzle: GE LEAP fuel nozzle tip in a LEAP-class annular TAPS combustor.

Anchor mesh: the catalog's LEAP tip (grade D; the Delavan nozzle tip is the FT-1 print proxy). Around it, all
grade D: an annular combustor with 19 fuel nozzles (GE states 19 printed nozzles per LEAP engine), dome and
swirler cups, inner and outer liners, combustor case, fuel manifold and pigtails, the compressor-exit diffuser
and the first-stage turbine nozzle. Radii and lengths are estimates scaled to a LEAP-class core.
"""
import math

import lib
from lib import M

PART_ID = "P3-fuelnozzle"
TITLE = "GE LEAP fuel nozzle tip in a LEAP-class annular combustor"
SYSTEM = "LEAP-class annular TAPS combustor: case, liners, dome, 19 fuel nozzles, manifold, turbine nozzle"
STL = f"{lib.AERO}/ge-leap-fuel-nozzle-tip/ge-leap-fuel-nozzle-tip.stl"
MM = 0.001
N = 19
R_IN, R_OUT = 0.235, 0.335          # liner radii (est.)
R_MID = (R_IN + R_OUT) / 2
R_CASE = 0.40                       # outer combustor case (est.)
L_COMB = 0.24                       # dome to turbine nozzle (est.)
CUT_A0, CUT_A1 = math.radians(-150), math.radians(-30)   # sector removed for the view (toward -Y)


def nozzle_angle(i):
    return math.radians(-90) + 2 * math.pi * i / N


def in_cut(ang):
    a = math.atan2(math.sin(ang), math.cos(ang))
    return CUT_A0 < a < CUT_A1


def sector_cut(ob, r=0.6, z0=-0.4, z1=0.6):
    """Remove the camera-side sector (angles CUT_A0..CUT_A1 about the local Z axis) with a wedge cutter."""
    pts = [(0, 0)] + [(r * math.cos(CUT_A0 + (CUT_A1 - CUT_A0) * i / 8), r * math.sin(CUT_A0 + (CUT_A1 - CUT_A0) * i / 8))
                      for i in range(9)]
    w = lib.prism(ob.name + "_wedge", pts, z1 - z0, None, loc=(0, 0, z0), parent=ob)
    w.hide_render = True
    w.hide_viewport = True
    w["is_cutter"] = 1
    md = ob.modifiers.new("sector", "BOOLEAN")
    md.operation = "DIFFERENCE"
    md.object = w
    md.solver = "EXACT"


def nozzle_body(name, parent, mat, with_tip=True):
    """One fuel nozzle along local Z (tip at z=0 facing +Z): stem up to the case flange at +X radial."""
    stem_top = R_CASE - R_MID + 0.05
    lib.pipe(name + "_stem", [(0, 0, -0.02), (0, 0, -0.05), (0.03, 0, -0.07), (stem_top - 0.03, 0, -0.07),
                              (stem_top, 0, -0.07)], 11 * MM, mat, parent=parent)
    lib.box(name + "_flange", (0.012, 0.06, 0.05), mat, loc=(R_CASE - R_MID + 0.006, 0, -0.07), parent=parent,
            bevel=0.002)
    lib.cyl(name + "_fit1", 5 * MM, 0.035, M("steel"), loc=(stem_top + 0.005, 0.012, -0.07),
            rot=(0, math.radians(90), 0), parent=parent, seg=12)
    lib.cyl(name + "_fit2", 5 * MM, 0.035, M("steel"), loc=(stem_top + 0.005, -0.012, -0.07),
            rot=(0, math.radians(90), 0), parent=parent, seg=12)
    if with_tip:
        lib.lathe(name + "_tip", [(0, -0.008), (0.021, -0.008), (0.021, 0.030), (0.017, 0.030), (0.010, 0.020),
                                  (0.005, 0.028), (0, 0.028)], M("cocr"), parent=parent, seg=24)


def build():
    a = lib.Asm(PART_ID, TITLE)
    # build along Z (flow +Z), then turn so the engine axis lies along X

    c = a.comp("case", "Combustor outer case", role="occluder", explode=(0, 0, 0), order=0, grade="D")
    case = lib.lathe("outer_case", [(R_CASE - 0.01, -0.16), (R_CASE, -0.16), (R_CASE, L_COMB + 0.06),
                                    (R_CASE - 0.01, L_COMB + 0.06), (R_CASE - 0.01, -0.16)], M("in625"), seg=96,
                     parent=c.root)
    sector_cut(case)
    for nm, z in (("case_flange_f", -0.16), ("case_flange_a", L_COMB + 0.05)):
        fl = lib.tube(nm, R_CASE + 0.025, R_CASE - 0.005, 0.012, M("in625"), parent=c.root, z0=z, seg=96)
        sector_cut(fl)

    c = a.comp("inner_case", "Inner case and diffuser", role="context", explode=(0, 0, -0.25), order=1, grade="D")
    ic = lib.lathe("inner_case", [(0.17, -0.20), (0.18, -0.20), (0.18, L_COMB + 0.06), (0.17, L_COMB + 0.06),
                                  (0.17, -0.20)], M("in625"), seg=96, parent=c.root)
    sector_cut(ic)
    dif = lib.lathe("diffuser", [(0.255, -0.20), (0.262, -0.20), (0.27, -0.10), (0.262, -0.10), (0.255, -0.20)],
                    M("ti64"), seg=96, parent=c.root)
    dif2 = lib.lathe("diffuser_o", [(0.305, -0.20), (0.312, -0.20), (0.322, -0.10), (0.315, -0.10), (0.305, -0.20)],
                     M("ti64"), seg=96, parent=c.root)
    sector_cut(dif)
    sector_cut(dif2)

    c = a.comp("liners", "Inner and outer liners (cooled)", role="occluder", explode=(0, 0, 0.30), order=2,
               grade="D")
    lo = lib.lathe("outer_liner", [(R_OUT, 0.0), (R_OUT + 0.004, 0.0), (R_OUT - 0.015, L_COMB), (R_OUT - 0.019, L_COMB),
                                   (R_OUT, 0.0)], M("in625"), seg=96, parent=c.root)
    li = lib.lathe("inner_liner", [(R_IN, 0.0), (R_IN - 0.004, 0.0), (R_IN + 0.012, L_COMB), (R_IN + 0.016, L_COMB),
                                   (R_IN, 0.0)], M("in625"), seg=96, parent=c.root)
    sector_cut(lo)
    sector_cut(li)

    c = a.comp("dome", "Dome with 19 swirler cups", role="context", explode=(0, 0, -0.12), order=3, grade="D")
    dm = lib.tube("dome_plate", R_OUT + 0.004, R_IN - 0.004, 0.008, M("in625"), seg=96, parent=c.root, z0=-0.008)
    sector_cut(dm)
    for i in range(N):
        ang = nozzle_angle(i)
        if in_cut(ang) and i != 0:
            continue
        lib.tube(f"cup{i}", 0.031, 0.022, 0.02, M("cocr"), loc=(R_MID * math.cos(ang), R_MID * math.sin(ang), -0.004),
                 parent=c.root, seg=32)

    c = a.comp("ngv", "First-stage turbine nozzle", role="context", explode=(0, 0, 0.45), order=4, grade="D")
    ring_o = lib.tube("ngv_outer", R_OUT - 0.012, R_OUT - 0.022, 0.05, M("in625"), parent=c.root, z0=L_COMB + 0.005)
    ring_i = lib.tube("ngv_inner", R_IN + 0.025, R_IN + 0.015, 0.05, M("in625"), parent=c.root, z0=L_COMB + 0.005)
    sector_cut(ring_o)
    sector_cut(ring_i)
    for i in range(38):
        ang = 2 * math.pi * i / 38
        if in_cut(ang):
            continue
        lib.box(f"vane{i}", (R_OUT - R_IN - 0.045, 0.004, 0.035), M("in625"),
                loc=(R_MID * math.cos(ang), R_MID * math.sin(ang), L_COMB + 0.03),
                rot=(math.radians(35), 0, ang), parent=c.root)

    c = a.comp("manifold", "Fuel manifold and pigtails", role="context", explode=(0, 0, -0.35), order=5, grade="D")
    man = lib.torus("fuel_manifold", R_CASE + 0.06, 0.009, M("steel"), loc=(0, 0, -0.07), parent=c.root, seg=96)
    for i in range(N):
        ang = nozzle_angle(i)
        r0, r1 = R_CASE + 0.06, R_CASE + 0.03
        lib.pipe(f"pigtail{i}", [(r0 * math.cos(ang), r0 * math.sin(ang), -0.07),
                                 ((r0 + 0.01) * math.cos(ang + 0.05), (r0 + 0.01) * math.sin(ang + 0.05), -0.05),
                                 (r1 * math.cos(ang + 0.02), r1 * math.sin(ang + 0.02), -0.06),
                                 (r1 * math.cos(ang), r1 * math.sin(ang), -0.07)], 3.5 * MM, M("steel"),
                 parent=c.root)

    # 18 other nozzles (simplified tips), and nozzle 0 whose tip is the anchor
    c = a.comp("nozzles", "Fuel nozzle stems and flanges (19)", role="context", explode=(0, 0, 0), order=6,
               grade="D")
    roots = []
    for i in range(N):
        ang = nozzle_angle(i)
        e = lib.empty(f"noz{i}", (R_MID * math.cos(ang), R_MID * math.sin(ang), 0.0), parent=c.root)
        e.rotation_euler = (0, 0, ang)
        nozzle_body(f"noz{i}", e, M("in625"), with_tip=(i != 0))
        roots.append(e)

    c = a.comp("tip", "Printed CoCr fuel nozzle tip (anchor)", role="anchor", explode=(0, 0, -0.30), order=7,
               grade="D", note="catalog reconstruction (D); Delavan tip is the FT-1 proxy")
    lib.import_stl(STL, "leap_tip", M("cocr"), parent=c.root)
    c.root.location = (R_MID * math.cos(nozzle_angle(0)), R_MID * math.sin(nozzle_angle(0)), -0.030)
    c.home = c.root.location.copy()

    a.orient((0, math.radians(90), 0))
    return a


SHOTS = {
    "exploded": dict(az=-70, el=22, fill=0.9, lens=50),
    "assembly": dict(az0=-95, az1=-60, el0=20, el1=26, lens0=40, lens1=80, end_fill=0.5,
                     ghost_final=["case", "liners", "manifold", "inner_case", "ngv", "dome", "nozzles"], ghost_on_arrive=[],
                     end_az=-35, end_el=18),
}
