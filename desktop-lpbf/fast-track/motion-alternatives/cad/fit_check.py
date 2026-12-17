"""CAD fit checks for issue 483's two top options (../README.md): numbers for fit_check.md.

A  Thorlabs KMTS50E/M: the MTS50/M-Z8 standing on end beside the rod, an L-arm to the rod-end block, a tower plate
   and a slotted bracket plate. This is ft_model.py's build(piston="thorlabs"), checked here on the Ø40 bed (bed="d40")
   that FT-1's first coupons use. ft_checks.py ran the Thorlabs piston on the T3 bed only.
B  issue 435's BYU-built ball-screw piston (SFU1204 + two MGN12H blocks + a geared NEMA 17). It isn't drawn in
   ft_model.py, so it is a box model from catalog dimensions (B_DIMS), placed where A's stage stands.

What it does:
  1. FT-1 at three plate heights: the stroke's bottom (pz -15, stage at 0 of its 50 mm), build start (pz +0.5,
     ftctl's build_start 15.5) and the stroke's top (pz +5, stage at 20). Each build is cached as BREP by
     _build_cache.py (about 3 min each, run in parallel).
  2. Interference of every piston-drive part outside the box (A's stage, carriage, L-arm, tower and bracket plate,
     the rod-end block and what rides on it, the rod) with every other part: OpenCascade's exact boolean where the
     bounding boxes overlap; designed contacts (ft_checks.JOINTS and the drive's own bolted faces) apart.
  3. Clearances: the smallest distance from each drive part to every part within 25 mm (BRepExtrema).
  4. Travel: where the stage sits in its 50 mm at each end of the stroke, and where the rod-end block would meet the
     gland plate.
  5. Moments on the MTS50's carriage: from the axial load on the offset rod, and from a side push at the powder plane
     (a recoater crash). The recoater force that keeps them under 0.7 N·m.
  6. The tower's vertical compliance at the rod (beam estimate) for 10, 12.7 (1/2 in.), 15, 19.05 (3/4 in.) and 20 mm
     plates.
  7. The bridge pieces: the model's rough shapes, and drawn versions with hole patterns (STEP; DXF outlines).
  8. The KDC101 controller's spot within the stage's 0.5 m cable, clash-checked.
  9. B: the stack heights (under the rod and beside it), and B's box model clash-checked beside the rod.

Run (CadQuery env, e.g. /tmp/cqenv):  python fit_check.py   ->  fit_check.json, bridge/*.step, bridge/*.dxf
"""
from __future__ import annotations

import json
import math
import pathlib
import subprocess
import sys
import time

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parents[1] / "cad"
sys.path.insert(0, str(CAD))
import ft_checks as C  # noqa: E402
import ft_model as M  # noqa: E402
import ft_vendor as VEN  # noqa: E402

V = cq.Vector
P = M.P
CACHE = pathlib.Path("/tmp/ft-fit-cache")
OUT = HERE / "bridge"
POSES = {"bottom": -15.0, "build start": 0.5, "top": 5.0}
NEAR = 25.0                 # mm: pairs whose bounding boxes come this close get an exact distance
E_AL = 69000.0              # MPa, 6061
CAP_NM = 0.7                # N·m: the low end of the lean plan's estimate for the MTS50's moment (Thorlabs rates none)

# Measured from Thorlabs' MTS50/M-Z8 STEP (19760-E0W, sha256 ed60c4fc...; frame: x across, y up from the base's
# bottom, z along travel with the front end at 0): the two guide rails run at y 9.7-13.4, so the guide plane is 11.55
# above the base's bottom and 10.45 under the carriage's top face (y 22).
MTS_GUIDE_Y = (9.7 + 13.4) / 2
MTS_SCREW_Y = (8.54 + 15.53) / 2     # the Ø7 lead screw's axis (its nut, the thrust line), 9.97 under the carriage's top
MTS_TOP_Y = 22.0
# Worst-case axial load on the stage (seal and wiper drag plus the 4.2 N lifted), N: ../../analysis/out/fea/struct.md
# v2's percentages of the stage's 44 N (one O-ring at 10 %: 36 / 47 % in FT-1, 46 / 57 % in FT-1V; two at 15 %:
# 78 / 116 % in FT-1), and motion-alternatives/README.md's "about 25 N" for one O-ring's breakout.
AXIAL_N = {"one O-ring at 10 %, FT-1, running": 0.36 * 44, "one O-ring at 10 %, FT-1, breakout": 0.47 * 44,
           "one O-ring at 10 %, FT-1V, breakout": 0.57 * 44, "one O-ring, this run's breakout estimate": 25.0,
           "two O-rings at 15 %, FT-1, running": 0.78 * 44, "two O-rings at 15 %, FT-1, breakout": 1.16 * 44}
