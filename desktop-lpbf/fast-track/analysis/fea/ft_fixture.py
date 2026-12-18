"""The fast-track gantry on its real fixturing (#409): round 3's bolted-joint gantry model (ft_joints.py) with the
estimated foot springs replaced by what holds the frame down, and the bench under it.

What is modeled (CalculiX, C3D10, modal):

- the gantry as ft_joints builds it from the CAD (FT-1, P['gantry'] = g3), with or without round 3's two portal
  diagonals (g4b: the lower front one and the back one), each member meshed on its own and each joint a pair of
  rigid patches on 3 translational + 3 rotational springs (single 30-4302 brackets 3 kN m/rad, 20 kN/mm; stiffened
  brace ends 100 kN m/rad, 100 kN/mm), the head and lens one rigid body with their inertia;
- the base frame the box and the back posts stand on (2 base rails, 2 cross members, 4 support posts, 2 support
  rails, all 30-3030), which round 3 left out (its back posts' feet were fixed at the support rail): every joint a
  single 30-4302 bracket, the back posts on the back support rail through one;
- the front posts' 5/8 in. foot plates (ef_fixture.FOOT), each post joined to its plate as a stiffened joint (the M12
  end screw pulled down and two 30-4302 brackets); the plates bonded to the bench top over their footprint (four
  preloaded M8 through-bolts keep the interface closed at these amplitudes; 'bolts only' ties just the washers'
  footprints, for the case where the plate rocks on a high spot);
- the base rails held to the top by three M6 bolts each (ef_fixture.BASE_BOLTS_DX), each a patch joint; the cross
  members rest on the top unfastened (no tie);
- the box and what is in it (15 kg) as a rigid body on its four M6 bolts in the support rails;
- the bench (ef_fixture.BENCH): a 1-3/4 in. maple top (orthotropic, the Wood Handbook's sugar maple), its legs and top
  and lower rails as steel members of equal bending stiffness, bonded to the top (welded frame, top screwed down:
  bonded is the stiff end); the laser (50 kg), the cabinet on its stand (43.6 kg, #408's inventory, at its center of
  mass), the PC (10 kg), the gas panel (6 kg) and the O2 analyzer (6 kg) as rigid masses on their footprints;
- the floor: each leg on a leveling foot (pinned, 19 kN/mm sideways from the 1/2-13 stud's bending), or anchored
  (B7: a clip and a 3/8 in. Titen HD at each leg; 100 kN/mm, 3 kN m/rad, est.), or anchored and tied to the wall at
  the back;
- the options for decision 9: the base frame's eight 30-2565 knee braces (B10, basebrace), every base and back-post
  joint doubled, every frame joint welded or doweled (joints='rigid': 1e9 N mm/rad and 1e6 N/mm, ten times the
  doubled bracket; 1e10 left SPOOLES a spurious 0 Hz mode), the frame in steel (mat='steel'), and a 3/4 in. aluminum
  or 1-2 in. steel plate set into the bench top under the machine (mplate, mplate_mat);
- decision 9's stand (#494, floor='pedestal'): a welded steel pedestal from the slab up under the bench top, under the
  machine's footprint (PED): a 1 in. steel plate bonded under the maple (the machine's foot plates and hold-downs bolt
  through the maple into it), four 3 x 3 x 1/4 in. square tube legs on anchored base plates, and an X of 2 x 2 x 1/4 in.
  angles in each of its four faces (axial springs, SPRINGA, their mass at their ends); the bench's own legs anchored
  (B7) as in 'anchor'.

Each mode is classified by how far the focused spot moves relative to the bed: the head (a rigid body) and the box
(a rigid body) are each followed to the build plate's center, and their difference is the spot's error, as a share
of the larger of the two motions (0: they move together; 2: equal and opposite). A mode in which the whole bench sways
carries the head and the bed together and moves the spot little; the 60 Hz minimum is for the modes that move them
apart. The summary plots every mode with its share; 'first' is the first in which the spot moves by half or more
(SB_HALF), because the bench cases have modes at 0.2-0.3 that sit on any lower line.

Run:  cd <repo> && OMP_NUM_THREADS=4 /tmp/venv/bin/python desktop-lpbf/fast-track/analysis/fea/ft_fixture.py <cmd>
  run <case> [hmax] [hbench]   one case from CASES (hmax: the frame's mesh, default 12; hbench: the bench's, 25)
  all [hmax] [hbench]          every case in CASES
  runs <hmax> <hbench> <case...>  several cases in one process
  summary                      struct-fixture-summary.png from struct-fixture.json
  tables                       fixturing.md's gantry table and mesh check, in Markdown, from struct-fixture.json
  plot <case> <mode> [hmax] [hbench]  a mode shape from the run's .frd (needs the run's scratch files; xvfb-run -a)
Scratch: /tmp/r4-fixture (env FT_STRUCT_RUN); results: analysis/out/fea/struct-fixture.json.
"""
from __future__ import annotations

import hashlib
import json
import pickle
import math
import os
import pathlib
import sys
import time

os.environ.setdefault("FT_STRUCT_RUN", "/tmp/r4-fixture/struct")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402
import cadquery as cq  # noqa: E402
import ft_struct as S  # noqa: E402
import ft_joints as J  # noqa: E402

M, P = S.M, S.P
FIX = M.FIX
_build = M.build
_cache = {}


def _build_cached(state, *a, **k):
    key = (state, a, tuple(sorted(k.items())))
    if key not in _cache:
        _cache[key] = _build(state, *a, **k)
    return _cache[key]


M.build = _build_cached
OUT = S.OUT
RUN = S.RUN
JSON = OUT / "struct-fixture.json"

KR_MID, KT_MID = 3.0e6, 2.0e4         # a single 30-4302 bracket (round 3's middle estimate), N mm/rad and N/mm
KR_STIFF, KT_STIFF = 1.0e8, 1.0e5     # a stiffened joint: two brackets or a doweled end plate (round 3)
BOX_KG, BOX_BOLT_KT = 15.0, 1.0e4     # the box with its deck, stages, bed and window (est.); an M6 in 1.9 mm sheet
LEVELER_KT = 1.9e4                    # a 1/2-13 leveling foot's stud, 25 mm out, pinned at its swivel pad (3EI/L^3)
ANCHOR_KT, ANCHOR_KR = 1.0e5, 3.0e6   # a leg's foot plate on two 3/8 in. concrete anchors (est.)
WALL_KT = 5.0e3                       # each wall tie (a steel angle and a 3/8 in. anchor), along y (est.)

# Rigid masses on the bench top: name -> (kg, footprint (x0, x1, y0, y1) or a list of them, center of mass z above the
# top, or its (x, y, z above the top))
EQUIP = {
    "laser (IPG YLR-400-SM, 6U)": (50.0, (-837.7, -389.7, -127.0, 367.0), 133.0),
    # #408's inventory (cabinet.md, FT-1 layout): 40.1 kg + 1.5 kg of wiring, its center of mass at x 513, y 106,
    # 710 mm over the top; the two-upright stand about 2 kg more (est.). Since the merge with #408 (#408 x #409) it
    # stands on #408's table too, every post on a B9 plate: 1.7 kg of table (ft_cabinet's beams) and 2.3 kg of plates,
    # brackets and bolts (est.), low down. Its footprint is the uprights' two plates, as before the merge: a rigid mass
    # locks the bench top under its whole footprint, and the table's bolted T-slot frame doesn't lock its four plates
    # together. Cases with cab4=True tie all four plates (EQUIP_CAB4) instead, as an upper bound.
    "control cabinet on its stand": (47.6, [(310.0, 439.0, -148.8, -58.8), (310.0, 439.0, 308.4, 398.4)],
                                     (514.8, 105.5, 643.2)),
    "PC with the RTC4": (10.0, (470.0, 624.0, -30.0, 262.0), 160.0),
    "gas panel": (6.0, (-740.0, -400.0, -300.0, -243.6), 230.0),
    "trace O2 analyzer (Alpha Omega 3000)": (6.0, (-139.8, 19.8, 265.0, 356.4), 120.0),
}
# the cabinet's entry before the merge with #408 (43.6 kg on #408's 6 mm plates' strip): cases with cab_pre=True, to
# tell the cabinet's part in the merged runs' changes from the rest of the merge's
EQUIP_CAB_PRE = (43.6, (377.0, 467.0, -134.0, 383.0), (513.0, 106.0, 690.0))
# the cabinet's four B9 plates (ft_electrical STAND_PLATE, LEG_PLATE): the uprights' two and the table's legs' two
EQUIP_CAB4 = [(310.0, 439.0, -148.8, -58.8), (310.0, 439.0, 308.4, 398.4), (592.5, 721.5, -288.0, -198.0),
              (592.5, 721.5, 370.0, 460.0)]

