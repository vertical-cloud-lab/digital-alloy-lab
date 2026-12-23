"""N2-irradiation-capsule: ORNL's LPBF 316H HFIR rabbit capsule (grade B) in the hydraulic tube at the center of the
High Flux Isotope Reactor's flux trap.

Anchor mesh: the nuclear-fission field thread's grade B reconstruction (PR 589, ``ornl-lpbf-316h-hfir-rabbit-
irradiation-capsule``: 64 mm long, 11 mm OD, 0.55 mm wall, two printed end caps; ORNL's public qualification report,
OSTI 2588255). Inside it: a specimen holder of the stated 9.15 mm OD (same report) with four miniature bend bars
(grade D sizes). Around it, grade D from ORNL's public description of HFIR (sizes approximate): a stack of nine
rabbits in the hydraulic tube, the flux-trap target basket, the inner and outer fuel elements (171 and 369 involute
plates, drawn as thin plates), the control cylinder and the beryllium reflector, with a sector cut toward the camera.
"""
import math

import lib
from lib import M

PART_ID = "N2-irradiation-capsule"
TITLE = "ORNL LPBF 316H rabbit capsule in HFIR's hydraulic tube, at the center of the flux trap"
SYSTEM = ("HFIR core (approximate public sizes): beryllium reflector, control cylinder, outer and inner fuel "
          "elements, flux-trap target basket, hydraulic tube with nine rabbits, the capsule's specimen holder")
STL = (f"{lib.FIELD}/nuclear-fission/ornl-lpbf-316h-hfir-rabbit-irradiation-capsule/"
       "ornl-lpbf-316h-hfir-rabbit-irradiation-capsule.stl")
H_CORE = 0.61            # est.: about 2 ft tall
H_FUEL = 0.508           # est.: 20 in active fuel height
R_TRAP = 0.0635          # est.: 5 in flux trap
CAP_L = 0.064            # stated (S6 in the field file)
GAP = math.radians(110)  # open sector width toward the camera
ROT = math.radians(-120)  # where the open sector starts (about Z)


def ring(name, r0, r1, z0, z1, mat, parent, seg=96):
    ob = lib.lathe(name, [(r0, z0), (r1, z0), (r1, z1), (r0, z1), (r0, z0)], mat, seg=seg,
                   angle=2 * math.pi - GAP, parent=parent)
    ob.rotation_euler = (0, 0, ROT + GAP)
    return ob


def in_gap(theta):
    a = (theta - ROT) % (2 * math.pi)
    return a < GAP


def plates(name, n, r0, r1, mat, parent):
    """n thin fuel plates between r0 and r1, each leaning like an involute (drawn straight, D)."""
    src = lib.box(name + "_src", (r1 - r0, 0.00127, H_FUEL), mat)
    src.hide_render = True
    src.hide_viewport = True
    src["is_cutter"] = 1
    lean = math.radians(38)
    for k in range(n):
        th = 2 * math.pi * k / n
        if in_gap(th):
            continue
        rm = (r0 + r1) / 2
        lib.instance(src, f"{name}{k}", loc=(rm * math.cos(th), rm * math.sin(th), 0), rot=(0, 0, th + lean),
                     parent=parent)