# The base's bottom face: Ø2.5 holes (M3 tap-drill size) 9.2-9.7 deep at these (x, z): candidates for mounting to
# the tower. The carriage's top face: the holes below (x, z relative to the carriage's center, Ø, depth).
MTS_BASE_HOLES = [(-8.1, -63.4), (8.1, -63.4), (-8.1, -38.0), (8.1, -38.0), (-8.1, -3.8), (8.1, -3.8),
                  (-12.8, -81.3), (12.8, -81.3)]
MTS_CAR_HOLES = [(0.0, 0.0, 3.3, 4.1), (0.0, 12.5, 3.0, 3.5), (0.0, -12.5, 3.0, 3.5)]
# and Ø2.5 holes (M3 tap-drill size) on the +x side only: (12.5, 12.5), (12.7, -6.35), (12.7, 6.35), (18.75, -18.75),
# (18.75, 18.75); thread sizes aren't in the STEP, so confirm them on Thorlabs' drawing before drilling the L-arm
MTS_CAR_HOLES_SIDE = [(12.5, 12.5), (12.7, -6.35), (12.7, 6.35), (18.75, -18.75), (18.75, 18.75)]

# Option B's catalog dimensions (typical sellers' drawings for these parts; see fit_check.md).
B_DIMS = dict(bk10=(60.0, 39.0, 25.0), bf10=(60.0, 39.0, 20.0), nut_len=35.0, nut_flange=40.0, nut_housing=(52.0, 30.0, 40.0),
              mgn12h=(27.0, 45.4, 13.0), rail=(12.0, 8.0), motor=(42.3, 38.0), pg5=(42.3, 36.0), shaft=20.0,
              coupler=(20.0, 25.0), pulley=(16.0, 12.0), stroke=20.0, gap=5.0)


# --------------------------------------------------------------------------------------------------
def cyl_y(r, x, y0, y1, z):
    return cq.Solid.makeCylinder(r, y1 - y0, V(x, y0, z), V(0, 1, 0))


def cyl_z(r, x, y, z0, z1):
    return cq.Solid.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))


def load(pz, piston="thorlabs"):
    d = CACHE / f"{piston}-d40-pz{pz:+.1f}"
    if not (d / "index.json").exists():
        subprocess.run([sys.executable, str(HERE / "_build_cache.py"), str(pz), piston], check=True)
    parts = []
    for r in json.loads((d / "index.json").read_text()):
        parts.append(M.Part(r["name"], cq.Shape.importBrep(str(d / r["file"])), "", r["pid"], r["sub"], r["group"]))
    return parts


def bb_gap(a, b):
    """Gap between two bounding boxes (0 if they overlap)."""
    dx = max(0.0, max(a.xmin, b.xmin) - min(a.xmax, b.xmax))
    dy = max(0.0, max(a.ymin, b.ymin) - min(a.ymax, b.ymax))
    dz = max(0.0, max(a.zmin, b.zmin) - min(a.zmax, b.zmax))
    return math.sqrt(dx * dx + dy * dy + dz * dz)


DRIVE_KEYS = ("Thorlabs MTS50", "MTS50 ", "Rod-end block", "Rod clamp screw", "Lead terminal block", "Lead pigtail",
              "AE sensor", "Piston rod", "Potted lead plug")
# the drive's own bolted or riding faces (zero distance by design)
ATTACHED = [("MTS50 L-arm", "MTS50 carriage"), ("MTS50 L-arm", "Rod-end block"), ("MTS50 tower plate", "Thorlabs MTS50"),
            ("MTS50 tower plate", "T-slot base"), ("MTS50 carriage", "Thorlabs MTS50"), ("Rod-end block", "Piston rod"),
            ("Rod-end block", "Rod clamp screw"), ("Rod-end block", "Lead terminal block"), ("Rod-end block", "Lead pigtail"),
            ("Rod-end block", "AE sensor"), ("AE sensor", "AE sensor"), ("AE sensor", "AE cable"), ("Piston rod", "Potted lead plug"),
            ("Piston rod", "Rod gland plate"), ("Piston rod", "Gland O-rings"), ("Piston rod", "Heater plate"),
            ("Piston rod", "Plate thermocouple"), ("Piston rod", "Lead pigtail"), ("Potted lead plug", "Lead pigtail"),
            ("Potted lead plug", "Plate thermocouple"), ("Lead pigtail", "Lead terminal block"),
            ("MTS50 tower plate", "Base-frame hold-down")]


def attached(a, b):
    return any((x in a and y in b) or (x in b and y in a) for x, y in ATTACHED)


def is_drive(p, L):
    if not any(k in p.name for k in DRIVE_KEYS):
        return False
    return p.shape.BoundingBox().zmin < L["under"] + 1.0      # outside the box (the rod passes the gland)


def solids_of(shape):
    """A part's solids with their bounding boxes (a compound's far-off solids are then skipped cheaply)."""
    so = shape.Solids() or [shape]
    return [(x, x.BoundingBox()) for x in so]