CASES = {
    # name: gantry variant (None = g3 as drawn), foot tie ('plate' or 'bolts'), floor ('level', 'anchor', 'wall'),
    #       frame joint stiffness (brace ends), base frame joints, back posts on the support rail
    "g3_level": dict(variant=None, tie="plate", floor="level", braces="mid", base="mid", backpost="mid"),
    "g4b_level": dict(variant="front_lower_back_g4b", tie="plate", floor="level", braces="stiff", base="mid", backpost="mid"),
    "g4b_anchor": dict(variant="front_lower_back_g4b", tie="plate", floor="anchor", braces="stiff", base="mid", backpost="mid"),
    "g4b_wall": dict(variant="front_lower_back_g4b", tie="plate", floor="wall", braces="stiff", base="mid", backpost="mid"),
    "g4b_wall_bolts": dict(variant="front_lower_back_g4b", tie="bolts", floor="wall", braces="stiff", base="mid", backpost="mid"),
    "g4b_wall_base_stiff": dict(variant="front_lower_back_g4b", tie="plate", floor="wall", braces="stiff", base="stiff",
                                backpost="stiff"),
    "g3_wall": dict(variant=None, tie="plate", floor="wall", braces="mid", base="mid", backpost="mid"),
    # the bench taken out: the foot plates and bolt patches fixed (as round 3's 'feet fixed', but on the real base frame)
    "g4b_rigid_bench_base_stiff": dict(variant="front_lower_back_g4b", tie="plate", floor="rigid_top", braces="stiff",
                                       base="stiff", backpost="stiff"),
    # the #409 fix for the base frame: knee braces at the four support posts, every base joint and the back posts'
    # joints stiffened (two brackets or doweled end plates)
    "g4b_rigid_bench_fix": dict(variant="front_lower_back_g4b", tie="plate", floor="rigid_top", braces="stiff", base="stiff",
                                backpost="stiff", basebrace="stiff"),
    "g4b_anchor_fix": dict(variant="front_lower_back_g4b", tie="plate", floor="anchor", braces="stiff", base="stiff",
                           backpost="stiff", basebrace="stiff"),
    "g4b_wall_fix": dict(variant="front_lower_back_g4b", tie="plate", floor="wall", braces="stiff", base="stiff",
                         backpost="stiff", basebrace="stiff"),
    "g4b_rigid_bench_rigidjoints": dict(variant="front_lower_back_g4b", tie="plate", floor="rigid_top", braces="stiff",
                                        base="stiff", backpost="stiff", basebrace="stiff", joints="rigid"),
    "g4b_rigid_bench_steel": dict(variant="front_lower_back_g4b", tie="plate", floor="rigid_top", braces="stiff",
                                  base="stiff", backpost="stiff", basebrace="stiff", joints="rigid", mat="steel"),
    "g4b_anchor_fix_plate": dict(variant="front_lower_back_g4b", tie="plate", floor="anchor", braces="stiff", base="stiff",
                                 backpost="stiff", basebrace="stiff", mplate=19.05),
    "g4b_anchor_rigidjoints_plate": dict(variant="front_lower_back_g4b", tie="plate", floor="anchor", braces="stiff",
                                         base="stiff", backpost="stiff", basebrace="stiff", joints="rigid", mplate=19.05),
    # the T-slot fix as the CAD draws it: the eight 30-2565 knee braces (one M8 an end: single-bracket springs), the
    # base frame's and the back posts' joints as they are (one bracket each)
    "g4b_rigid_bench_braces": dict(variant="front_lower_back_g4b", tie="plate", floor="rigid_top", braces="stiff",
                                   base="mid", backpost="mid", basebrace="mid"),
    "g4b_anchor_braces": dict(variant="front_lower_back_g4b", tie="plate", floor="anchor", braces="stiff", base="mid",
                              backpost="mid", basebrace="mid"),
    # decision 9's other branch: every frame joint welded or doweled, on a machine stand with a 1 in. steel top
    "g4b_anchor_rigid_steelplate": dict(variant="front_lower_back_g4b", tie="plate", floor="anchor", braces="stiff",
                                        base="stiff", backpost="stiff", basebrace="stiff", joints="rigid", mplate=25.4,
                                        mplate_mat="steel"),
    # decision 9's welded branch in steel: every frame member steel, every joint welded, on the 1 in. (and a 2 in.)
    # steel plate in the anchored bench
    "g4b_anchor_steel_steelplate": dict(variant="front_lower_back_g4b", tie="plate", floor="anchor", braces="stiff",
                                        base="stiff", backpost="stiff", basebrace="stiff", joints="rigid", mat="steel",
                                        mplate=25.4, mplate_mat="steel"),
    "g4b_anchor_steel_steelplate50": dict(variant="front_lower_back_g4b", tie="plate", floor="anchor", braces="stiff",
                                          base="stiff", backpost="stiff", basebrace="stiff", joints="rigid", mat="steel",
                                          mplate=50.8, mplate_mat="steel"),
    "g4b_rigid_bench": dict(variant="front_lower_back_g4b", tie="plate", floor="rigid_top", braces="stiff", base="mid",
                            backpost="mid"),
    # the design as drawn with MK-09's real 10.37 kg (README's still-open item; #362's pivoted braces still not modeled)
    "g4b_anchor_braces_mk09": dict(variant="front_lower_back_g4b", tie="plate", floor="anchor", braces="stiff", base="mid",
                                   backpost="mid", basebrace="mid", mk09=True),
    # the design as drawn with the cabinet's mass locking all four of its stand's B9 plates together (an upper bound)
    "g4b_anchor_braces_cab4": dict(variant="front_lower_back_g4b", tie="plate", floor="anchor", braces="stiff",
                                   base="mid", backpost="mid", basebrace="mid", cab4=True),
    # the same with the cabinet as the runs before the merge had it (EQUIP_CAB_PRE)
    "g4b_anchor_braces_cabpre": dict(variant="front_lower_back_g4b", tie="plate", floor="anchor", braces="stiff",
                                     base="mid", backpost="mid", basebrace="mid", cab_pre=True),
    "g4b_rigid_bench_braces_mk09": dict(variant="front_lower_back_g4b", tie="plate", floor="rigid_top", braces="stiff",
                                        base="mid", backpost="mid", basebrace="mid", mk09=True),
    "g4b_rigid_bench_steel_mk09": dict(variant="front_lower_back_g4b", tie="plate", floor="rigid_top", braces="stiff",
                                       base="stiff", backpost="stiff", basebrace="stiff", joints="rigid", mat="steel",
                                       mk09=True),
    # decision 9's fix, priced and modeled (#494): the machine on a welded steel pedestal (PED) under the bench top, the
    # bench anchored as drawn. The frame as drawn (T-slot, B10), welded or doweled aluminum, and welded steel, each with
    # MK-09 at 7.14 kg and at its real 10.37 kg
    "g4b_pedestal_braces": dict(variant="front_lower_back_g4b", tie="plate", floor="pedestal", braces="stiff", base="mid",
                                backpost="mid", basebrace="mid"),
    "g4b_pedestal_braces_mk09": dict(variant="front_lower_back_g4b", tie="plate", floor="pedestal", braces="stiff",
                                     base="mid", backpost="mid", basebrace="mid", mk09=True),
    "g4b_pedestal_rigidjoints": dict(variant="front_lower_back_g4b", tie="plate", floor="pedestal", braces="stiff",
                                     base="stiff", backpost="stiff", basebrace="stiff", joints="rigid"),
    "g4b_pedestal_steel": dict(variant="front_lower_back_g4b", tie="plate", floor="pedestal", braces="stiff", base="stiff",
                               backpost="stiff", basebrace="stiff", joints="rigid", mat="steel"),
    "g4b_pedestal_steel_mk09": dict(variant="front_lower_back_g4b", tie="plate", floor="pedestal", braces="stiff",
                                    base="stiff", backpost="stiff", basebrace="stiff", joints="rigid", mat="steel",
                                    mk09=True),
}


# --------------------------------------------------------------------------------------------
# geometry
# --------------------------------------------------------------------------------------------
def tube3(bb, t, axis):
    """Square or rectangular tube over a bounding box, open along axis (x, y or z)."""
    x0, x1, y0, y1, z0, z1 = bb
    b = cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))
    if axis == "x":
        h = cq.Solid.makeBox(x1 - x0 + 2, y1 - y0 - 2 * t, z1 - z0 - 2 * t, cq.Vector(x0 - 1, y0 + t, z0 + t))
    elif axis == "y":
        h = cq.Solid.makeBox(x1 - x0 - 2 * t, y1 - y0 + 2, z1 - z0 - 2 * t, cq.Vector(x0 + t, y0 - 1, z0 + t))
    else:
        h = cq.Solid.makeBox(x1 - x0 - 2 * t, y1 - y0 - 2 * t, z1 - z0 + 2, cq.Vector(x0 + t, y0 + t, z0 - 1))
    return b.cut(h)


def eq_bar(m, steel, z_top=None, legs_xy=None):
    """A bench member (x0, x1, y0, y1, z0, z1, wall, axis) as a solid bar with the tube's bending stiffness about both
    axes (a_e b_e^3 / 12 = I_a, b_e a_e^3 / 12 = I_b) and its mass (density scaled by the areas). The bars must still
    meet: a top rail keeps its top face on the bench top's underside (z_top), and rails run on into the legs' centers."""
    x0, x1, y0, y1, z0, z1, t, ax = m
    a, b = {"x": (y1 - y0, z1 - z0), "y": (x1 - x0, z1 - z0), "z": (x1 - x0, y1 - y0)}[ax]
    Ia = (a * b ** 3 - (a - 2 * t) * (b - 2 * t) ** 3) / 12.0          # bending in the b direction
    Ib = (b * a ** 3 - (b - 2 * t) * (a - 2 * t) ** 3) / 12.0          # bending in the a direction
    r = (Ib / Ia) ** 0.5                                                # a_e / b_e
    b_e = (12.0 * Ia / r) ** 0.25
    a_e = r * b_e
    A_tube = a * b - (a - 2 * t) * (b - 2 * t)
    mat = dict(steel, rho=steel["rho"] * A_tube / (a_e * b_e))
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    if z_top is not None:
        cz = z_top - b_e / 2
    if ax == "x":
        if legs_xy:
            x0, x1 = min(p[0] for p in legs_xy), max(p[0] for p in legs_xy)
        bb = (x0, x1, cy - a_e / 2, cy + a_e / 2, cz - b_e / 2, cz + b_e / 2)
    elif ax == "y":
        if legs_xy:
            y0, y1 = min(p[1] for p in legs_xy), max(p[1] for p in legs_xy)
        bb = (cx - a_e / 2, cx + a_e / 2, y0, y1, cz - b_e / 2, cz + b_e / 2)
    else:
        bb = (cx - a_e / 2, cx + a_e / 2, cy - b_e / 2, cy + b_e / 2, z0, z1)
    return bb, mat, ax