def build():
    a = lib.Asm(PART_ID, TITLE)
    zb = -H_CORE / 2
    c = a.comp("reflector", "Beryllium reflector (ghosted)", role="occluder", explode=(0, 0, 0), order=0, grade="D")
    ring("reflector", 0.222, 0.42, zb, -zb, M("beryllium"), c.root, seg=128)
    c = a.comp("control", "Control cylinder", role="occluder", explode=(0, 0, -0.40), order=1, grade="D")
    ring("control", 0.196, 0.212, zb - 0.05, -zb + 0.05, M("paint_dark"), c.root, seg=128)
    c = a.comp("ofe", "Outer fuel element (369 plates)", role="occluder", explode=(0, 0, 0.42), order=2, grade="D")
    ring("ofe_outer", 0.187, 0.190, zb, -zb, M("alu"), c.root, seg=128)
    ring("ofe_inner", 0.143, 0.146, zb, -zb, M("alu"), c.root, seg=128)
    plates("ofe_plate", 369, 0.146, 0.187, M("fuel_plate"), c.root)
    c = a.comp("ife", "Inner fuel element (171 plates)", role="occluder", explode=(0, 0, 0.78), order=3, grade="D")
    ring("ife_outer", 0.131, 0.134, zb, -zb, M("alu"), c.root, seg=96)
    ring("ife_inner", 0.0715, 0.0745, zb, -zb, M("alu"), c.root, seg=96)
    plates("ife_plate", 171, 0.0745, 0.131, M("fuel_plate"), c.root)
    c = a.comp("basket", "Flux-trap target basket", role="occluder", explode=(0, 0, -0.75), order=4, grade="D")
    ring("basket_wall", R_TRAP - 0.003, R_TRAP, zb - 0.02, -zb + 0.02, M("alu"), c.root, seg=96)
    for k in range(18):
        th = 2 * math.pi * k / 18
        if in_gap(th):
            continue
        lib.tube(f"target{k}", 0.0085, 0.0075, H_CORE - 0.02, M("alu"),
                 loc=(0.045 * math.cos(th), 0.045 * math.sin(th), zb + 0.01), parent=c.root, seg=16)
    for k in range(6):
        th = 2 * math.pi * k / 6 + 0.3
        if in_gap(th):
            continue
        lib.tube(f"target_in{k}", 0.0085, 0.0075, H_CORE - 0.02, M("alu"),
                 loc=(0.024 * math.cos(th), 0.024 * math.sin(th), zb + 0.01), parent=c.root, seg=16)
    c = a.comp("ht", "Hydraulic tube", role="occluder", explode=(0, 0, 1.05), order=5, grade="D")
    # cut like the rings around it, so the capsule is seen through the open sector rather than through a ghost
    ring("ht_tube", 0.0064, 0.0080, zb - 0.1, zb + 0.2 + H_CORE, M("alu"), c.root, seg=48)
    c = a.comp("rabbits", "Eight more rabbits in the stack", role="context", explode=(0, 0.0, 0.0), order=6,
               grade="B", note="same capsule mesh; stack of nine (est.)")
    src = lib.import_stl(STL, "rabbit_src", M("ss316"), smooth_angle=30)
    lib.recenter(src)
    src.hide_render = True
    src.hide_viewport = True
    src["is_cutter"] = 1
    z0 = -4 * (CAP_L + 0.0005)
    for k in range(9):
        if k == 4:
            continue
        lib.instance(src, f"rabbit{k}", loc=(0, 0, z0 + k * (CAP_L + 0.0005)), rot=(0, math.radians(-90), 0),
                     parent=c.root)
    c = a.comp("holder", "Specimen holder (9.15 mm OD) and four bend bars", role="context",
               explode=(0, -0.10, 0.03), order=7, grade="D", note="holder OD stated in ORNL's report; bars plausible")
    lib.cyl("holder", 0.004575, 0.052, M("ss316"), loc=(0, 0, -0.026), parent=c.root, seg=24)
    for k in range(4):
        th = math.pi / 4 + k * math.pi / 2
        lib.box(f"bendbar{k}", (0.0018, 0.0018, 0.045), M("oxide"),
                loc=(0.0028 * math.cos(th), 0.0028 * math.sin(th), 0.0), parent=c.root)
    c = a.comp("capsule", "Printed 316H rabbit capsule (anchor)", role="anchor", explode=(0, -0.10, 0.10), order=8,
               grade="B", note="field thread's grade B reconstruction (PR 589)")
    cap = lib.import_stl(STL, "capsule", M("ss316"), parent=c.root, smooth_angle=30)
    lib.recenter(cap)
    cap.rotation_euler = (0, math.radians(-90), 0)
    return a


SHOTS = {
    "exploded": dict(az=-55, el=22, fill=0.92, lens=40, ghost=["reflector"], anchor_az=-60, anchor_el=20),
    "assembly": dict(az0=-60, az1=-45, el0=26, el1=12, lens0=35, lens1=90, end_fill=0.55, end_az=-58, end_el=10,
                     always_ghost=["reflector"], ghost_final=["control", "ofe", "ife", "basket", "ht", "holder"],
                     end_orbit=8),
}