def pair_numbers(sa, sb):
    """Shared volume and smallest distance between two parts, over the solids that come within NEAR."""
    cand = [(x, y) for x, bx in sa for y, by in sb if bb_gap(bx, by) <= NEAR]
    if not cand:
        return 0.0, None
    vol = 0.0
    for (x, y) in cand:
        if bb_gap(x.BoundingBox(), y.BoundingBox()) == 0.0:
            v = C.common_volume(x, y)
            vol += v if v == v else 0.0
    if vol > C.VOL_TOL:
        return vol, 0.0
    d = min(x.distance(y) for x, y in cand)
    return vol, d


def check_pose(parts, L):
    """Clashes, designed contacts and the nearest parts for every drive part outside the box."""
    drive = [p for p in parts if is_drive(p, L)]
    others = [p for p in parts if p not in drive]
    bbs = {id(p): p.shape.BoundingBox() for p in parts}
    inside = L["under"] + 0.5                                     # parts wholly above the box's floor are the cassette's
    pairs = [(a, b) for i, a in enumerate(drive) for b in drive[i + 1:]] + [(a, b) for a in drive for b in others]
    pairs = [(a, b) for a, b in pairs if bbs[id(b)].zmin < inside and bbs[id(a)].zmin < inside
             and bb_gap(bbs[id(a)], bbs[id(b)]) <= NEAR]
    sol = {}
    clashes, contacts, near = [], [], []
    for a, b in pairs:
        for p in (a, b):
            if id(p) not in sol:
                sol[id(p)] = solids_of(p.shape)
        vol, d = pair_numbers(sol[id(a)], sol[id(b)])
        if vol > C.VOL_TOL:
            why = C.joint(a.name, b.name) or ("bolted or riding face" if attached(a.name, b.name) else None)
            row = dict(a=a.name, b=b.name, volume_mm3=round(vol, 1))
            (contacts if why else clashes).append({**row, **({"why": why} if why else {})})
            continue
        if d is None or attached(a.name, b.name) or C.joint(a.name, b.name):
            continue
        rel = (a.group == "piston") != (b.group == "piston")       # one rides on the carriage, the other doesn't
        near.append(dict(a=a.name, b=b.name, min_dist_mm=round(d, 2), relative_motion=rel))
    near.sort(key=lambda r: r["min_dist_mm"])
    return drive, clashes, contacts, near


TARGETS = {"box floor": "Saginaw", "gland plate MK-07": "Rod gland plate", "gland screws": "Gland screws",
           "base rails (bench)": "T-slot base", "AE cable": "AE cable", "heater and TC harness": "Heater and thermocouple harness",
           "AE sensor and hold-down": "AE sensor", "stage body": "Thorlabs MTS50", "tower and bracket plate": "MTS50 tower plate"}


def named_targets(near):
    """For each part the directive names: its closest drive part within NEAR (designed contacts and bolted faces apart)."""
    out = {}
    for label, key in TARGETS.items():
        rows = [r for r in near if key in r["a"] or key in r["b"]]
        out[label] = (dict(min_dist_mm=rows[0]["min_dist_mm"], between=[rows[0]["a"], rows[0]["b"]],
                           relative_motion=rows[0]["relative_motion"]) if rows else f"nothing within {NEAR:.0f} mm")
    return out


def byname(parts, key):
    return [p for p in parts if p.name.startswith(key)][0]


# --------------------------------------------------------------------------------------------------
def moments(parts):
    """Lever arms from the rod and the powder plane to the MTS50's carriage."""
    car = byname(parts, "MTS50 carriage").shape.BoundingBox()
    y_face = car.ymin                                             # the carriage's top face, toward the rod (-y)
    y_base = y_face + VEN.MTS["h"]                                # the base's bottom face (on the tower)
    y_guide = y_base - MTS_GUIDE_Y
    y_screw = y_base - MTS_SCREW_Y
    zc = (car.zmin + car.zmax) / 2
    arm_axial = y_screw                                           # rod axis (y 0) to the lead screw (the thrust line)
    arm_side_z = 0.0 - zc                                         # powder plane (z 0) to the carriage's center
    return dict(carriage_center_z=round(zc, 2), carriage_face_y=round(y_face, 2), guide_plane_y=round(y_guide, 2),
                screw_axis_y=round(y_screw, 2), base_back_y=round(y_base, 2),
                axial_load_moments_Nm={k: round(f * arm_axial / 1000, 2) for k, f in AXIAL_N.items()},
                axial_load_pitch_Nm_per_N=round(arm_axial / 1000, 4),
                side_push_yaw_Nm_per_N=round(arm_side_z / 1000, 4),
                side_push_roll_Nm_per_N=round(y_guide / 1000, 4),
                recoater_cap_N_for_0p7Nm=round(CAP_NM / (arm_side_z / 1000), 2))