MPLATE_XY = (-375.0, 320.0, -248.0, 205.0)   # under the front-post foot plates and the base frame, 12 mm over each

# Decision 9's stand (#494): a welded steel pedestal under the bench top, under the machine (install/bench-stiffness.md).
# The plate over MPLATE_XY's footprint, 1 in. A36 under the maple's underside; a 3 x 3 x 1/4 in. A500 square tube leg
# under each corner, its outer faces PED['leg_in'] in from the plate's edges, on a 1/2 in. base plate with two 1/2 in.
# Titen HD; an X of 2 x 2 x 1/4 in. A36 angles in each face, each end 60 mm from the leg's end (welded gussets). The legs'
# feet: ANCHOR_KT and PED['anchor_kr'] (a 6 x 6 x 1/2 in. base plate on two anchors, est.).
PED = dict(xy=MPLATE_XY, plate_t=25.4, leg=(76.2, 6.35), leg_in=10.0, base_t=12.7, end=60.0,
           brace_A=605.0, brace_kg_m=4.75, anchor_kr=1.0e7)


def ped_legs(zb):
    """The pedestal's four legs (x0, x1, y0, y1, z0, z1, wall, 'z'): from the base plates up to the plate's underside."""
    x0, x1, y0, y1 = PED["xy"]
    s, t = PED["leg"]
    li = PED["leg_in"]
    zf = zb - FIX.BENCH["height"]
    z0, z1 = zf + PED["base_t"], zb - FIX.BENCH["top_t"] - PED["plate_t"]
    return [(xa, xa + s, ya, ya + s, z0, z1, t, "z") for xa in (x0 + li, x1 - li - s) for ya in (y0 + li, y1 - li - s)]


def bench_bodies(parts, zb, with_frame=True, mplate=0.0, mplate_mat="al", ped=False):
    """The bench group's bodies (one conformal mesh): the top, the two foot plates, and the frame members."""
    B = FIX.BENCH
    w = B["wood"]
    wood = dict(E=w["E_L"], nu=0.3, rho=w["rho"], ortho=(w["E_L"], w["E_T"], w["E_R"], w["nu_LT"], w["nu_LR"], 0.349,
                                                         w["G_LT"], w["G_LR"], w["G_RT"]))
    steel = dict(B["steel"])
    al = S.MAT["al6061"]
    bb = FIX.bench_box(zb)
    top = cq.Solid.makeBox(bb[1] - bb[0], bb[3] - bb[2], bb[5] - bb[4], cq.Vector(bb[0], bb[2], bb[4]))
    extra_b, extra_m = [], []
    if mplate:                                     # the machine's base plate (est. bonded: the upper bound of a bolted one)
        x0, x1, y0, y1 = MPLATE_XY
        pl = cq.Solid.makeBox(x1 - x0, y1 - y0, mplate, cq.Vector(x0, y0, zb - mplate))
        top = top.cut(pl)
        extra_b = [("machine base plate", pl)]
        extra_m = [dict(E=200e3, nu=0.29, rho=7850.0) if mplate_mat == "steel" else S.MAT["al6061"]]
    bodies = [("bench top", top)] + extra_b
    mats = [wood] + extra_m
    for k, s_ in enumerate(S.part(parts, "Front-post foot plates").shape.Solids()):
        bodies.append((f"foot plate {k}", s_))
        mats.append(al)
    eqs = []
    if with_frame:
        fm = FIX.bench_frame_members(zb)
        lxy = FIX.bench_legs_xy()
        for kind in ("legs", "rails", "low"):
            for j, mm in enumerate(fm[kind]):
                bbm, mat, ax = eq_bar(mm, steel, z_top=bb[4] if kind == "rails" else None,
                                      legs_xy=lxy if kind in ("rails", "low") else None)
                x0, x1, y0, y1, z0, z1 = bbm
                if kind == "legs":                     # the legs run up to the top's underside
                    z1 = bb[4]
                bodies.append((f"bench {kind} {j}", cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))))
                mats.append(mat)
                eqs.append(dict(kind=kind, bb=[round(v, 1) for v in (x0, x1, y0, y1, z0, z1)], rho_scale=round(mat["rho"] / steel["rho"], 3)))
    if ped:                                        # decision 9's pedestal (#494): its plate bonded under the top, its legs
        x0, x1, y0, y1 = PED["xy"]
        zt = bb[4]
        bodies.append(("pedestal plate", cq.Solid.makeBox(x1 - x0, y1 - y0, PED["plate_t"], cq.Vector(x0, y0, zt - PED["plate_t"]))))
        mats.append(dict(steel))
        for j, lg in enumerate(ped_legs(zb)):
            bbm, mat, _ = eq_bar(lg, steel)
            x0_, x1_, y0_, y1_, z0_, z1_ = bbm
            bodies.append((f"pedestal leg {j}", cq.Solid.makeBox(x1_ - x0_, y1_ - y0_, z1_ - z0_, cq.Vector(x0_, y0_, z0_))))
            mats.append(mat)
            eqs.append(dict(kind="pedestal leg", bb=[round(v, 1) for v in bbm], rho_scale=round(mat["rho"] / steel["rho"], 3)))
    return bodies, mats, eqs