def tower_compliance(parts, t_list=(10.0, 12.7, 15.0, 19.05, 20.0)):
    """Vertical give at the rod from the tower plate's bending: a cantilever from the bracket plate, loaded by the
    offset rod's axial force where the stage's lead screw takes its thrust (one end or the other; the STEP doesn't
    say which). An estimate: the stage's own guide, the bolted joints and the bracket plate add to it."""
    twr = sorted(byname(parts, "MTS50 tower plate").shape.Solids(), key=lambda s: s.BoundingBox().zlen, reverse=True)
    tb = twr[0].BoundingBox()                                    # the tall one is the tower, the flat one the plate
    width, z_root = tb.xlen, tb.zmin
    stage = byname(parts, "Thorlabs MTS50").shape.BoundingBox()
    rows = []
    for where, zs in (("motor end", -91.85), ("front end", -1.85)):   # the lead screw's two ends (STEP z)
        h = stage.zmax - VEN.MTS["front"] + zs - z_root
        for t in t_list:
            d = tb.ymin + t / 2                                  # rod axis (y 0) to the tower's mid-plane
            inertia = width * t ** 3 / 12.0
            um_per_N = d * d * h / (E_AL * inertia) * 1000.0
            rows.append(dict(thrust_at=where, t_mm=t, width_mm=round(width, 1), load_height_mm=round(h, 1),
                             offset_mm=round(d, 1), um_per_N=round(um_per_N, 3), N_per_um=round(1 / um_per_N, 2)))
    return rows


# --------------------------------------------------------------------------------------------------
def bridge_pieces(parts, top_parts):
    """The model's rough pieces (as_modeled) and drawn versions with holes; STEP for each, DXF for the plates."""
    OUT.mkdir(exist_ok=True)
    arm = byname(parts, "MTS50 L-arm").shape
    tp = sorted(byname(parts, "MTS50 tower plate").shape.Solids(), key=lambda s: s.BoundingBox().zlen, reverse=True)
    tower, plate = tp[0], tp[1]
    for nm, sh in (("l-arm_as-modeled", arm), ("tower-plate_as-modeled", tower), ("bracket-plate-slotted_as-modeled", plate)):
        cq.exporters.export(cq.Workplane().add(sh), str(OUT / f"{nm}.step"))
    ab, tb, pb = arm.BoundingBox(), tower.BoundingBox(), plate.BoundingBox()
    car = byname(parts, "MTS50 carriage").shape.BoundingBox()
    blk = byname(parts, "Rod-end block").shape.BoundingBox()
    zc = (car.zmin + car.zmax) / 2
    info = {}

    # L-arm, drawn: the model's two plates as one piece; 4 x M6 tapped under the block (its Ø6.6 holes at +-25, +-12.5);
    # the vertical plate drilled to the carriage's holes (countersunk from the rod side: the block sits 4 mm away).
    t_h = blk.zmin - ab.zmin
    arm_v = cq.Workplane("XY").box(car.xlen, car.ymin - (blk.ymax + 4.0), ab.zmax - ab.zmin, centered=(True, False, False)) \
        .translate((0, blk.ymax + 4.0, ab.zmin))
    arm_h = cq.Workplane("XY").box(blk.xlen, car.ymin - blk.ymin, t_h, centered=(True, False, False)).translate((0, blk.ymin, ab.zmin))
    la = arm_v.union(arm_h)
    for a in (-25.0, 25.0):
        for b in (-12.5, 12.5):
            la = la.cut(cyl_z(2.5, a, b, ab.zmin - 1, ab.zmin + t_h + 1))   # M6 tap drill Ø5.0
    yv = car.ymin
    for (x, z, dia, _depth) in MTS_CAR_HOLES:
        clear = 4.5
        # the carriage's local x across maps to world -x, its z along travel to world +z (see ft_model.py's plane)
        la = la.cut(cyl_y(clear / 2, -x, blk.ymax + 3.0, yv + 1.0, zc + z))
        la = la.cut(cq.Solid.makeCone(4.5, 0.0, 4.5, V(-x, blk.ymax + 4.0 - 0.01, zc + z), V(0, 1, 0)))   # 90 deg countersink
    la_shape = la.val()
    cq.exporters.export(la, str(OUT / "l-arm_drawn.step"))
    lb = la_shape.BoundingBox()
    info["l-arm"] = dict(overall_mm=[round(lb.xlen, 1), round(lb.ylen, 1), round(lb.zlen, 1)], vertical_plate_t_mm=round(car.ymin - blk.ymax - 4.0, 1),
                         horizontal_plate_t_mm=round(t_h, 1),
                         holes="4 x M6 tapped through the horizontal plate at (+-25, +-12.5) under the rod-end block "
                               "(Ø5.0 tap drill); the vertical plate drilled 3 x Ø4.5 on the carriage's center line (its "
                               "center and 12.5 mm either side along the travel), 90 deg countersunk from the rod side for "
                               "M4 flat heads: the STEP's holes there are Ø3.3 (center) and Ø3.0, so confirm the threads")

    # Tower plate, drawn 20 mm thick (see tower_compliance), the stage on its -y face; holes at the base's Ø2.5 holes
    # (Ø3.4 through, Ø6.5 counterbores from the back); 2 x M6 tapped in its bottom edge to the bracket plate.
    t_t = 20.0
    twr = cq.Workplane("XY").box(tb.xlen, t_t, tb.zlen, centered=(True, False, False)).translate((0, tb.ymin, tb.zmin))
    stage = byname(parts, "Thorlabs MTS50").shape.BoundingBox()
    z_front = stage.zmax - VEN.MTS["front"]                       # the STEP's z = 0 (front end of the base)
    for x, z in MTS_BASE_HOLES:
        wx, wz = -x, z_front + z
        twr = twr.cut(cyl_y(1.7, wx, tb.ymin - 1, tb.ymin + t_t + 1, wz))
        twr = twr.cut(cyl_y(3.25, wx, tb.ymin + t_t - 3.3, tb.ymin + t_t + 1, wz))
    for x in (-18.0, 18.0):
        twr = twr.cut(cyl_z(2.5, x, tb.ymin + t_t / 2, tb.zmin - 1, tb.zmin + 15))
    cq.exporters.export(twr, str(OUT / "tower-plate_drawn.step"))
    info["tower plate"] = dict(overall_mm=[round(tb.xlen, 1), t_t, round(tb.zlen, 1)],
                               holes="8 x Ø3.4 through with Ø6.5 x 3.3 counterbores from the back, at the MTS50 base's "
                                     "Ø2.5 holes (M3 taps to confirm); 2 x M6 x 15 tapped in the bottom edge at x +-18")

    # Bracket plate, second copy: MK-15a's outline, the stage's slot, 4 x Ø6.6 to the base rails' T-nuts (as MK-15a),
    # 2 x Ø6.6 counterbored from below for the tower's M6 screws.
    pt = pb.zlen
    bp = cq.Workplane("XY").box(pb.xlen, pb.ylen, pt, centered=(True, False, False)).translate((0, pb.ymin, pb.zmin))
    slot_y0 = stage.ymin - 2.0
    slot = cq.Workplane("XY").box(48.0, tb.ymin + 1.0 - slot_y0, pt + 2, centered=(True, False, False)).translate((0, slot_y0, pb.zmin - 1))
    bp = bp.cut(slot)
    yc = P["deck_c"][1]
    ry = (yc - P["rail_dy"], yc + P["rail_dy"])
    for a in (-70.0, 70.0):
        for y_ in ry:
            bp = bp.cut(cyl_z(3.3, a, y_, pb.zmin - 1, pb.zmax + 1))
    for x in (-18.0, 18.0):
        bp = bp.cut(cyl_z(3.3, x, tb.ymin + t_t / 2, pb.zmin - 1, pb.zmax + 1))
        bp = bp.cut(cyl_z(5.5, x, tb.ymin + t_t / 2, pb.zmin - 1, pb.zmin + 6.5))
    cq.exporters.export(bp, str(OUT / "bracket-plate-slotted_drawn.step"))
    info["bracket plate (second copy)"] = dict(overall_mm=[round(pb.xlen, 1), round(pb.ylen, 1), round(pt, 1)],
                                               slot_mm=[48.0, round(tb.ymin + 1.0 - slot_y0, 1)],
                                               rails_y=[round(y_, 2) for y_ in ry],
                                               holes="4 x Ø6.6 at (+-70, the base rails' y) for M6 T-nuts, as MK-15a; "
                                                     "2 x Ø6.6 with Ø11 x 6.5 counterbores from below for the tower")
    # DXF outlines of the plates (top view of the bracket plate, front view of the tower)
    try:
        cq.exporters.export(bp.section(pb.zmax - 1.0), str(OUT / "bracket-plate-slotted_top.dxf"))   # above the counterbores
        cq.exporters.export(twr.faces("<Y").workplane().add(twr.val()).section(), str(OUT / "tower-plate_front.dxf"))
    except Exception as e:     # noqa: BLE001
        info["dxf_error"] = repr(e)
    return info, dict(l_arm=la_shape, tower=twr.val(), plate=bp.val())


def drawn_fit(parts_by_pose, drawn):
    """The drawn pieces against the build (in place of the model's rough ones), at each pose."""
    rows = []
    for pose, parts in parts_by_pose.items():
        L = M.levels("FT-1")
        arm0 = byname(parts_by_pose["bottom"], "MTS50 L-arm").shape.BoundingBox()
        arm = byname(parts, "MTS50 L-arm").shape.BoundingBox()
        dz = arm.zmin - arm0.zmin
        shapes = {"L-arm (drawn)": drawn["l_arm"].moved(cq.Location(V(0, 0, dz))), "tower plate (drawn, 20 mm)": drawn["tower"],
                  "bracket plate (drawn)": drawn["plate"]}
        skip = ("MTS50 L-arm", "MTS50 tower plate", "Rod-end block", "Thorlabs MTS50", "MTS50 carriage", "T-slot base",
                "Base-frame hold-down")
        for nm, sh in shapes.items():
            sb = sh.BoundingBox()
            best = (1e9, "")
            for p in parts:
                if any(k in p.name for k in skip) and not (nm.startswith("tower") and p.name.startswith("MTS50 carriage")):
                    continue
                pb = p.shape.BoundingBox()
                if bb_gap(sb, pb) > NEAR:
                    continue
                v = C.common_volume(sh, p.shape) if bb_gap(sb, pb) == 0 else 0.0
                if v > C.VOL_TOL:
                    rows.append(dict(pose=pose, piece=nm, part=p.name, clash_mm3=round(v, 1)))
                    continue
                d = sh.distance(p.shape)
                if d < best[0]:
                    best = (d, p.name)
            rows.append(dict(pose=pose, piece=nm, nearest=best[1], min_dist_mm=round(best[0], 2)))
    return rows