def base_frame_groups(parts):
    """The base frame's ten members as T-slot tubes, one group each."""
    sec = S.tslot_section()
    eq = S.equivalent_tube(sec["Ixx"], sec["A"])
    al = S.MAT["al6061"]
    frame30 = dict(al, rho=al["rho"] * eq["rho_scale"])
    G = []
    for k, s_ in enumerate(S.part(parts, "T-slot base and support rails").shape.Solids()):
        b = s_.BoundingBox()
        ext = (b.xlen, b.ylen, b.zlen)
        ax = "xyz"[int(np.argmax(ext))]
        bbl = (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
        zc = (b.zmin + b.zmax) / 2
        if ax == "x":
            nm = ("base rail" if zc < -200 else "support rail") + (" front" if b.ymax < 50 else " back")
        elif ax == "y":
            nm = "cross member " + ("left" if b.xmax < -100 else "right")
        else:
            nm = "support post " + ("front" if b.ymax < 50 else "back") + (" left" if b.xmax < -100 else " right")
        G.append(dict(name=nm, kind="base", bodies=[(nm, tube3(bbl, eq["t"], ax))], mats=[frame30], env=("box", bbl)))
    return G


def connect_braces(geo):
    """Since #350 the braces end on 80/20 14014 pivots, 22.5 mm or more off the faces they hold to, so ft_joints'
    20 mm extension no longer reaches some of them (round 3 drew them ending on the faces). Run each brace end on along
    its axis until its center is 5 mm inside a post's or a beam's envelope (at most 120 mm), so every brace end is a
    joint again. Returns the extensions made (mm)."""
    G = geo["G"]
    boxes = [g["env"][1] for g in G if g["kind"] in ("post", "beam")]
    sec = S.tslot_section()
    r_in = (30.0 ** 4 - 64 * S.I_TSLOT / math.pi) ** 0.25 / 2

    def inside(p, d=5.0):
        return any(b[0] + d <= p[0] <= b[1] - d and b[2] + d <= p[1] <= b[3] - d and b[4] + d <= p[2] <= b[5] - d
                   for b in boxes) or any(b[0] <= p[0] <= b[1] and b[2] <= p[1] <= b[3] and b[4] <= p[2] <= b[5]
                                          and min(p[0] - b[0], b[1] - p[0], p[1] - b[2], b[3] - p[1]) >= 5.0 for b in boxes)
    ext = []
    for g in G:
        if g["kind"] != "brace" or g["env"][0] != "cyl":
            continue
        p0, p1, r = g["env"][1]
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        d = (p1 - p0) / np.linalg.norm(p1 - p0)
        e = []
        for end, sgn in ((0, -1), (1, 1)):
            q = p0 if end == 0 else p1
            if inside(q):
                e.append(0.0)
                continue
            for sx in np.arange(1.0, 121.0, 1.0):
                if inside(q + sgn * sx * d):
                    q = q + sgn * sx * d
                    break
            else:
                sx = None
            e.append(sx)
            if end == 0:
                p0 = q
            else:
                p1 = q
        g["bodies"] = [(g["bodies"][0][0], J.rtube(p0, p1, r_in))]
        g["env"] = ("cyl", (p0, p1, 15.0))
        g["ends"] = (p0.round(1).tolist(), p1.round(1).tolist())
        ext.append(dict(name=g["name"], ext_mm=e))
    return ext


BASE_KNEE = 91.92                      # the base frame's knee braces (80/20 30-2565): centerline ends from the corner


def base_knee_braces(Gb):
    """Eight 30-3030 knee braces in the base frame (#409): at each support post, one in its front or back plane (x-z)
    down to the base rail and one in its side plane (y-z) down to the cross member, each 45 deg with BASE_KNEE legs,
    clear of the piston stage's bracket plate (x -90..90) and its cables. Each end runs 8 mm into its member so the
    joint finder ties it. Returns [(name, p0, p1)]."""
    box = {g["name"]: g["env"][1] for g in Gb}
    xc = (box["base rail front"][0] + box["base rail front"][1]) / 2
    yc = (box["base rail front"][2] + box["base rail back"][3]) / 2
    z_top_base = box["base rail front"][5]                 # the base rails' and cross members' top face
    out = []
    for nm, b in box.items():
        if not nm.startswith("support post"):
            continue
        cx, cy = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2
        sx, sy = (1 if xc > cx else -1), (1 if yc > cy else -1)
        fx = b[1] if sx > 0 else b[0]                       # the post's inner faces
        fy = b[3] if sy > 0 else b[2]
        L = BASE_KNEE
        for tag, p0, p1 in (("x", (fx, cy, z_top_base + L), (fx + sx * L, cy, z_top_base)),
                            ("y", (cx, fy, z_top_base + L), (cx, fy + sy * L, z_top_base))):
            p0, p1 = np.array(p0, float), np.array(p1, float)
            d = (p1 - p0) / np.linalg.norm(p1 - p0)
            out.append((f"base knee brace, {nm[13:]}, {tag}", p0 - 8.0 * d, p1 + 8.0 * d))
    return out


def geometry(case, zb):
    v = case["variant"]
    extra = ()
    if v:
        geo0 = J.g3_geometry()
        posts = geo0["posts"]
        yf = np.mean([g_["c"][1] for g_ in posts if g_["c"][1] < 0])
        yb = np.mean([g_["c"][1] for g_ in posts if g_["c"][1] > 0])
        xl = np.mean([g_["c"][0] for g_ in posts if g_["c"][0] < 0])
        xr = np.mean([g_["c"][0] for g_ in posts if g_["c"][0] > 0])
        extra = J.VARIANTS[v](yf, yb, xl, xr)
    geo = J.g3_geometry(extra)
    geo["brace_ext"] = connect_braces(geo)
    print("  brace ends run on to the members (mm):", [(e["name"], e["ext_mm"]) for e in geo["brace_ext"]], flush=True)
    parts = M.build("FT-1")
    Gb = base_frame_groups(parts)
    if case.get("mat") == "steel":                 # the same sections in steel: a welded frame's bound (decision 9)
        st = dict(E=200e3, nu=0.29)
        for g_ in geo["G"] + Gb:
            if g_["kind"] in ("post", "beam", "brace", "base"):
                g_["mats"] = [dict(mt, E=st["E"], nu=st["nu"], rho=mt["rho"] * 7850.0 / 2700.0) for mt in g_["mats"]]
    geo["G"] += Gb
    geo["base_braces"] = []
    if case.get("basebrace"):
        r_in = (30.0 ** 4 - 64 * S.I_TSLOT / math.pi) ** 0.25 / 2
        al = S.MAT["al6061"]
        for nm, p0, p1 in base_knee_braces(Gb):
            rho = al["rho"] * 314.4 / (math.pi * (15.0 ** 2 - r_in ** 2))        # 30-3030's real mass per length
            geo["G"].append(dict(name=nm, kind="basebrace", bodies=[(nm, J.rtube(p0, p1, r_in))], mats=[dict(al, rho=rho)],
                                 env=("cyl", (p0, p1, 15.0))))
            geo["base_braces"].append([nm, p0.round(1).tolist(), p1.round(1).tolist()])
    bodies, mats, eqs = bench_bodies(parts, zb, with_frame=case["floor"] != "rigid_top", mplate=case.get("mplate", 0.0),
                                     mplate_mat=case.get("mplate_mat", "al"), ped=case["floor"] == "pedestal")
    geo["G"].append(dict(name="bench", kind="bench", bodies=bodies, mats=mats, env=("mesh", None)))
    geo["bench_eq"] = eqs
    geo["extra"] = [[list(map(float, a)), list(map(float, b))] for a, b in extra]
    geo["parts_box"] = S.part(parts, "Saginaw SCE-16EL1208SSLP").shape.BoundingBox()
    return geo


# --------------------------------------------------------------------------------------------
# meshing and joints
# --------------------------------------------------------------------------------------------
def mesh(geo, hmax, hbench, tag):
    meshes, mats = [], []
    for gi, g in enumerate(geo["G"]):
        h = hbench if g["kind"] == "bench" else hmax
        meshes.append(S.mesh_bodies(g["bodies"], f"fx_{tag}_g{gi}", hmax=h, hmin=1.5 if g["kind"] != "bench" else 3.0, curv=8))
        mats += g["mats"]
    m = J.merge(meshes)
    print(f"  merged: {len(m['ntags'])} nodes, {len(m['tets'])} C3D10, {len(geo['G'])} groups", flush=True)
    return m, mats


def joint_class(ka, kb):
    s = {ka, kb}
    if s == {"post", "bench"}:
        return "foot"
    if s == {"basebrace", "base"}:
        return "basebrace"
    if "basebrace" in s:
        return "skip"
    if s == {"post", "base"}:
        return "backpost"
    if s == {"base"}:
        return "base"
    if "bench" in s:
        return "skip"                    # the base rails and cross members rest on the top: ties are the bolt patches
    if s == {"beam", "post"}:
        return "beam-post"
    if "brace" in s and "base" not in s:
        return "brace"
    if "mount" in s:
        return "mount"
    return "other"


def find_joints(m, geo, exclude):
    """ft_joints.find_joints with this model's classes; base-rail and cross-member contacts with the bench skipped."""
    G = geo["G"]
    tms = {gi: J.group_trimesh(m, gi) for gi, g in enumerate(G) if g["env"][0] == "mesh"}
    used = set(map(int, exclude))
    joints = []
    for a in range(len(G)):
        for b in range(a + 1, len(G)):
            cls = joint_class(G[a]["kind"], G[b]["kind"])
            if cls == "skip":
                continue
            na = m["ntags"][m["ngroup"] == a]
            nb = m["ntags"][m["ngroup"] == b]
            pa = m["xyz"][m["idx"][na]]
            pb = m["xyz"][m["idx"][nb]]
            ina = J.inside_env(G[b]["env"], pa, J.D_TOL, tms.get(b))
            inb = J.inside_env(G[a]["env"], pb, J.D_TOL, tms.get(a))
            A = [int(t) for t in na[ina] if int(t) not in used]
            B = [int(t) for t in nb[inb] if int(t) not in used]
            if len(A) < 3 or len(B) < 3:
                continue
            used.update(A)
            used.update(B)
            c = np.vstack([m["xyz"][m["idx"][A]], m["xyz"][m["idx"][B]]]).mean(0)
            joints.append(dict(a=a, b=b, A=np.array(A), B=np.array(B), c=c, cls=cls, name=f"{G[a]['name']} / {G[b]['name']}"))
            print(f"  joint {cls:9s} {G[a]['name'][:30]:30s} / {G[b]['name'][:30]:30s}: {len(A)} + {len(B)} nodes", flush=True)
    return joints


def top_surface_nodes(m, gi_bench, zb, pred):
    """Bench top's upper-surface nodes (z = zb, boundary faces of the bench group) where pred(x, y)."""
    tags = [t for t, s in m["surfs"].items() if s.get("group") == gi_bench and s["nvol"] == 1
            and abs(s["bb"][2] - zb) < 0.05 and abs(s["bb"][5] - zb) < 0.05]
    ids = np.unique(np.vstack([m["surfs"][t]["tri"] for t in tags]).ravel())
    q = m["xyz"][m["idx"][ids]]
    return ids[pred(q[:, 0], q[:, 1])]


def group_nodes(m, gi):
    return m["ntags"][m["ngroup"] == gi]


def bolt_patches(m, geo, zb, r=20.0, used=()):
    """The base rails' bolt patches: rail-bottom nodes within r (along x) of each bolt, and the top's nodes under them."""
    G = geo["G"]
    gb = [gi for gi, g in enumerate(G) if g["kind"] == "bench"][0]
    out = []
    xc = P["deck_c"][0]
    for gi, g in enumerate(G):
        if not g["name"].startswith("base rail"):
            continue
        x0, x1, y0, y1, z0, z1 = g["env"][1]
        ids = group_nodes(m, gi)
        q = m["xyz"][m["idx"][ids]]
        for dx in FIX.BASE_BOLTS_DX:
            xb = xc + dx
            A = ids[(np.abs(q[:, 2] - z0) < 0.05) & (np.abs(q[:, 0] - xb) <= r)]
            A = np.setdiff1d(A, np.asarray(list(used), dtype=np.int64))
            B = top_surface_nodes(m, gb, zb, lambda x, y: (np.abs(x - xb) <= r) & (y >= y0 - 0.05) & (y <= y1 + 0.05))
            out.append(dict(a=gi, b=gb, A=A, B=B, c=np.array([xb, (y0 + y1) / 2, zb]), cls="holddown",
                            name=f"{g['name']} hold-down bolt at x {xb:.0f}"))
    return out


def plate_tie_nodes(m, geo, zb, mode):
    """'bolts': cut the plate-to-top bond to the bolts' washers. Returns the plate's bottom-face nodes to keep tied by
    bolt, or None for the full bond (the conformal mesh already ties the footprint)."""
    return None if mode == "plate" else "bolts"


# --------------------------------------------------------------------------------------------
# CalculiX input
# --------------------------------------------------------------------------------------------
def mat_lines(k, mat):
    if mat.get("ortho"):
        E1, E2, E3, n12, n13, n23, G12, G13, G23 = mat["ortho"]
        s = (f"*MATERIAL, NAME=M{k}\n*ELASTIC, TYPE=ENGINEERING CONSTANTS\n{E1},{E2},{E3},{n12},{n13},{n23},{G12},{G13}\n"
             f"{G23},293.\n*DENSITY\n{mat['rho'] * 1e-12:.5e}\n")
    else:
        s = f"*MATERIAL, NAME=M{k}\n*ELASTIC\n{mat['E']},{mat['nu']}\n*DENSITY\n{mat['rho'] * 1e-12:.5e}\n"
    return s + f"*SOLID SECTION, ELSET=B{k}, MATERIAL=M{k}\n"


MK09_KG, MK09_DCG = 10.37, (-55.9, -5.2, -8.0)   # FIDELITY.md "What the head plate carries" (#350, #363)


def box_points(c, size, mass):
    """8 points of m/8 at (+-a, +-b, +-c)/(2 sqrt 3) about c: a uniform box's mass, center and inertia."""
    a, b, cc = size
    out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                out.append((np.asarray(c) + np.array([sx * a, sy * b, sz * cc]) / (2 * math.sqrt(3)), mass / 8))
    return out


def write_inp(job, m, mats, geo, joints, case, zb, foot):
    RUN.mkdir(parents=True, exist_ok=True)
    ne = len(m["tets"])
    nxt = int(m["ntags"].max()) + 1
    el = ne + 1
    L_nodes, L_extra, L_bc = [], [], []
    springs = {}

    extra_xyz = {}

    def node(p):
        nonlocal nxt
        k = nxt
        nxt += 1
        L_nodes.append(f"{k},{p[0]:.6f},{p[1]:.6f},{p[2]:.6f}\n")
        extra_xyz[k] = tuple(float(v) for v in p)
        return k

    def add_spring(name, dof, k, n1, n2=None):
        springs.setdefault((name, dof, k, n2 is None), []).append((n1, n2))

    def mass_el(n, kg):
        nonlocal el
        L_extra.append(f"*ELEMENT, TYPE=MASS, ELSET=MS{el}\n{el},{n}\n*MASS, ELSET=MS{el}\n{kg * 1e-3:.6E}\n")
        el += 1

    used = {}

    def rigid(name, ids, ref_p):
        ids = [int(i) for i in ids]
        if len(ids) < 3:
            raise RuntimeError(f"rigid body {name}: only {len(ids)} nodes")
        clash = [i for i in ids if i in used]
        if clash:
            raise RuntimeError(f"rigid body {name}: {len(clash)} nodes already in {used[clash[0]]}")
        for i in ids:
            used[i] = name
        r1, r2 = node(ref_p), node(ref_p)
        L_extra.append(S.nset(name, ids) + f"*RIGID BODY, NSET={name}, REF NODE={r1}, ROT NODE={r2}\n")
        return r1, r2

    # the head and lens: one rigid body on both support plates, with their inertia (as ft_joints)
    h = geo["head"]
    mh, ml = S.HEAD["mass"], S.LENS["mass"]
    cm = (mh * h["c_head"] + ml * h["c_lens"]) / (mh + ml)
    hpts = box_points(h["c_head"], S.HEAD["size"], mh)
    R, hh = h["lens_r"], h["lens_h"]
    for sz in (-1, 1):
        for q in range(4):
            ang = q * math.pi / 2 + math.pi / 4
            hpts.append((h["c_lens"] + np.array([R / math.sqrt(2) * math.cos(ang), R / math.sqrt(2) * math.sin(ang),
                                                 sz * hh / (2 * math.sqrt(3))]), ml / 8))
    if case.get("mk09"):
        # what MK-09 really carries in FT-1 (laser-optics FIDELITY.md, lo_mass.py): 10.37 kg, not 7.14, the center of
        # gravity 55.9 mm toward -x, 5.2 mm forward (-y) and 8.0 mm lower; the 3.23 kg more (the input stack, the
        # collimator, the tube's collar and switch, MON4's branch) as a 60 mm box placed to move the center so
        m_x = MK09_KG - (mh + ml)
        c_x = cm + np.array(MK09_DCG) * MK09_KG / m_x
        hpts += box_points(c_x, (60.0, 60.0, 60.0), m_x)
    htags = []
    for p_, kg in hpts:
        n_ = node(p_)
        htags.append(n_)
        mass_el(n_, kg)
    head_ref = rigid("HEAD", list(foot) + htags, cm)
    # the box: a rigid body on four M6 bolts in the support rails (each a patch on springs, pinned)
    bb = geo["parts_box"]
    bc = ((bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2)
    bpts = box_points(bc, (bb.xlen, bb.ylen, bb.zlen), BOX_KG)
    btags = []
    for p_, kg in bpts:
        n_ = node(p_)
        btags.append(n_)
        mass_el(n_, kg)
    import ef_saginaw as SG
    hy, hx = SG.S["holes"][0] / 2, SG.S["holes"][1] / 2
    xc, yc = P["deck_c"]
    z_under = M.levels("FT-1")["under"]
    G = geo["G"]
    rails = [gi for gi, g in enumerate(G) if g["name"].startswith("support rail")]
    bolt_nodes = []
    for a in (-1, 1):
        for b in (-1, 1):
            x, y = xc + a * hx, yc + b * hy
            n_box = node((x, y, z_under))
            btags.append(n_box)
            ids = np.concatenate([group_nodes(m, gi) for gi in rails])
            q = m["xyz"][m["idx"][ids]]
            sel = ids[(np.abs(q[:, 2] - z_under) < 0.05) & (np.hypot(q[:, 0] - x, q[:, 1] - y) <= 12.0)]
            if len(sel) < 3:
                raise RuntimeError(f"box bolt at ({x:.0f}, {y:.0f}): {len(sel)} rail nodes")
            r1, _ = rigid(f"BB{len(bolt_nodes)}", sel, (x, y, z_under))
            for d in (1, 2, 3):
                add_spring("BX", d, BOX_BOLT_KT, r1, n_box)
            bolt_nodes.append(n_box)
    box_ref = rigid("BOX", btags, bc)
    # equipment on the bench top: rigid masses on their footprints
    gb = [gi for gi, g in enumerate(G) if g["kind"] == "bench"][0]
    eq_used = {}
    if case["floor"] != "rigid_top":
        for k, (nm, (kg, fps, zc)) in enumerate(EQUIP.items()):
            if nm.startswith("control cabinet") and case.get("cab_pre"):
                kg, fps, zc = EQUIP_CAB_PRE
            fps = fps if isinstance(fps, list) else [fps]           # one footprint, or several (the cabinet's plates)
            if nm.startswith("control cabinet") and case.get("cab4"):
                fps = EQUIP_CAB4

            def under(x, y, fps=fps):
                sel = np.zeros(np.shape(x), dtype=bool)
                for x0, x1, y0, y1 in fps:
                    sel |= (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
                return sel
            ids = top_surface_nodes(m, gb, zb, under)
            if len(ids) < 3:
                print(f"  {nm}: only {len(ids)} top nodes under it, skipped")
                continue
            x0, x1, y0, y1 = fps[0]
            c = (zc[0], zc[1], zb + zc[2]) if isinstance(zc, tuple) else ((x0 + x1) / 2, (y0 + y1) / 2, zb + zc)
            r1, _ = rigid(f"EQ{k}", ids, c)
            mass_el(r1, kg)
            eq_used[nm] = dict(kg=kg, nodes=int(len(ids)))
    # joints between groups
    for j, jt in enumerate(joints):
        refs = []
        for side in ("A", "B"):
            refs.append(rigid(f"J{j}{side}", jt[side], jt["c"]))
        cls = jt["cls"]
        if cls == "brace":
            kr, kt = (KR_STIFF, KT_STIFF) if case["braces"] == "stiff" else (KR_MID, KT_MID)
        elif cls == "foot":
            kr, kt = KR_STIFF, KT_STIFF
        elif cls == "base":
            kr, kt = (KR_STIFF, KT_STIFF) if case["base"] == "stiff" else (KR_MID, KT_MID)
        elif cls == "backpost":
            kr, kt = (KR_STIFF, KT_STIFF) if case["backpost"] == "stiff" else (KR_MID, KT_MID)
        elif cls == "basebrace":
            kr, kt = (KR_STIFF, KT_STIFF) if case.get("basebrace") == "stiff" else (KR_MID, KT_MID)
        elif cls == "holddown":
            kr, kt = 3.0e6, 2.0e4                 # one preloaded M6 through 44 mm of maple, fender washer (est.)
        else:
            kr, kt = KR_MID, KT_MID
        if case.get("joints") == "rigid" and cls != "holddown":
            kr, kt = 1.0e9, 1.0e6                  # welded or doweled: every frame joint 10 x the stiffened one
        jt["k"] = (kr, kt)
        for d in (1, 2, 3):
            add_spring("JT", d, kt, refs[0][0], refs[1][0])
            add_spring("JR", d, kr, refs[0][1], refs[1][1])
    # the floor
    floor = case["floor"]
    if floor == "rigid_top":
        # no bench frame: the top's underside fixed (the slab stays, so the foot plates and bolt patches sit on wood)
        tags = [t for t, s in m["surfs"].items() if s.get("group") == gb and s["nvol"] == 1
                and abs(s["bb"][2] - (zb - FIX.BENCH["top_t"])) < 0.05 and abs(s["bb"][5] - (zb - FIX.BENCH["top_t"])) < 0.05]
        ids = np.unique(np.vstack([m["surfs"][t]["tri"] for t in tags]).ravel())
        L_extra.append(S.nset("GROUND", ids))
        L_bc.append("GROUND,1,3\n")
    else:
        fm = FIX.bench_frame_members(zb)
        ids_g = group_nodes(m, gb)
        q = m["xyz"][m["idx"][ids_g]]
        for k, lg in enumerate(fm["legs"]):
            x0, x1, y0, y1, z0, z1 = lg[:6]
            sel = ids_g[(q[:, 2] < z0 + 0.05) & (q[:, 0] > x0 - 10) & (q[:, 0] < x1 + 10) & (q[:, 1] > y0 - 10) & (q[:, 1] < y1 + 10)]
            r1, r2 = rigid(f"LEG{k}", sel, ((x0 + x1) / 2, (y0 + y1) / 2, z0))
            if floor == "level":
                add_spring("FLT", 1, LEVELER_KT, r1)
                add_spring("FLT", 2, LEVELER_KT, r1)
                add_spring("FLV", 3, 2.0e5, r1)
            else:
                for d in (1, 2, 3):
                    add_spring("FAT", d, ANCHOR_KT, r1)
                    add_spring("FAR", d, ANCHOR_KR, r2)
        if floor == "pedestal":
            # decision 9's pedestal (#494): each leg's foot anchored; an X of angles in each face as axial springs
            legs = ped_legs(zb)
            Sb = []
            ends = {}
            for k, lg in enumerate(legs):
                x0, x1, y0, y1, z0, z1 = lg[:6]
                bbm, _, _ = eq_bar(lg, FIX.BENCH["steel"])
                ex0, ex1, ey0, ey1 = bbm[:4]
                inl = (q[:, 0] > ex0 - 0.05) & (q[:, 0] < ex1 + 0.05) & (q[:, 1] > ey0 - 0.05) & (q[:, 1] < ey1 + 0.05)
                sel = ids_g[inl & (q[:, 2] < z0 + 0.05)]
                r1, r2 = rigid(f"PLEG{k}", sel, ((x0 + x1) / 2, (y0 + y1) / 2, z0))
                for d in (1, 2, 3):
                    add_spring("PAT", d, ANCHOR_KT, r1)
                    add_spring("PAR", d, PED["anchor_kr"], r2)
                for tag_, zc in (("lo", z0 + PED["end"]), ("hi", z1 - PED["end"])):
                    sel = ids_g[inl & (np.abs(q[:, 2] - zc) <= 20.0)]
                    c = ((x0 + x1) / 2, (y0 + y1) / 2, zc)
                    ends[(k, tag_)] = (rigid(f"PB{k}{tag_}", sel, c)[0], c)
            # faces: legs 0 (x-, y-), 1 (x-, y+), 2 (x+, y-), 3 (x+, y+): pairs sharing x or y
            for a, b in ((0, 1), (2, 3), (0, 2), (1, 3)):
                for lo, hi in ((a, b), (b, a)):
                    (n1, c1), (n2, c2) = ends[(lo, "lo")], ends[(hi, "hi")]
                    L = float(np.linalg.norm(np.subtract(c2, c1)))
                    Sb.append((n1, n2, 200e3 * PED["brace_A"] / L))
                    for n_ in (n1, n2):
                        mass_el(n_, PED["brace_kg_m"] * L * 1e-3 / 2)
            for n1, n2, kax in Sb:
                es = f"SPB{el}"
                L_extra.append(f"*ELEMENT, TYPE=SPRINGA, ELSET={es}\n{el},{n1},{n2}\n*SPRING, ELSET={es}\n\n{kax:.6E}\n")
                el += 1
        if floor == "wall":
            # two ties at the top's back edge, near the ends, along y
            B = FIX.BENCH
            y1 = B["y0"] + B["D"]
            for xw in (B["x0"] + 150.0, B["x0"] + B["L"] - 150.0):
                ids = top_surface_nodes(m, gb, zb, lambda x, y, xw=xw: (np.abs(x - xw) <= 30.0) & (y >= y1 - 40.0))
                r1, _ = rigid(f"WALL{int(xw)}", ids, (xw, y1, zb))
                add_spring("FW", 2, WALL_KT, r1)
    for i, ((name, dof, k, one), pairs) in enumerate(sorted(springs.items(), key=lambda kv: str(kv[0]))):
        es = f"S{name}{dof}_{i}"
        L_extra.append(f"*ELEMENT, TYPE={'SPRING1' if one else 'SPRING2'}, ELSET={es}\n")
        for n1, n2 in pairs:
            L_extra.append(f"{el},{n1}\n" if one else f"{el},{n1},{n2}\n")
            el += 1
        L_extra.append(f"*SPRING, ELSET={es}\n{dof}\n{k:.6E}\n" if one else f"*SPRING, ELSET={es}\n{dof},{dof}\n{k:.6E}\n")
    eids = np.arange(1, ne + 1)
    with open(RUN / f"{job}.inp", "w") as f:
        f.write("*HEADING\nFT " + job + "\n*NODE, NSET=NALL\n")
        np.savetxt(f, np.column_stack([m["ntags"], m["xyz"]]), fmt=["%d", "%.6f", "%.6f", "%.6f"], delimiter=",")
        f.write("".join(L_nodes))
        for k in np.unique(m["body"]):
            sel = m["body"] == k
            f.write(f"*ELEMENT, TYPE=C3D10, ELSET=B{k}\n")
            np.savetxt(f, np.column_stack([eids[sel], m["tets"][sel]]), fmt="%d", delimiter=",")
        f.write("".join(L_extra))
        for k in np.unique(m["body"]):
            f.write(mat_lines(k, mats[int(k)]))
        if L_bc:
            f.write("*BOUNDARY\n" + "".join(L_bc))
        # a 1 Hz lower bound makes ccx shift the factorization off zero: unshifted, the 3/4 in. plate case returned a
        # spurious negative eigenvalue (-2.2e5, the motion on a few scattered nodes of the top, the elements there sound)
        # and moved the real modes by up to 1.2 %
        f.write("*STEP\n*FREQUENCY, SOLVER=SPOOLES\n12, 1.0\n*NODE FILE\nU\n*END STEP\n")
    def members(tags):
        # CalculiX writes only nodes that carry a real or spring element to the .frd, so a rigid body's motion is
        # fitted from its member nodes that it does write (the head's mount-plate nodes, the box's bolt nodes)
        out = []
        for t in tags:
            t = int(t)
            if t in extra_xyz:
                out.append((t, extra_xyz[t]))
            elif t < len(m["idx"]) and m["idx"][t] >= 0:
                out.append((t, tuple(m["xyz"][m["idx"][t]])))
        return out
    return dict(head_ref=head_ref, box_ref=box_ref, head_cm=cm, box_c=bc, equipment=eq_used,
                head_members=members(list(foot) + htags), box_members=members(btags))


# --------------------------------------------------------------------------------------------
# modes
# --------------------------------------------------------------------------------------------
def ref_motion(blk, members, c):
    """Translation (at c) and rotation of a rigid body, least-squares fitted to its member nodes' displacements
    (u_i = u + theta x (x_i - c)); CalculiX leaves REF and ROT nodes without elements out of the .frd."""
    pos = {int(i): k for k, i in enumerate(blk["ids"])}
    A, b = [], []
    for t, x in members:
        k = pos.get(int(t))
        if k is None:
            continue
        r = np.asarray(x, float) - np.asarray(c, float)
        rx = np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])
        A.append(np.hstack([np.eye(3), -rx]))
        b.append(blk["vals"][k][:3])
    if len(A) < 3:
        raise RuntimeError(f"rigid fit: only {len(A)} member nodes in the .frd")
    sol = np.linalg.lstsq(np.vstack(A), np.concatenate(b), rcond=None)[0]
    return sol[:3], sol[3:]


def classify(m, blk, refs, groups):
    U = S.field(m, blk, 3)
    mag = np.linalg.norm(U, axis=1)
    uh, th = ref_motion(blk, refs["head_members"], refs["head_cm"])
    ub, tb = ref_motion(blk, refs["box_members"], refs["box_c"])
    spot = np.zeros(3)                                    # the build plate's center, on the powder plane
    dh = uh + np.cross(th, spot - np.asarray(refs["head_cm"]))
    db = ub + np.cross(tb, spot - np.asarray(refs["box_c"]))
    rel = dh - db
    j = int(np.argmax(mag))
    ng = m["ngroup"]
    # where the motion is: share of the model's peak in the bench, the base frame and the gantry
    share = {}
    for kind in ("bench", "base", "gantry"):
        sel = np.isin(ng, [gi for gi, g in enumerate(groups) if (g["kind"] == kind if kind != "gantry" else g["kind"] not in ("bench", "base"))])
        share[kind] = float(mag[sel].max() / (mag.max() + 1e-30)) if sel.any() else 0.0
    return dict(max_in=groups[int(ng[j])]["name"], max_at=m["xyz"][j].round(0).tolist(),
                head_move=float(np.linalg.norm(dh[:2])), bed_move=float(np.linalg.norm(db[:2])),
                spot_rel=float(np.linalg.norm(rel[:2])), spot_rel_share=float(np.linalg.norm(rel[:2]) / (max(np.linalg.norm(dh[:2]), np.linalg.norm(db[:2])) + 1e-30)),
                head_dir=(dh / (np.linalg.norm(dh) + 1e-30)).round(2).tolist(), share=share)


def mesh_cache(case, hmax, hbench):
    """The pickled mesh for a case: every input that changes the mesh is in the key."""
    gkey = hashlib.sha1(json.dumps([case["variant"], case["floor"] == "rigid_top", bool(case.get("basebrace")), case.get("mplate", 0.0), FIX.BENCH.get("leg"), FIX.BENCH.get("rail"),
                                    FIX.BENCH.get("top_t"), FIX.BENCH.get("low"), FIX.FOOT, hmax, hbench]
                                   + ([PED] if case["floor"] == "pedestal" else []),
                                   default=str).encode()).hexdigest()[:10]
    return RUN / f"mesh_{case['variant'] or 'g3'}_{gkey}.pkl"


# The forcing near the machine, +-20 % (#409's brief): the E3 pump's motor at 1,725 rpm (28.75 Hz), the fans (Noctua at
# 2,000 rpm, 33.3 Hz), and the chiller's and the pump's 3,450 rpm motors (57.5 Hz) with the mains (60 Hz).
FORCING = [("pump 28.75 Hz and fans 33.3 Hz, +-20 %", 28.75 * 0.8, 33.3 * 1.2),
           ("chiller and pump 57.5 Hz, mains 60 Hz, +-20 %", 57.5 * 0.8, 60.0 * 1.2)]
SB_HALF, PART_MIN = 0.5, 0.2  # a mode counts as head against bed when the spot moves on the bed by half or more of the
#                                larger of the two motions, and the machine (base or gantry) takes part (20 % of the max).
# The line is a judgment, and the bench cases have modes at 18-31 Hz that move the spot by 0.2-0.3 of the motion: those
# sit right on any lower line (the bench top's 18 Hz mode on the design as drawn reads 0.27 on the 12/25 mesh and 0.30 on
# 9/18). So the summary plots every mode with its share, and the tables list the modes in each forcing band.


def machine_modes(r, fmax=80.0):
    """(f, spot-against-bed share, machine takes part) for each mode up to fmax."""
    out = []
    for i, md in enumerate(r["modes"]):
        f = md.get("f_hz") or r["freqs_hz"][i]
        if f > fmax:
            break
        out.append((f, md.get("spot_rel_share") or 0.0, max(md["share"]["base"], md["share"]["gantry"]) >= PART_MIN))
    return out


def first_diff(r, sb=SB_HALF):
    for i, md in enumerate(r["modes"]):
        if (md.get("spot_rel_share") or 0) >= sb and max(md["share"]["base"], md["share"]["gantry"]) >= PART_MIN:
            return md.get("f_hz") or r["freqs_hz"][i], md
    return None, None


def in_bands(r):
    """For each forcing band, the machine's modes inside it: [(f, share), ...]."""
    ms = [(f, s_) for f, s_, inm in machine_modes(r, 200.0) if inm]
    return [[(f, s_) for f, s_ in ms if lo <= f <= hi] for _, lo, hi in FORCING]


SUMMARY_ROWS = [   # (label, run), top to bottom
    ("Rigid bench: the frame alone", None),
    ("T-slot as drawn (g4b), base joints one bracket", "g4b_rigid_bench_h12_25"),
    ("+ eight base knee braces (B10), as the CAD draws", "g4b_rigid_bench_braces_h12_25"),
    ("    the same, MK-09 at its real 10.37 kg (7.14 above)", "g4b_rigid_bench_braces_mk09_h12_25"),
    ("+ every base and back-post joint doubled, brace ends too", "g4b_rigid_bench_fix_h12_25"),
    ("welded or doweled aluminum (every joint rigid)", "g4b_rigid_bench_rigidjoints_h12_25"),
    ("welded steel (every joint rigid)", "g4b_rigid_bench_steel_h12_25"),
    ("    the same, MK-09 at 10.37 kg", "g4b_rigid_bench_steel_mk09_h12_25"),
    ("On the Global 606987BL bench", None),
    ("on its glides, unanchored", "g4b_level_h12_25"),
    ("anchored (B7)", "g4b_anchor_h12_25"),
    ("anchored, + B10: the design as drawn", "g4b_anchor_braces_h12_25"),
    ("    the same, MK-09 at 10.37 kg", "g4b_anchor_braces_mk09_h12_25"),
    ("anchored, + B10, every base and back-post joint doubled", "g4b_anchor_fix_h12_25"),
    ("anchored, the bench top's back edge tied to the wall", "g4b_wall_h12_25"),
    ("anchored, welded aluminum, 3/4 in. aluminum plate in the top", "g4b_anchor_rigidjoints_plate_h12_25"),
    ("anchored, welded aluminum, 1 in. steel plate in the top", "g4b_anchor_rigid_steelplate_h12_25"),
    ("anchored, welded steel, 1 in. steel plate in the top", "g4b_anchor_steel_steelplate_h12_25"),
    ("anchored, welded steel, 2 in. steel plate in the top", "g4b_anchor_steel_steelplate50_h12_25"),
    ("On decision 9's welded steel pedestal (#494)", None),
    ("T-slot as drawn (B10)", "g4b_pedestal_braces_h12_25"),
    ("    the same, MK-09 at 10.37 kg", "g4b_pedestal_braces_mk09_h12_25"),
    ("welded or doweled aluminum (every joint rigid)", "g4b_pedestal_rigidjoints_h12_25"),
    ("welded steel (every joint rigid)", "g4b_pedestal_steel_h12_25"),
    ("    the same, MK-09 at 10.37 kg", "g4b_pedestal_steel_mk09_h12_25"),
]
INK, INK2, GRID, BAND = "#191919", "#666666", "#e6e6e6", "#ececec"


def plot_summary(path=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap, Normalize
    R = json.loads(JSON.read_text())["runs"]
    rows = [(lab, R.get(k) if k else None, k) for lab, k in SUMMARY_ROWS]
    rows = [r for r in rows if r[2] is None or r[1] is not None]
    cmap = ListedColormap(plt.get_cmap("Blues")(np.linspace(0.22, 1.0, 256)))   # one hue, light to dark
    norm = Normalize(0.0, 1.0)
    fig, ax = plt.subplots(figsize=(12.0, 0.42 * len(rows) + 2.9), dpi=130)
    for (lab, lo, hi), txt in zip(FORCING, ("pump 28.75 Hz\nfans 33.3 Hz\n+-20 %%: %.0f-%.0f Hz",
                                           "chiller, pump\n57.5 Hz, mains\n60 Hz, +-20 %%")):
        ax.axvspan(lo, hi, color=BAND, zorder=0, lw=0)
        ax.text(lo + 0.8, -0.95, txt % (lo, hi) if "%." in txt else txt % (), ha="left", va="center", fontsize=8,
                color=INK2)
    ax.plot([60.0, 60.0], [len(rows) + 0.3, -0.3], color=INK, lw=1.2, zorder=1)   # stops under the band labels
    ax.text(60.8, len(rows) - 0.05, "60 Hz minimum (round 3, PR 266)", fontsize=8, color=INK, va="center")
    ax.text(81.5, -0.95, "first mode with the\nspot moving >= half", fontsize=8, color=INK2, va="center")
    ylab = []
    for i, (lab, r, k) in enumerate(rows):
        if r is None:
            ylab.append(lab.upper())
            continue
        ylab.append(lab)
        for f, sb, inm in machine_modes(r):
            if inm:
                ax.scatter([f], [i], s=58, c=[cmap(norm(min(sb, 1.0)))], edgecolors="white", linewidths=1.2, zorder=3)
            else:
                ax.scatter([f], [i], s=40, facecolors="none", edgecolors="#9a9a9a", linewidths=1.0, zorder=2)
        fd, _ = first_diff(r)
        if fd is not None and fd <= 80:
            ax.scatter([fd], [i], s=150, facecolors="none", edgecolors=INK, linewidths=1.3, zorder=4)
        ax.text(81.5, i, f"{fd:.1f} Hz" if fd is not None else "none under 80 Hz", va="center", fontsize=8.5,
                color=INK, clip_on=False)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(ylab, fontsize=8.5, color=INK)
    for t, (lab, r, k) in zip(ax.get_yticklabels(), rows):
        if r is None:
            t.set_fontweight("bold")
            t.set_color(INK2)
    ax.set_ylim(len(rows) + 0.3, -1.7)
    ax.set_xlim(0, 80)
    ax.set_xlabel("frequency (Hz)", color=INK)
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ax.tick_params(colors=INK2, length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    h1 = ax.scatter([], [], s=150, facecolors="none", edgecolors=INK, linewidths=1.3,
                    label="the first mode in which the spot moves on the bed by half the motion or more")
    h2 = ax.scatter([], [], s=40, facecolors="none", edgecolors="#9a9a9a", linewidths=1.0,
                    label="a mode of the bench or the equipment only (the machine under 20 % of the peak)")
    fig.legend(handles=[h1, h2], loc="lower left", ncol=1, fontsize=8.5, frameon=False, labelcolor=INK,
               bbox_to_anchor=(0.01, 0.0))
    cax = fig.add_axes((0.64, 0.045, 0.22, 0.018))
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, orientation="horizontal")
    cb.set_ticks([0.0, 0.25, 0.5, 0.75, 1.0])
    cb.set_ticklabels(["0", "0.25", "0.5", "0.75", ">= 1"])
    cb.ax.tick_params(labelsize=8, colors=INK2, length=0)
    cb.outline.set_visible(False)
    cb.set_label("each mode: the spot's motion on the bed / the larger of the two motions", fontsize=8, color=INK)
    fig.suptitle("Gantry on its table (#409; CalculiX, C3D10, hmax 12 mm, bench 25 mm): every mode to 80 Hz. On the bench, "
                 "modes that move the spot on the bed\nsit in the fans' and pump's band in every configuration; only a "
                 "welded steel frame on a rigid base or the pedestal (#494) gets its first such mode over 60 Hz",
                 fontsize=10, color=INK, x=0.01,
                 ha="left")
    fig.tight_layout(rect=(0, 0.09, 0.9, 1))
    path = path or OUT / "struct-fixture-summary.png"
    fig.savefig(path, facecolor="white")
    print(f"  wrote {path.name}")


TABLE_ROWS = [   # (support, frame and fixturing, run) for fixturing.md
    ("rigid bench top", "T-slot g4b, every base joint one bracket", "g4b_rigid_bench"),
    ("rigid bench top", "T-slot g4b, base and back-post joints doubled", "g4b_rigid_bench_base_stiff"),
    ("rigid bench top", "**+ B10 knee braces (as the CAD draws)**", "g4b_rigid_bench_braces"),
    ("rigid bench top", "the same, MK-09 at its real 10.37 kg", "g4b_rigid_bench_braces_mk09"),
    ("rigid bench top", "+ B10, every base and back-post joint doubled, brace ends too", "g4b_rigid_bench_fix"),
    ("rigid bench top", "welded or doweled aluminum (every joint 1e9 N mm/rad, 1e6 N/mm)", "g4b_rigid_bench_rigidjoints"),
    ("rigid bench top", "welded steel (the same joints, steel members)", "g4b_rigid_bench_steel"),
    ("rigid bench top", "the same, MK-09 at 10.37 kg", "g4b_rigid_bench_steel_mk09"),
    ("Global bench", "on its glides, unanchored", "g4b_level"),
    ("Global bench", "anchored (B7)", "g4b_anchor"),
    ("Global bench", "**anchored, + B10 (the design as drawn)**", "g4b_anchor_braces"),
    ("Global bench", "**the same, MK-09 at 10.37 kg**", "g4b_anchor_braces_mk09"),
    ("Global bench", "anchored, + B10, every base and back-post joint doubled", "g4b_anchor_fix"),
    ("Global bench", "anchored, the top's back edge tied to the wall (2 ties)", "g4b_wall"),
    ("Global bench", "the same, base and back-post joints doubled", "g4b_wall_base_stiff"),
    ("Global bench", "the same, + B10, every base joint doubled", "g4b_wall_fix"),
    ("Global bench", "anchored, + B10, joints doubled, 3/4 in. aluminum plate in the top", "g4b_anchor_fix_plate"),
    ("Global bench", "anchored, welded aluminum, 3/4 in. aluminum plate in the top", "g4b_anchor_rigidjoints_plate"),
    ("Global bench", "anchored, welded aluminum, 1 in. steel plate in the top", "g4b_anchor_rigid_steelplate"),
    ("Global bench", "anchored, welded steel, 1 in. steel plate in the top", "g4b_anchor_steel_steelplate"),
    ("Global bench", "anchored, welded steel, 2 in. steel plate in the top", "g4b_anchor_steel_steelplate50"),
    ("pedestal (#494)", "T-slot as drawn (B10)", "g4b_pedestal_braces"),
    ("pedestal (#494)", "the same, MK-09 at 10.37 kg", "g4b_pedestal_braces_mk09"),
    ("pedestal (#494)", "welded or doweled aluminum", "g4b_pedestal_rigidjoints"),
    ("pedestal (#494)", "**welded steel**", "g4b_pedestal_steel"),
    ("pedestal (#494)", "**the same, MK-09 at 10.37 kg**", "g4b_pedestal_steel_mk09"),
]


def tables(hmax=12.0, hbench=25.0):
    """The gantry table and the mesh check for fixturing.md, in Markdown."""
    R = json.loads(JSON.read_text())["runs"]
    tag = f"_h{hmax:g}_{hbench:g}"
    fm = lambda ms: ", ".join(f"{f:.1f} ({s_:.2f})" for f, s_ in ms) or "none"
    L = ["| Support | Frame and fixturing | Modes 1-4 (Hz) | First mode with the spot moving >= half (share) | Machine modes in "
         "23-40 Hz (share) | Machine modes in 46-72 Hz (share) |", "|---|---|---|---|---|---|"]
    for sup, lab, k in TABLE_ROWS:
        r = R.get(k + tag)
        if r is None:
            continue
        fd, md = first_diff(r)
        b1, b2 = in_bands(r)
        L.append(f"| {sup} | {lab} | {', '.join(f'{f:.1f}' for f in r['freqs_hz'][:4])} | "
                 + (f"**{fd:.1f}** ({md['spot_rel_share']:.2f})" if fd else "none") + f" | {fm(b1)} | {fm(b2)} |")
    L += ["", "| Run | Mesh (frame / bench, mm) | Nodes | Modes to 50 Hz (Hz, share) |", "|---|---|---|---|"]
    for k in ("g4b_rigid_bench_braces", "g4b_anchor_braces"):
        for h in ((12, 25), (9, 18)):
            r = R.get(f"{k}_h{h[0]}_{h[1]}")
            if r is None:
                continue
            ms = [(f, s_) for f, s_, inm in machine_modes(r, 50.0) if inm]
            L.append(f"| {k} | {h[0]} / {h[1]} | {r.get('nodes', '')} | {fm(ms)} |")
    print("\n".join(L))


def plot_mode(name, k, hmax=12.0, hbench=25.0, view=(-1.2, -1.6, 0.8), zoom=1.0, title=""):
    case = CASES[name]
    m, _ = pickle.loads(mesh_cache(case, hmax, hbench).read_bytes())
    job = f"fx_{name}_h{hmax:g}_{hbench:g}"
    f = S.read_freqs(job)
    blk = [x for x in S.read_frd(job) if x["name"] == "DISP"][k - 1]
    U = S.field(m, blk, 3)
    mag = np.linalg.norm(U, axis=1)
    png = OUT / f"struct-fixture-{name}-mode{k}.png"
    S.render(m, U, mag / mag.max(), png, title or f"{name}: mode {k} = {f[k - 1]:.1f} Hz", view, label="|u| (normalized)",
             scale=S.nice(40.0 / mag.max()), clim=(0.0, 1.0), zoom=zoom, cmap="Blues")
    print(f"  wrote {png.name}")


def run_case(name, hmax=12.0, hbench=25.0):
    case = CASES[name]
    zb = P["bench_z"]
    t0 = time.time()
    geo = geometry(case, zb)
    J.geo_cache["geo"] = geo
    tag = f"{name}_h{hmax:g}_{hbench:g}"
    cache = mesh_cache(case, hmax, hbench)
    if cache.exists() and os.environ.get("FX_REMESH") != "1":
        m, _ = pickle.loads(cache.read_bytes())
        mats = [mt for g in geo["G"] for mt in g["mats"]]           # materials from this case's geometry, not the cache
        print(f"  mesh from {cache.name}: {len(m['ntags'])} nodes", flush=True)
    else:
        m, mats = mesh(geo, hmax, hbench, tag)
        cache.write_bytes(pickle.dumps((m, mats)))
    foot = J.head_nodes(m, geo)
    joints = find_joints(m, geo, foot)
    used = set(int(i) for j in joints for side in ("A", "B") for i in j[side]) | set(map(int, foot))
    joints += bolt_patches(m, geo, zb, used=used)
    if case["tie"] == "bolts":
        raise NotImplementedError("the 'bolts' tie needs the plate meshed apart from the top (see tie_bolts)")
    job = f"fx_{tag}"
    refs = write_inp(job, m, mats, geo, joints, case, zb, foot)
    t = S.run_ccx(job)
    f = S.read_freqs(job)
    blocks = [x for x in S.read_frd(job) if x["name"] == "DISP"]
    modes = []
    for k, blk in enumerate(blocks[:12]):
        md = classify(m, blk, refs, geo["G"])
        md["f_hz"] = f[k] if k < len(f) else None
        modes.append(md)
        print(f"  mode {k + 1}: {md['f_hz']:.1f} Hz, max in {md['max_in']}, spot vs bed {md['spot_rel_share']:.2f}, "
              f"share bench/base/gantry {md['share']['bench']:.2f}/{md['share']['base']:.2f}/{md['share']['gantry']:.2f}", flush=True)
    r = dict(case=case, hmax=hmax, hbench=hbench, freqs_hz=[round(x, 2) for x in f], modes=modes, ccx_s=round(t),
             nodes=int(len(m["ntags"])), elements=int(len(m["tets"])), joints=[dict(name=j["name"], cls=j["cls"],
             nodes=[int(len(j["A"])), int(len(j["B"]))]) for j in joints], equipment=refs["equipment"],
             bench_members=geo["bench_eq"], extra_braces=geo["extra"], brace_ext=geo["brace_ext"], base_braces=geo["base_braces"], wall_s=round(time.time() - t0),
             utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()), commit=S.model_commit())
    R = json.loads(JSON.read_text()) if JSON.exists() else {"runs": {}}
    R["runs"][tag] = r
    R["meta"] = dict(method=__doc__.split("\n\n")[1][:4000], KR_MID=KR_MID, KT_MID=KT_MID, KR_STIFF=KR_STIFF, KT_STIFF=KT_STIFF,
                     BOX_KG=BOX_KG, BOX_BOLT_KT=BOX_BOLT_KT, LEVELER_KT=LEVELER_KT, ANCHOR=(ANCHOR_KT, ANCHOR_KR), WALL_KT=WALL_KT,
                     EQUIP=EQUIP, BENCH={k: v for k, v in FIX.BENCH.items() if k != "z_floor"}, FOOT=FIX.FOOT)
    JSON.write_text(json.dumps(R, indent=1, default=float))
    np.save(RUN / f"{job}_xyz.npy", m["xyz"])
    return r


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    RUN.mkdir(parents=True, exist_ok=True)
    cmd = sys.argv[1]
    if cmd == "run":
        run_case(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 12.0, float(sys.argv[4]) if len(sys.argv) > 4 else 25.0)
    elif cmd == "runs":                       # runs <hmax> <hbench> <case> [<case> ...], one process (one CAD build)
        for nm in sys.argv[4:]:
            try:
                run_case(nm, float(sys.argv[2]), float(sys.argv[3]))
            except Exception as e:            # noqa: BLE001  keep going: one bad case shouldn't stop the batch
                print(f"  {nm}: FAILED {type(e).__name__}: {e}", flush=True)
    elif cmd == "all":
        for nm in CASES:
            run_case(nm, float(sys.argv[2]) if len(sys.argv) > 2 else 12.0, float(sys.argv[3]) if len(sys.argv) > 3 else 25.0)
    elif cmd == "summary":                    # the frequency chart from struct-fixture.json
        plot_summary()
    elif cmd == "tables":                     # fixturing.md's gantry table and mesh check
        tables()
    elif cmd == "plot":                       # plot <case> <mode> [hmax hbench]: a mode shape from the run's .frd
        plot_mode(sys.argv[2], int(sys.argv[3]), *(float(a) for a in sys.argv[4:6]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