# --------------------------------------------------------------------------------------------------
def bed_checks(parts, pz):
    """ft_checks.piston_checks on the Ø40 bed (it ran on the T3 only): everything that moves with the piston against
    everything that doesn't, inside the box too (exact boolean, solid by solid, where bounding boxes overlap; the
    JOINTS apart), the heater plate's bottom over the deck, and the rope wiper still inside the well's bore."""
    movers = [p for p in parts if p.group == "piston"]
    statics = [p for p in parts if p.group != "piston"]
    sol, clash = {}, []
    for m_ in movers:
        mbb = m_.shape.BoundingBox()
        for s_ in statics:
            if bb_gap(mbb, s_.shape.BoundingBox()) > 0 or C.joint(m_.name, s_.name):
                continue
            for p in (m_, s_):
                if id(p) not in sol:
                    sol[id(p)] = solids_of(p.shape)
            v = 0.0
            for x, bx in sol[id(m_)]:
                for y, by in sol[id(s_)]:
                    if bb_gap(bx, by) == 0:
                        w = C.common_volume(x, y)
                        v += w if w == w else 0.0
            if v > C.VOL_TOL:
                clash.append(dict(mover=m_.name, part=s_.name, volume_mm3=round(v, 1)))
    hp = [p for p in parts if p.name.startswith("Heater plate")][0].shape.BoundingBox()
    deck = [p for p in parts if p.name.startswith("Deck plate")][0].shape.BoundingBox()
    return dict(n_movers=len(movers), clashes=clash, plate_bottom_above_deck_mm=round(hp.zmin - deck.zmax, 2),
                rope_inside_bore=bool(pz - P["sub_t"] - 7 - P["rope"] > -P["well"][2]))


# --------------------------------------------------------------------------------------------------
def kdc101_spot(parts):
    """A 60 x 62.2 x 82 box (the KDC101's envelope from Thorlabs' STEP, on its side) on the bracket plate beside the
    tower: clashes, and the cable run from the stage's motor end."""
    stage = byname(parts, "Thorlabs MTS50").shape.BoundingBox()
    plate = sorted(byname(parts, "MTS50 tower plate").shape.Solids(), key=lambda s: s.BoundingBox().zlen)[0].BoundingBox()
    out = []
    spots = {"behind the tower, on the bracket plate": (-30.0, 76.0), "-x of the tower, on the bracket plate": (-91.0, 30.0),
             "+x of the tower, on the bracket plate": (31.0, 30.0)}
    for nm, (x0, y0) in spots.items():
        k = cq.Workplane("XY").box(60.0, 62.2, 82.0, centered=False).translate((x0, y0, plate.zmax)).val()
        hits = []
        for p in parts:
            if p.name.startswith("MTS50 tower plate"):
                continue
            if bb_gap(k.BoundingBox(), p.shape.BoundingBox()) == 0:
                v = C.common_volume(k, p.shape)
                if v > C.VOL_TOL:
                    hits.append(p.name)
        motor_end = (0.0, (stage.ymin + stage.ymax) / 2, stage.zmin)
        conn = (x0 + 30.0, y0, plate.zmax + 20.0)
        run = sum((a - b) ** 2 for a, b in zip(motor_end, conn)) ** 0.5
        kb = k.BoundingBox()
        gaps = []
        for p in parts:                                          # the nearest parts within 10 mm, solid by solid
            if p.name.startswith("MTS50 tower plate") or bb_gap(kb, p.shape.BoundingBox()) > 10.0:
                continue
            ds = [x.distance(k) for x, bx in solids_of(p.shape) if bb_gap(kb, bx) <= 10.0]
            if ds:
                gaps.append((round(min(ds), 1), p.name))
        gaps = sorted(gaps)[:3]
        out.append(dict(spot=nm, box_x=[x0, x0 + 60.0], box_y=[y0, y0 + 62.2], box_z=[round(plate.zmax, 1), round(plate.zmax + 82.0, 1)],
                        clashes=hits, nearest=gaps, straight_run_mm=round(run), cable_mm=500))
    return out


# --------------------------------------------------------------------------------------------------
def option_b(parts_bottom, parts_top):
    """B's stack heights, and its box model beside the rod (in A's place) against the build."""
    d = B_DIMS
    L = M.levels("FT-1")
    blk_b = byname(parts_bottom, "Rod-end block").shape.BoundingBox()
    blk_t = byname(parts_top, "Rod-end block").shape.BoundingBox()
    plate = sorted(byname(parts_bottom, "MTS50 tower plate").shape.Solids(), key=lambda s: s.BoundingBox().zlen)[0].BoundingBox()
    under = dict(available_mm=round(blk_b.zmin - plate.zmax, 1), available_at_top_mm=round(blk_t.zmin - plate.zmax, 1),
                 available_from_bench_mm=round(blk_b.zmin - P["bench_z"], 1),
                 available_from_bench_at_top_mm=round(blk_t.zmin - P["bench_z"], 1))
    # what fills the column under the rod (B's 60 x 45 footprint) from the bench up to the block at the stroke's bottom
    col = cq.Workplane("XY").box(60.0, 45.0, blk_b.zmin - P["bench_z"], centered=(True, True, False)) \
        .translate((0, 0, P["bench_z"])).val()
    cb, occ = col.BoundingBox(), []
    for p in parts_bottom:
        if p.group == "piston" or bb_gap(cb, p.shape.BoundingBox()) > 0:
            continue
        v = sum(C.common_volume(x, col) for x, bx in solids_of(p.shape) if bb_gap(bx, cb) == 0)
        if v > C.VOL_TOL:
            occ.append(dict(part=p.name, volume_mm3=round(v)))
    under["column_from_bench_occupied_by"] = occ
    rails = [x.BoundingBox() for x in byname(parts_bottom, "T-slot base").shape.Solids()]
    under["base_rails_at_bench"] = [dict(x=[round(r.xmin, 1), round(r.xmax, 1)], y=[round(r.ymin, 1), round(r.ymax, 1)])
                                    for r in rails if r.zmax < P["bench_z"] + 31]
    screw = d["bk10"][2] + d["gap"] + d["nut_housing"][2] + d["stroke"] + d["gap"] + d["bf10"][2]
    inline = screw + d["coupler"][1] + d["shaft"] + d["pg5"][1] + d["motor"][1]
    beside = dict(available_from_bracket_plate_mm=round(L["under"] - 2.0 - plate.zmax, 1),
                  available_from_bench_mm=round(L["under"] - 2.0 - P["bench_z"], 1))
    res = dict(screw_module_mm=screw, inline_motor_stack_mm=inline, under_the_rod=under, beside_the_rod=beside,
               platform_on_top_of_screw_module_mm=screw + 10.0)
    # box model, folded motor: screw module (60 x 45 deep) with its front face where the MTS50's carriage face is,
    # its nut housing (the carriage) centred where the MTS50 carriage is at the stroke's bottom; the motor beside it
    # at +x with its shaft down to a GT2 belt under the BK10.
    car = byname(parts_bottom, "MTS50 carriage").shape.BoundingBox()
    y0 = car.ymin                                                # B's carriage face where the MTS50's is
    z_belt = plate.zmax + 2.0                                    # a GT2 belt layer 2 mm over the bracket plate
    z0 = z_belt + d["pulley"][1] + 2.0                           # the screw module (BK10 at its bottom) on top of it
    mod = cq.Workplane("XY").box(60.0, 45.0, screw, centered=(True, False, False)).translate((0, y0, z0)).val()
    pul = cq.Workplane("XY").box(110.0, 30.0, d["pulley"][1], centered=False).translate((-30.0, y0 + 5.0, z_belt)).val()
    z_m = z_belt + d["pulley"][1] + d["shaft"] - d["pulley"][1]  # the gearbox face: its shaft reaches down to the pulley
    mot = cq.Workplane("XY").box(d["motor"][0], d["motor"][0], d["pg5"][1] + d["motor"][1], centered=False) \
        .translate((36.0, y0 + 1.0, z_m)).val()
    zc_b = z0 + d["bk10"][2] + d["gap"] + d["nut_housing"][2] / 2   # B's carriage center at the stroke's bottom
    res["carriage_center_z_at_bottom"] = round(zc_b, 1)
    car_mts = byname(parts_bottom, "MTS50 carriage").shape.BoundingBox()
    res["carriage_center_vs_mts50_mm"] = round(zc_b - (car_mts.zmin + car_mts.zmax) / 2, 1)
    rows = []
    for nm, sh in (("screw module", mod), ("belt and pulleys", pul), ("motor + PG5 beside", mot)):
        hits, best = [], (1e9, "")
        for p in parts_bottom:
            if any(k in p.name for k in ("MTS50", "Thorlabs MTS50", "T-slot base")):
                continue
            pb = p.shape.BoundingBox()
            g = bb_gap(sh.BoundingBox(), pb)
            if g > NEAR:
                continue
            if g == 0 and C.common_volume(sh, p.shape) > C.VOL_TOL:
                hits.append(p.name)
                continue
            dd = sh.distance(p.shape)
            if dd < best[0]:
                best = (dd, p.name)
        sb = sh.BoundingBox()
        rows.append(dict(piece=nm, z=[round(sb.zmin, 1), round(sb.zmax, 1)], y=[round(sb.ymin, 1), round(sb.ymax, 1)],
                         x=[round(sb.xmin, 1), round(sb.xmax, 1)], clashes=hits, nearest=best[1], min_dist_mm=round(best[0], 2)))
    res["box_model_beside_the_rod"] = rows
    res["box_model_above_bracket_plate_mm"] = round(min(r["z"][0] for r in rows) - plate.zmax, 1)
    res["box_model_below_box_mm"] = round(L["under"] - max(r["z"][1] for r in rows), 1)
    return res


# --------------------------------------------------------------------------------------------------
def main():
    t0 = time.time()
    L = M.levels("FT-1")
    parts_by_pose = {k: load(v) for k, v in POSES.items()}
    print(f"loaded {len(parts_by_pose)} builds in {time.time() - t0:.0f} s", flush=True)
    res = dict(state="FT-1, bed d40, piston thorlabs", poses={})
    for pose, pz in POSES.items():
        parts = parts_by_pose[pose]
        drive, clashes, contacts, near = check_pose(parts, L)
        blk = byname(parts, "Rod-end block").shape.BoundingBox()
        gland = byname(parts, "Rod gland plate").shape.BoundingBox()
        arm = byname(parts, "MTS50 L-arm").shape.BoundingBox()
        plate = sorted(byname(parts, "MTS50 tower plate").shape.Solids(), key=lambda s: s.BoundingBox().zlen)[0].BoundingBox()
        stage = byname(parts, "Thorlabs MTS50").shape.BoundingBox()
        s = pz - P["pz_bot"]
        res["poses"][pose] = dict(pz=pz, stage_pos_mm=s, stage_travel_mm=VEN.MTS["travel"], n_drive_parts=len(drive),
                                  clashes=clashes, designed_contacts=contacts, nearest=near[:14],
                                  moving_vs_fixed=[r for r in near if r["relative_motion"]][:12],
                                  named_targets=named_targets(near),
                                  block_top_below_gland_mm=round(gland.zmin - blk.zmax, 2),
                                  arm_bottom_above_bracket_plate_mm=round(arm.zmin - plate.zmax, 2),
                                  stage_bottom_above_bracket_plate_mm=round(stage.zmin - plate.zmax, 2),
                                  stage_top_below_box_mm=round(L["under"] - stage.zmax, 2),
                                  moments=moments(parts))
        print(f"{pose}: {len(drive)} drive parts, {len(clashes)} clashes, {len(contacts)} designed contacts "
              f"({time.time() - t0:.0f} s)", flush=True)
    top = res["poses"]["top"]
    res["travel"] = dict(stroke_used_mm=[0.0, 20.0], ftctl_build_range_mm=[0.3, 15.5],
                         block_meets_gland_at_stage_pos_mm=round(20.0 + top["block_top_below_gland_mm"], 2),
                         unused_travel_above_mm=round(VEN.MTS["travel"] - 20.0, 1))
    res["tower_compliance"] = tower_compliance(parts_by_pose["bottom"])
    info, drawn = bridge_pieces(parts_by_pose["bottom"], parts_by_pose["top"])
    res["bridge_pieces"] = info
    res["drawn_fit"] = drawn_fit(parts_by_pose, drawn)
    print(f"bridge pieces ({time.time() - t0:.0f} s)", flush=True)
    res["kdc101"] = kdc101_spot(parts_by_pose["bottom"])
    res["option_b"] = option_b(parts_by_pose["bottom"], parts_by_pose["top"])
    res["bed_checks"] = {pose: bed_checks(parts_by_pose[pose], POSES[pose]) for pose in ("bottom", "top")}
    res["runtime_s"] = round(time.time() - t0)
    (HERE / "fit_check.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({k: res[k] for k in ("travel", "tower_compliance", "kdc101", "option_b")}, indent=1, default=str))
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    if "--tower-only" in sys.argv:         # redo the tower's compliance in an existing fit_check.json (main() runs it too)
        _res = json.loads((HERE / "fit_check.json").read_text())
        _res["tower_compliance"] = tower_compliance(load(POSES["bottom"]))
        (HERE / "fit_check.json").write_text(json.dumps(_res, indent=1, default=str))
        print(json.dumps(_res["tower_compliance"], indent=1))
    elif "--bed-only" in sys.argv:           # add the bed checks to an existing fit_check.json (main() runs them too)
        _res = json.loads((HERE / "fit_check.json").read_text())
        _res["bed_checks"] = {k: bed_checks(load(POSES[k]), POSES[k]) for k in ("bottom", "top")}
        (HERE / "fit_check.json").write_text(json.dumps(_res, indent=1, default=str))
        print(json.dumps(_res["bed_checks"], indent=1))
    else:
        main()
