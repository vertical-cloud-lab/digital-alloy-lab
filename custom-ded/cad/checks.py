"""Checks on the CuDED-1 model (model.py), issue 469.

(a) Clashes: every part pair whose bounding boxes overlap is intersected - OpenCascade exact booleans for solid
    pairs, manifold3d mesh booleans when a tube or robot mesh is involved. A shared volume above VOL_TOL is a clash
    unless the pair is a designed contact (JOINTS). Each pair is reported in the first build state holding both.
(b) Motion sweep (python-fcl): the head group with its fiber, hoses and bellows over the full Z stroke; the bed
    groups over the full XY travel; the bed with the 40 mm test wall against the head at every Z; the door swing.
(c) Nozzle stand-off, powder focus and bellows length against Z; the bellows seat as the design notes wrote it.
(d) Fiber bend radius along its route at five Z positions; the powder hose's S-span; the fiber's length budget.
(e) Glove-port reach to the plate corners (reach ~600 mm from the port: an estimate).
(f) Robot variant: UR12e analytic IK (validated by FK round trip) for the nozzle vertical at the working stand-off
    over the 150 x 150 plate and a 40 mm wall, joint limits, singularity margins, link-to-table clearance, for
    MiR250 docking errors of +-10 mm and +-1 degree.
Also: footprint, height, module widths against a 36 in. door, mass roll-up.

Run:  python custom-ded/cad/checks.py          # writes out/checks.json and out/checks.md (~1-3 min, < 1.5 GB)
"""
from __future__ import annotations

import itertools
import json
import math
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import model as M  # noqa: E402

OUT = HERE / "out"


def DZ():
    """How far the variant moved everything above the lower bay (0 for the baseline)."""
    return M.RACK_DZ if M.VARIANT == "rack" else 0.0
VOL_TOL = 0.5  # mm3

# Designed contacts: (name fragment A, name fragment B, why). Matched in either order.
JOINTS = [
    ("Leveling feet", "Frame posts", "foot under the post"),
    ("Frame posts", "Frame rails", "welded frame"),
    ("Frame rails", "Chamber floor plate", "plate on its rails"),
    ("Frame rails", "Chamber roof plate", "plate on its rails"),
    ("Frame posts", "Chamber floor plate", "plate notched around the post"),
    ("Frame posts", "Chamber roof plate", "plate notched around the post"),
    ("XY base plate", "Chamber floor plate", "bolted to the floor"),
    ("Y ballscrew module", "XY base plate", "bolted"),
    ("Y carriage plate", "Y ballscrew module", "carriage on its module"),
    ("X ballscrew module", "Y carriage plate", "upper module on the lower carriage"),
    ("X carriage / table top", "X ballscrew module", "carriage on its module"),
    ("Y bellows covers", "Y ballscrew module", "cover on the screw"),
    ("X bellows covers", "X ballscrew module", "cover on the screw"),
    ("Y bellows covers", "Y carriage plate", "cover ends at the carriage"),
    ("X bellows covers", "X carriage / table top", "cover ends at the carriage"),
    ("Calcium-silicate insulation", "X carriage / table top", "insulation on the table"),
    ("Ceramic standoffs", "Calcium-silicate insulation", "standoffs in their holes"),
    ("Ceramic standoffs", "X carriage / table top", "standoff on the table"),
    ("Ceramic standoffs", "Heater plate", "heater plate on the standoffs"),
    ("Heater plate", "Calcium-silicate insulation", "plate on the board"),
    ("Cartridge heaters", "Heater plate", "heaters in their bores"),
    ("Substrate 150", "Heater plate", "substrate on the heater"),
    ("Low toe clamps", "Heater plate", "clamp heel on the heater plate"),
    ("Power-meter bracket", "Power-meter head", "head on its bracket"),
    ("Power-meter bracket", "X carriage / table top", "bracket bolted to the table's front face"),
    ("Buck-boost transformer", "HEPA exhaust housing", "transformer on the housing's lid shelf"),
    ("Low toe clamps", "Substrate 150", "clamp toe on the substrate edge"),
    ("Type-K thermocouple", "Heater plate", "probe in its hole"),
    ("Test wall", "Substrate 150", "the build on its substrate"),
    ("Water-cooled 4-jet nozzle", "Protective window cartridge", "stacked head modules"),
    ("Protective window cartridge", "Focusing module", "stacked head modules"),
    ("Focusing module", "Collimator", "stacked head modules"),
    ("Collimator", "QBH receiver", "stacked head modules"),
    ("QBH receiver", "QBH connector", "connector in its receiver"),
    ("Powder inlet barbs", "Water-cooled 4-jet nozzle", "barbs screwed into the head"),
    ("Powder inlet barbs", "Focusing module", "barbs screwed into the head"),
    ("Powder hoses, ring to jets", "Powder inlet barbs", "hose on its barb"),
    ("Powder hoses, ring to jets", "Powder distributor ring", "hose on the ring's outlet"),
    ("Powder hose, plate gland to ring", "Powder distributor ring", "hose on the ring's inlet"),
    ("Powder hose, plate gland to ring", "Plate gland", "hose through its gland"),
    ("Powder hose, plate gland to ring", "Bellows top flange", "hose through the plate's gland hole"),
    ("Powder hose, plate gland to ring", "Head clamp block", "hose passes the block's relief"),
    ("Plate gland", "Bellows top flange", "gland in the plate"),
    ("Plate gland", "Head clamp block", "gland inside the block's relief"),
    ("Bellows top flange", "Collimator", "plate clamps the head"),
    ("Head clamp block", "Bellows top flange", "block bolted on the plate"),
    ("Head clamp block", "Collimator", "block clamps the head"),
    ("Head clamp block", "QBH receiver", "block around the receiver"),
    ("Z arm", "Head clamp block", "arm bolted to the block"),
    ("Z arm", "Z carriage plate", "arm bolted to the carriage"),
    ("Z carriage plate", "Z ballscrew module", "carriage on its module"),
    ("Z ballscrew module", "Z column plate", "module bolted to the column"),
    ("Z ballscrew module", "Chamber roof plate", "module stands on the roof"),
    ("Z column plate", "Chamber roof plate", "column welded to the roof"),
    ("Z column gussets", "Z column plate", "gussets welded"),
    ("Z column gussets", "Chamber roof plate", "gussets welded"),
    ("Bellows seat collar", "Chamber roof plate", "collar welded into the roof"),
    ("Bellows lower flange", "Bellows seat collar", "flange bolted to the collar's seat"),
    ("Fabric bellows", "Bellows lower flange", "bellows on its flange"),
    ("Fabric bellows", "Bellows top flange", "bellows on the clamp plate"),
    ("Main powder hose", "Plate gland elbow", "hose on the gland's elbow"),
    ("Plate gland elbow", "Plate gland", "elbow on the gland"),
    ("Plate gland elbow", "Head clamp block", "elbow inside the block's relief"),
    ("Plate gland elbow", "Powder hose, plate gland to ring", "hose continues through the gland"),
    ("Main powder hose", "Y mixer", "hose on the mixer outlet"),
    ("Main powder hose", "Hood over Z tower", "hose passes the hood's brush slot"),
    ("Feeder 1 outlet hose", "Y mixer", "hose on the mixer inlet"),
    ("Feeder 2 outlet hose", "Y mixer", "hose on the mixer inlet"),
    ("Feeder 1 outlet hose", "Powder feeder 1", "hose on the feeder outlet"),
    ("Feeder 2 outlet hose", "Powder feeder 2", "hose on the feeder outlet"),
    ("Powder feeder", "Feeder shelf", "feeder on the shelf"),
    ("Feeder shelf", "Frame posts", "shelf bolted to the frame"),
    ("Feeder shelf", "Frame rails", "shelf bolted to the frame"),
    ("Feeder shelf", "Chamber floor plate", "bracket beside the plate edge"),
    ("Feeder shelf", "Chamber roof plate", "shelf bracket at the plate edge"),
    ("Cooling skid", "Drip tray", "skid in its tray"),
    ("Brazed-plate heat exchanger", "Cooling skid", "HX inside the skid"),
    ("Brazed-plate heat exchanger", "Drip tray", "HX on the tray (inside the skid envelope)"),
    ("Laser shelf", "Cooling skid", "shelf over the skid"),
    ("Fiber laser", "Laser shelf", "laser on its shelf"),
    ("Laser shelf", "Frame rails", "shelf on the rails"),
    ("Drip tray", "Frame rails", "tray on the floor rails"),
    ("Electrical cabinet", "Frame rails", "cabinet on the floor rails"),
    ("HEPA exhaust housing", "Frame rails", "housing on the floor rails"),
    ("Cooling skid", "Frame rails", "skid footprint on the rails"),
    ("Gas panel", "Lower-bay side and back skins", "panel bolted on the side skin"),
    ("Gas panel", "Frame rails", "panel bolted to the frame"),
    ("O2 analyzer", "Frame rails", "analyzer on the frame side"),
    ("O2 analyzer", "Frame posts", "analyzer on the frame side"),
    ("Exhaust hose", "Chamber floor plate", "hose through its grommet"),
    ("Exhaust hose", "Exhaust elbow", "hose on the elbow"),
    ("Exhaust hose", "HEPA exhaust housing", "hose into the housing's inlet"),
    ("Exhaust elbow", "Chamber right wall", "elbow on the port"),
    ("Exhaust elbow", "Exhaust port", "elbow on the port"),
    ("Exhaust port", "Chamber right wall", "port through the wall"),
    ("Process fiber", "Fiber laser", "fiber leaves the laser's front panel"),
    ("Process fiber", "QBH connector", "fiber in its connector"),
    ("Process fiber", "Chamber floor plate", "fiber through its grommet"),
    ("Process fiber", "Chamber roof plate", "fiber through its grommet"),
    ("Process fiber", "Hood over Z tower", "fiber enters the hood through its notch"),
    ("Chamber left wall", "Chamber floor plate", "wall on the floor (gasketed)"),
    ("Chamber right wall", "Chamber floor plate", "wall on the floor (gasketed)"),
    ("Chamber back wall", "Chamber floor plate", "wall on the floor (gasketed)"),
    ("Chamber front plate", "Chamber floor plate", "wall on the floor (gasketed)"),
    ("Chamber left wall", "Chamber roof plate", "roof on the wall (gasketed)"),
    ("Chamber right wall", "Chamber roof plate", "roof on the wall (gasketed)"),
    ("Chamber back wall", "Chamber roof plate", "roof on the wall (gasketed)"),
    ("Chamber front plate", "Chamber roof plate", "roof on the wall (gasketed)"),
    ("Chamber back wall", "Chamber left wall", "corner seam"), ("Chamber back wall", "Chamber right wall", "corner seam"),
    ("Chamber front plate", "Chamber left wall", "corner seam"), ("Chamber front plate", "Chamber right wall", "corner seam"),
    ("Front door", "Laser-safety window frame", "frame bolted on the door"),
    ("Front door", "Laser-safety window 300", "window in the door"),
    ("Laser-safety window frame", "Laser-safety window 300", "window in its frame"),
    ("Front door", "Glove ports", "ports through the door"),
    ("Door hinges", "Front door", "hinge leaf on the door"),
    ("Door hinges", "Chamber front plate", "hinge leaf on the front plate"),
    ("Door interlock switches", "Chamber front plate", "switches on the front plate"),
    ("Front door", "Chamber front plate", "door on its gasket"),
    ("LED light bar", "Chamber roof plate", "light under the roof"),
    ("Ar diffuser plenums", "Chamber back wall", "plenum on the back wall"),
    ("Ar diffuser plenums", "Chamber floor plate", "plenum near the floor"),
    ("O2 sample port", "Chamber back wall", "port through the wall"),
    ("Lower-bay side and back skins", "Frame rails", "skins on the frame"),
    ("Lower-bay side and back skins", "Frame posts", "skins on the frame"),
    ("Lower-bay front doors", "Frame rails", "doors on the frame"),
    ("Lower-bay front doors", "Frame posts", "doors on the frame"),
    ("Hood over Z tower", "Chamber roof plate", "hood on the roof"),
    ("Hood over Z tower", "Frame posts", "hood beside the post"),
    ("Hood over Z tower", "Frame rails", "hood skirt at the frame"),
    ("Hood over Z tower", "Z column plate", "hood fixed to the column"),
    # robot scene
    ("Top module", "MiR250", "top module on the MiR"),
    ("UR12e base", "Top module", "robot bolted on the top module"),
    ("UR12e base", "UR12e shoulder", "joint 1"), ("UR12e shoulder", "UR12e upper arm", "joint 2"),
    ("UR12e upper arm", "UR12e elbow", "joint 3"), ("UR12e elbow", "UR12e forearm", "joint 3"),
    ("UR12e forearm", "UR12e wrist 1", "joint 4"), ("UR12e wrist 1", "UR12e wrist 2", "joint 5"),
    ("UR12e wrist 2", "UR12e wrist 3", "joint 6"), ("UR12e shoulder", "UR12e base", "joint 1"),
    ("UR12e wrist 3", "Head mounting plate", "plate on the flange"),
    ("UR12e wrist 2", "Head mounting plate", "plate at the flange"),
    ("Head mounting plate", "Cladding head body (robot)", "clamp"),
    ("Cladding head body (robot)", "Nozzle (robot)", "nozzle on the head"),
    ("Local shielding cup", "Nozzle (robot)", "cup around the nozzle"),
    ("Local shielding cup", "Cladding head body (robot)", "cup clamped on the head"),
    ("Insulation board (robot table)", "Fixed table", "board on the table"),
    ("Heater plate (robot table)", "Insulation board (robot table)", "stacked"),
    ("Substrate (robot table)", "Heater plate (robot table)", "stacked"),
    ("Test wall (robot table)", "Substrate (robot table)", "the build on its substrate"),
]
JOINTS += M.FG.JOINTS_FG   # feeders and gas (issue 518): designed contacts listed in feeders_gas.py


def joint_of(a, b):
    for x, y, why in JOINTS:
        if (x in a and y in b) or (x in b and y in a):
            return why
    return None


def to_manifold(mesh):
    import manifold3d as m3
    return m3.Manifold(m3.Mesh(vert_properties=np.asarray(mesh.vertices, np.float32),
                               tri_verts=np.asarray(mesh.faces, np.uint32)))


def inter_volume(pa, pb, ma, mb):
    if pa.shape is not None and pb.shape is not None:
        try:
            return float(pa.shape.intersect(pb.shape).Volume())
        except Exception:
            pass
    try:
        return float((to_manifold(ma) ^ to_manifold(mb)).volume())
    except Exception:
        return float("nan")      # counted as a clash below unless the pair is a designed contact


def bbox_overlap(b1, b2, pad=0.0):
    return np.all(b1[0] - pad <= b2[1]) and np.all(b2[0] - pad <= b1[1])


# ------------------------------------------------------------------------------------------------ (a) clashes
def clash_check():
    t0 = time.time()
    ps = M.machine_parts(*M.HOME, state=7) + M.robot_parts()
    meshes = [M.part_mesh(p) for p in ps]
    bbs = [m.bounds for m in meshes]
    by_state = {s: {"parts": 0, "clashes": [], "contacts": [], "touching": 0} for s in range(1, 9)}
    for p in ps:
        for s in range(p.state, 8 if p.state <= 7 else 9):
            by_state[s]["parts"] += 1
    by_state[8]["parts"] = sum(1 for p in ps if p.state == 8)
    npairs = 0
    n_second = 0
    for i, j in itertools.combinations(range(len(ps)), 2):
        a, b = ps[i], ps[j]
        if (a.state == 8) != (b.state == 8):
            continue
        if not bbox_overlap(bbs[i], bbs[j], 0.01):
            continue
        npairs += 1
        vol = inter_volume(a, b, meshes[i], meshes[j])
        why = joint_of(a.name, b.name)
        if not why and vol <= VOL_TOL and a.shape is not None and b.shape is not None:
            # second opinion on an exact-boolean "no overlap" from the meshes, so a failed boolean can't hide a clash
            try:
                vm = float((to_manifold(meshes[i]) ^ to_manifold(meshes[j])).volume())
                if vm > 5 * VOL_TOL:
                    vol = vm
                    n_second += 1
            except Exception:
                pass
        st = max(a.state, b.state)
        unknown = math.isnan(vol)
        rec = {"a": a.name, "b": b.name, "volume_mm3": None if unknown else round(vol, 2), "state": st}
        if unknown:
            rec["note"] = "intersection volume could not be computed"
        if (vol > VOL_TOL or unknown) and not why:
            by_state[st]["clashes"].append(rec)
        elif why:
            rec["why"] = why
            by_state[st]["contacts"].append(rec)
        else:
            by_state[st]["touching"] += 1
    # cumulative per state (a clash in state 2 is still there in state 7)
    summary = []
    for s in range(1, 9):
        cl = [c for t in range(1, s + 1) for c in by_state[t]["clashes"]] if s <= 7 else by_state[8]["clashes"]
        co = [c for t in range(1, s + 1) for c in by_state[t]["contacts"]] if s <= 7 else by_state[8]["contacts"]
        summary.append({"state": s, "parts": by_state[s]["parts"], "clashes": len(cl), "contacts": len(co)})
    return {"pairs_intersected": npairs, "summary": summary, "by_state": by_state,
            "mesh_second_opinion_overrides": n_second, "seconds": round(time.time() - t0, 1)}


# ------------------------------------------------------------------------------------------------ fcl helpers
def fcl_obj(mesh):
    import fcl
    bvh = fcl.BVHModel()
    bvh.beginModel(len(mesh.vertices), len(mesh.faces))
    bvh.addSubModel(np.asarray(mesh.vertices, float), np.asarray(mesh.faces, np.int32))
    bvh.endModel()
    return fcl.CollisionObject(bvh, fcl.Transform())


def fcl_dist(o1, o2, t1=(0, 0, 0), t2=(0, 0, 0)):
    import fcl
    o1.setTransform(fcl.Transform(np.eye(3), np.asarray(t1, float)))
    o2.setTransform(fcl.Transform(np.eye(3), np.asarray(t2, float)))
    req = fcl.DistanceRequest(enable_nearest_points=False)
    res = fcl.DistanceResult()
    d = fcl.distance(o1, o2, req, res)
    if d <= 0:
        creq = fcl.CollisionRequest()
        cres = fcl.CollisionResult()
        if fcl.collide(o1, o2, creq, cres) > 0:
            return 0.0
    return max(d, 0.0)


# ------------------------------------------------------------------------------------------------ (b) motion sweep
def motion_sweep():
    t0 = time.time()
    base = M.machine_parts(0, 0, 0, state=7)
    static = [p for p in base if p.group in ("static", "door")]
    smesh = {p.name: M.part_mesh(p) for p in static}
    sobj = {k: fcl_obj(m) for k, m in smesh.items()}
    res = {}

    # head group over Z, re-shaped lines (fiber, main hose) and the bellows at each z
    zs = list(range(0, 201, 10))
    head_min = {}
    expected = {"Chamber roof plate", "Bellows seat collar", "Bellows lower flange", "Hood over Z tower",
                "Z ballscrew module", "Y mixer", "Chamber floor plate", "Fiber laser"}
    for z in zs:
        ps = M.machine_parts(0, 0, z, state=7)
        mov = [p for p in ps if p.group in ("z", "flexz", "bellows")]
        for p in mov:
            mm = M.part_mesh(p)
            mo = fcl_obj(mm)
            for sname, so in sobj.items():
                if joint_of(p.name, sname):
                    continue
                if not bbox_overlap(mm.bounds, smesh[sname].bounds, 60):
                    continue
                d = fcl_dist(mo, so)
                key = (p.name, sname)
                if key not in head_min or d < head_min[key][0]:
                    head_min[key] = (d, z)
    rows = sorted(({"moving": k[0], "static": k[1], "min_mm": round(v[0], 1), "at_z": v[1]}
                   for k, v in head_min.items()), key=lambda r: r["min_mm"])
    res["head_vs_static"] = rows[:25]
    res["head_vs_static_contacts"] = [r for r in rows if r["min_mm"] <= 0.0]

    # bed groups over XY (head at the top so only the bed's own clearances count)
    grid = list(range(-150, 151, 25))
    bed_min = {}
    p0 = M.machine_parts(0, 0, 200, state=7)
    movy = [p for p in p0 if p.group == "y"]
    movxy = [p for p in p0 if p.group == "xy"]
    stat2 = [p for p in p0 if p.group in ("static", "door", "z", "bellows", "flexz")]
    s2mesh = {p.name: M.part_mesh(p) for p in stat2}
    s2obj = {k: fcl_obj(m) for k, m in s2mesh.items()}
    for grp, parts, dofs in (("y", movy, "y"), ("xy", movxy, "xy")):
        for p in parts:
            mm = M.part_mesh(p)
            mo = fcl_obj(mm)
            for sname, so in s2obj.items():
                if joint_of(p.name, sname):
                    continue
                big = mm.bounds.copy()
                big[0] -= [150 if "x" in dofs else 0, 150, 0]
                big[1] += [150 if "x" in dofs else 0, 150, 0]
                if not bbox_overlap(big, s2mesh[sname].bounds, 60):
                    continue
                for dx in (grid if "x" in dofs else [0]):
                    for dy in grid:
                        d = fcl_dist(mo, so, (dx, dy, 0))
                        key = (p.name, sname)
                        if key not in bed_min or d < bed_min[key][0]:
                            bed_min[key] = (d, dx, dy)
    rows = sorted(({"moving": k[0], "static": k[1], "min_mm": round(v[0], 1), "at_xy": [v[1], v[2]]}
                   for k, v in bed_min.items()), key=lambda r: r["min_mm"])
    res["bed_vs_static"] = rows[:25]
    res["bed_vs_static_contacts"] = [r for r in rows if r["min_mm"] <= 0.0]

    # bed (with the test wall and clamps) against the head at each Z: lowest Z that clears full XY travel.
    # Only head parts that reach within 250 mm of the substrate and the bed's top parts can meet.
    hz = {}
    bed_top = [p for p in p0 if p.group == "xy" and M.part_mesh(p).bounds[1][2] >= M.D["sub_top"] - DZ() - 1]
    bmesh = {p.name: M.part_mesh(p) for p in bed_top}
    wm = {k: fcl_obj(m) for k, m in bmesh.items()}
    lowest_clear = None
    steps = list(range(-150, 151, 15))
    for z in (0, 10, 20, 28, 30, 35, 40, 50):
        ps = M.machine_parts(0, 0, z, state=7)
        heads = [p for p in ps if p.group == "z" and M.part_mesh(p).bounds[0][2] < M.D["sub_top"] - DZ() + 250]
        hmin, worst = math.inf, None
        for hp in heads:
            hm = M.part_mesh(hp)
            ho = fcl_obj(hm)
            for nm, wo in wm.items():
                bm = bmesh[nm].bounds
                for dx in steps:
                    for dy in steps:
                        lo = bm[0] + [dx, dy, 0]
                        hi = bm[1] + [dx, dy, 0]
                        gap = np.maximum(np.maximum(hm.bounds[0] - hi, lo - hm.bounds[1]), 0)
                        if np.linalg.norm(gap) >= hmin:
                            continue
                        d = fcl_dist(ho, wo, (0, 0, 0), (dx, dy, 0))
                        if d < hmin:
                            hmin, worst = d, (hp.name, nm, dx, dy)
        hz[z] = {"min_mm": round(hmin, 1), "worst": worst}
        if hmin > 1.0 and lowest_clear is None:
            lowest_clear = z
    res["head_vs_bed_by_z"] = hz
    res["lowest_z_clearing_full_xy_with_wall"] = lowest_clear

    # door swing about the hinge (outward, 0-100 degrees) against the frame and outside parts
    import fcl
    door_parts = [p for p in base if p.group == "door"]
    hinge = np.array([M.V("head_x") - M.V("door_w") / 2 - 25 - 6, M.V("ch_y0") - M.V("wall_t") - 0.5, 0.0])
    others = [p for p in base if p.group == "static" and p.name not in ("Door hinges (2)",)]
    omesh = {p.name: M.part_mesh(p) for p in others}
    oobj = {k: fcl_obj(m) for k, m in omesh.items()}
    dmin = {}
    for ang in range(0, 101, 5):
        Rz = np.array([[math.cos(math.radians(-ang)), -math.sin(math.radians(-ang)), 0],
                       [math.sin(math.radians(-ang)), math.cos(math.radians(-ang)), 0], [0, 0, 1.0]])
        t = hinge - Rz @ hinge
        for dp in door_parts:
            mo = fcl_obj(M.part_mesh(dp))
            mo.setTransform(fcl.Transform(Rz, t))
            for nm, so in oobj.items():
                if joint_of(dp.name, nm) and ang == 0:
                    continue
                if ang == 0 and nm.startswith("Chamber front plate"):
                    continue
                so.setTransform(fcl.Transform())
                req, rr = fcl.DistanceRequest(), fcl.DistanceResult()
                d = max(fcl.distance(mo, so, req, rr), 0.0)
                key = (dp.name, nm)
                if key not in dmin or d < dmin[key][0]:
                    dmin[key] = (d, ang)
    rows = sorted(({"door_part": k[0], "other": k[1], "min_mm": round(v[0], 1), "at_deg": v[1]}
                   for k, v in dmin.items()), key=lambda r: r["min_mm"])
    res["door_swing"] = rows[:10]
    door_w = M.V("door_w") + 50
    res["door_swing_radius_mm"] = door_w
    res["seconds"] = round(time.time() - t0, 1)
    return res


# ------------------------------------------------------------------------------------------------ (c) stand-off
def standoff_table():
    rows = []
    for z in range(0, 201, 20):
        h = M.head_z(z)
        rows.append({"z": z, "tip_Z": h["tip"], "standoff_to_substrate": round(h["tip"] - M.D["sub_top"], 1),
                     "powder_focus_above_substrate": round(h["tip"] - M.V("powder_focus") - M.D["sub_top"], 1),
                     "bellows_len": round(h["plate0"] - (M.D["bel_seat"] + M.D["bel_flange_t"]), 1),
                     "max_layer_height_at_12mm_standoff": round(h["tip"] - 12 - M.D["sub_top"], 1)})
    # the bellows seat as the design notes wrote it: ring on the roof, compressed bellows 60 mm
    ring_t = 10.0
    plate_bottom_v1 = M.D["roof_top"] + ring_t + M.D["bel_flange_t"] + M.V("bel_min")
    head_top_low = M.head_z(0)["head_top"]
    v1 = {"plate_bottom_at_z0": plate_bottom_v1, "head_top_at_z0": head_top_low,
          "head_above_roof_at_z0": head_top_low - M.D["roof_top"],
          "shortfall_mm": round(plate_bottom_v1 - head_top_low, 1),
          "verdict": "the clamp plate would sit above the head's top: nothing to clamp" if plate_bottom_v1 >
          head_top_low - 40 else "ok"}
    r1 = {"collar_depth": M.D["collar_depth"], "plate_at_z0_on_head_above_tip": M.head_z(0)["plate0"] - M.head_z(0)["tip"],
          "clamp_length_on_head_mm": M.V("head_l") - (M.head_z(0)["plate1"] - M.head_z(0)["tip"])}
    stroke_needed_for_wall = M.V("wall_h")
    return {"rows": rows, "as_written_bellows_seat": v1, "sunk_collar": r1,
            "powder_focus_note": "powder focus %.0f mm below the tip (task: 12-16 mm); at the 12 mm design "
                                 "stand-off the focus is %.0f mm below the deposition surface" % (
                                     M.V("powder_focus"), M.V("powder_focus") - 12),
            "build_height_capacity_mm": M.V("z_stroke"), "test_wall_uses_mm": stroke_needed_for_wall}


# ------------------------------------------------------------------------------------------------ (d) bend radii
def bend_check():
    out = {"fiber": [], "hose": []}
    for z in (0, 50, 100, 150, 200):
        fr = M.fiber_route_rack(z) if M.VARIANT == "rack" else M.fiber_route(z)
        r = M.radii_along(fr["points"])
        seg = np.linalg.norm(np.diff(fr["points"], axis=0), axis=1)
        i = int(np.argmin(r))
        out["fiber"].append({"z": z, "min_radius_mm": round(float(r[i]), 1),
                             "at": np.round(fr["points"][i], 0).tolist(), "U_radius": round(fr["R_u"], 1),
                             "loop_top_Z": round(fr["top"], 0), "length_mm": round(float(seg.sum()), 0),
                             "fillet_problems": fr["fixed_probs"]})
        hp = M.hose_route(z)
        rh = M.radii_along(hp)
        j = int(np.argmin(rh))
        out["hose"].append({"z": z, "min_radius_mm": round(float(rh[j]), 1), "at": np.round(hp[j], 0).tolist()})
    fmin = min(f["min_radius_mm"] for f in out["fiber"])
    hmin = min(h["min_radius_mm"] for h in out["hose"])
    L = max(f["length_mm"] for f in out["fiber"])
    out["fiber_min_radius_mm"] = fmin
    out["fiber_ok_150"] = fmin >= M.V("fiber_mbr_spec")
    out["fiber_ok_200"] = fmin >= M.V("fiber_mbr_armored")
    out["fiber_route_length_mm"] = L
    out["fiber_spare_mm"] = M.V("fiber_len") - L
    out["fiber_spare_turns_on_400mm_coil"] = round((M.V("fiber_len") - L) / (math.pi * 400), 1)
    out["hose_min_radius_mm"] = hmin
    out["hose_note"] = "powder hose minimum radius 100 mm (estimate; a tighter bend risks pulsing and clogging)"
    out["powder_lines"] = M.FG.powder_line_report(M)          # every powder line (issue 518)
    out["hose_ok_100"] = hmin >= 100 and all(r["ok_100"] for r in out["powder_lines"])
    out["height_from_fiber_loop_mm"] = round(max(f["loop_top_Z"] for f in out["fiber"]) + 6 + 20, 0)
    # laser fit across the X width of the lower bay: box + rear connectors + strain relief + bend + fiber leg
    inner = M.V("frame_w") - 2 * M.V("tube")
    rows = []
    for nm, depth in (("Raycus RFL-C1000 (expected)", 727), ("RECI FSC 1000", 754), ("nLIGHT AFX-1000", 677),
                      ("Raycus RFL-C 750 W", 663), ("design v2 envelope", 760)):
        for rear in (0, 90):
            room = inner - depth - rear - 20 - (56 - M.V("tube"))
            rows.append({"laser": nm, "depth_mm": depth, "rear_connector_room_mm": rear,
                         "largest_bend_mm": room, "ok_150": room >= 150, "ok_200": room >= 200,
                         "frame_width_for_200_mm": int(M.V("frame_w") + max(0, 200 - room))})
    out["laser_fit"] = rows
    out["laser_fit_note"] = ("X width inside the frame %d mm; 20 mm strain relief; the fiber's vertical leg 16 mm "
                             "inside the frame; rear connectors (water, AC, DB25) need about 90 mm (estimate)" % inner)
    return out


# ------------------------------------------------------------------------------------------------ (e) glove reach
def glove_reach(reach=600.0):
    hx = M.V("head_x")
    oz0 = (M.V("ch_z0") + M.V("ch_z1")) / 2 - M.V("door_h") / 2
    yport = M.V("ch_y0") - M.V("wall_t") - 14
    ports = {"left": np.array([hx - 210, yport, oz0 + 128]), "right": np.array([hx + 210, yport, oz0 + 128])}
    rows = []
    for tag, (dx, dy) in (("center", (0, 0)), ("front (Y -150)", (0, -150)), ("back (Y +150)", (0, 150)),
                          ("front-left (X -150, Y -150)", (-150, -150)), ("back-right (X +150, Y +150)", (150, 150))):
        cx, cy = hx + dx, M.V("head_y") + dy
        worst = 0
        detail = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                c = np.array([cx + sx * 75, cy + sy * 75, M.D["sub_top"]])
                d = min(np.linalg.norm(c - p) for p in ports.values())
                worst = max(worst, d)
                detail.append(round(float(d), 0))
        rows.append({"table_at": tag, "max_corner_distance_mm": round(float(worst), 0), "corners_mm": detail,
                     "reachable": worst <= reach})
    # far corners of the chamber floor (cleaning)
    floor_far = [np.array([x, M.V("ch_y1"), M.V("ch_z0")]) for x in (M.V("ch_x0"), M.V("ch_x1"))]
    fd = [round(float(min(np.linalg.norm(c - p) for p in ports.values())), 0) for c in floor_far]
    return {"reach_mm_estimate": reach, "ports": {k: v.round(0).tolist() for k, v in ports.items()}, "rows": rows,
            "chamber_back_floor_corners_mm": fd}


# ------------------------------------------------------------------------------------------------ (f) robot reach
def ur_ik_branches(T):
    """Analytic IK solutions labeled by branch (shoulder choice, wrist sign, elbow sign)."""
    out = {}
    a2, a3 = M.UR_A[1], M.UR_A[2]
    d1, d4, d5, d6 = M.UR_D[0], M.UR_D[3], M.UR_D[4], M.UR_D[5]
    p05 = T @ np.array([0, 0, -d6, 1.0])
    r = math.hypot(p05[0], p05[1])
    if r < abs(d4):
        return out
    psi, phi = math.atan2(p05[1], p05[0]), math.acos(d4 / r)
    Ti = np.linalg.inv(T)
    for i1, t1 in enumerate((psi + phi + math.pi / 2, psi - phi + math.pi / 2)):
        c5 = (T[0, 3] * math.sin(t1) - T[1, 3] * math.cos(t1) - d4) / d6
        if abs(c5) > 1:
            continue
        for i5, t5 in enumerate((math.acos(c5), -math.acos(c5))):
            s5 = math.sin(t5)
            t6 = 0.0 if abs(s5) < 1e-9 else math.atan2((-Ti[1, 0] * math.sin(t1) + Ti[1, 1] * math.cos(t1)) / s5,
                                                       (Ti[0, 0] * math.sin(t1) - Ti[0, 1] * math.cos(t1)) / s5)
            T14 = np.linalg.inv(M.dh(0, d1, M.UR_ALPHA[0], t1)) @ T @ np.linalg.inv(
                M.dh(0, d5, M.UR_ALPHA[4], t5) @ M.dh(0, d6, 0, t6))
            px, py = T14[0, 3], T14[1, 3]
            c3 = (px * px + py * py - a2 * a2 - a3 * a3) / (2 * a2 * a3)
            if abs(c3) > 1:
                continue
            for i3, t3 in enumerate((math.acos(c3), -math.acos(c3))):
                t2 = math.atan2(py, px) - math.atan2(a3 * math.sin(t3), a2 + a3 * math.cos(t3))
                T34 = np.linalg.inv(M.dh(a2, 0, 0, t2) @ M.dh(a3, 0, 0, t3)) @ T14
                t4 = math.atan2(T34[1, 0], T34[0, 0])
                q = (np.array([t1, t2, t3, t4, t5, t6]) + math.pi) % (2 * math.pi) - math.pi
                out[(i1, i5, i3)] = q
    return out


def seg_box_clear(a, b, r, bx):
    """Clearance between a capsule (segment a-b, radius r) and an axis-aligned box (x0,x1,y0,y1,z0,z1)."""
    lo = np.array([bx[0], bx[2], bx[4]])
    hi = np.array([bx[1], bx[3], bx[5]])
    s = np.linspace(0, 1, 13)[:, None]
    p = a + (b - a) * s
    return float(np.min(np.linalg.norm(p - np.clip(p, lo, hi), axis=1))) - r


def _metrics(q):
    a2, a3, d5 = M.UR_A[1], M.UR_A[2], M.UR_D[4]
    return (abs(math.sin(q[4])), abs(math.sin(q[2])),
            abs(a2 * math.cos(q[1]) + a3 * math.cos(q[1] + q[2]) + d5 * math.sin(q[1] + q[2] + q[3])))


def seg_seg_clear(a, b, ra, c, d, rc, n=15):
    s = np.linspace(0, 1, n)[:, None]
    p = a + (b - a) * s
    q = c + (d - c) * s
    return float(np.min(np.linalg.norm(p[:, None, :] - q[None, :, :], axis=2))) - ra - rc


def head_segments(q, Twb):
    """The head on the flange as capsules: body (90 x 90 square -> radius 64 mm) from 60 to 420 mm above the tip,
    then the QBH connector and the fiber's strain relief (radius 20 mm) to 580 mm above the tip."""
    Tt = Twb @ M.ur_fk(q) @ M.T_FT
    ax = Tt[:3, 2]
    tip = Tt[:3, 3] - ax * 14.0
    return [(tip - ax * 60, tip - ax * 420, 64.0), (tip - ax * 420, tip - ax * 580, 20.0)]


def _clearance(q, Twb, obstacles):
    clear = math.inf
    segs = M.robot_link_segments(q, Twb)
    for a, b, r, nm in segs:
        for on, bx in obstacles.items():
            if nm in ("base", "shoulder") and on in ("top module", "MiR250"):
                continue
            clear = min(clear, seg_box_clear(a, b, r, bx))
    for a, b, r, nm in segs:                      # the head and its fiber against the arm (self-collision)
        if nm in ("wrist 2", "wrist 3"):
            continue
        for c0, c1, rc in head_segments(q, Twb):
            clear = min(clear, seg_seg_clear(a, b, r, c0, c1, rc))
    return clear


def _eval(targets, Twb, yaw, bid, obstacles, clear=True):
    Tbw = np.linalg.inv(Twb)
    rec = {"ok": 0, "lim": 0, "min_s5": 9.0, "min_s3": 9.0, "min_sh": 9e9, "min_w": 9.0, "min_clear": math.inf,
           "qs": []}
    for tgt in targets:
        sols = ur_ik_branches(Tbw @ M.tcp_target(tgt, yaw) @ np.linalg.inv(M.T_FT))
        q = sols.get(bid)
        if q is None:
            continue
        if not all(lo <= qq <= hi for qq, (lo, hi) in zip(q, M.UR_LIM)):
            rec["lim"] += 1
            continue
        s5, s3, sh = _metrics(q)
        rec["ok"] += 1
        rec["min_s5"], rec["min_s3"], rec["min_sh"] = min(rec["min_s5"], s5), min(rec["min_s3"], s3), min(rec["min_sh"], sh)
        rec["min_w"] = min(rec["min_w"], abs(np.linalg.det(M.ur_jacobian(q))))
        if clear:
            rec["min_clear"] = min(rec["min_clear"], _clearance(q, Twb, obstacles))
        rec["qs"].append(q)
    full = rec["ok"] == len(targets)
    rec["good"] = bool(full and rec["min_s5"] >= 0.1 and rec["min_s3"] >= 0.1 and rec["min_sh"] >= 50
                       and (rec["min_clear"] >= 10 if clear else True))
    return rec


def robot_reach(n=7):
    t0 = time.time()
    pc = M.RV["plate_c"]
    pts = [(pc[0] + u, pc[1] + v) for u in np.linspace(-75, 75, n) for v in np.linspace(-75, 75, n)]
    targets = [np.array([x, y, M.RV["sub_top"] + h]) for (x, y) in pts for h in (0.0, M.V("wall_h"))]
    tb = M.RV["table"]
    obstacles = {"table": (tb[0], tb[1], tb[2], tb[3], 0, tb[5]),
                 "heater stack": (pc[0] - 125, pc[0] + 125, pc[1] - 125, pc[1] + 125, tb[5], M.RV["sub_top"]),
                 "top module": M.RV["top"], "MiR250": M.RV["mir"]}
    radial = math.atan2(pc[1] - M.RV["base"][1], pc[0] - M.RV["base"][0])
    yaws = [radial + math.radians(a) for a in range(0, 360, 45)]
    Twb0 = M.T_world_base()
    # stage 1: nominal dock, every tool yaw and IK branch, kinematic criteria only
    cands = []
    for yaw in yaws:
        for bid in itertools.product((0, 1), (0, 1), (0, 1)):
            rec = _eval(targets, Twb0, yaw, bid, obstacles, clear=False)
            if rec["ok"]:
                cands.append(((rec["good"], rec["ok"], min(rec["min_s5"], rec["min_s3"])), yaw, bid))
    cands.sort(key=lambda c: c[0], reverse=True)
    n_full = sum(1 for c in cands if c[0][0])
    # stage 2: clearance for the best kinematic candidates
    best = None
    for sc, yaw, bid in cands[:24]:
        rec = _eval(targets, Twb0, yaw, bid, obstacles, clear=True)
        key = (rec["good"], rec["min_clear"], rec["min_s5"])
        if best is None or key > best[0]:
            best = (key, yaw, bid, rec)

    def summarize(rec, yaw, bid):
        spread = np.ptp(np.array(rec["qs"]), axis=0).max() if rec["qs"] else 0.0
        return {"yaw_deg_rel_radial": int(round(math.degrees(yaw - radial))) % 360, "branch": list(bid),
                "reached": rec["ok"], "of": len(targets), "good": rec["good"],
                "min_abs_sin_q5": round(rec["min_s5"], 3), "min_abs_sin_q3": round(rec["min_s3"], 3),
                "min_shoulder_term_mm": round(rec["min_sh"], 0), "min_det_J": round(rec["min_w"], 4),
                "min_link_clearance_mm": round(rec["min_clear"], 0) if rec["min_clear"] < 1e9 else None,
                "max_joint_spread_deg": round(math.degrees(spread), 1)}

    _, yaw0, bid0, rec0 = best
    nominal = summarize(rec0, yaw0, bid0)
    nominal["matches_model_export"] = (abs(((yaw0 - radial) - M.ROBOT_YAW_REL + math.pi) % (2 * math.pi) - math.pi)
                                       < 1e-6 and tuple(bid0) == tuple(M.ROBOT_BRANCH))
    # stage 3: each docking error with the nominal yaw and branch (the robot program does not change)
    docks = [(dx, dy, dyaw) for dx in (-10, 0, 10) for dy in (-10, 0, 10) for dyaw in (-1, 0, 1)]
    results = []
    for dock in docks:
        rec = _eval(targets, M.T_world_base(*dock), yaw0, bid0, obstacles, clear=True)
        results.append({"dock": {"dx_mm": dock[0], "dy_mm": dock[1], "dyaw_deg": dock[2]},
                        **summarize(rec, yaw0, bid0)})
    n_good = sum(r["good"] for r in results)
    # MiR250 published accuracies (mir250 specifications page): VL-marker docking +-3 mm, +-0.5 deg; moving to a
    # position without a marker +-60 mm X, +-85 mm Y, +-4 deg. Corners of each box, same program.
    spec = {}
    for tag, (ex, ey, ea) in (("VL-marker docking (+-3 mm, +-0.5 deg)", (3, 3, 0.5)),
                              ("no marker (+-60 mm X, +-85 mm Y, +-4 deg)", (60, 85, 4))):
        corners = [(sx * ex, sy * ey, sa * ea) for sx in (-1, 1) for sy in (-1, 1) for sa in (-1, 1)]
        ok = [_eval(targets, M.T_world_base(*d), yaw0, bid0, obstacles)["good"] for d in corners]
        spec[tag] = {"corners_good": int(sum(ok)), "of": len(ok)}
    pc3 = np.array([pc[0], pc[1], M.RV["sub_top"]])
    p0 = np.linalg.inv(Twb0) @ np.append(pc3, 1)
    shifts = [float(np.linalg.norm((np.linalg.inv(M.T_world_base(*d)) @ np.append(pc3, 1))[:3] - p0[:3]))
              for d in docks]
    # how far the plate could move before the program fails: walk the docking error outward
    margin = {}
    for axis in ("dx", "dy", "dyaw"):
        lim = None
        for k in range(1, 41):
            step = (k * 10.0, 0, 0) if axis == "dx" else ((0, k * 10.0, 0) if axis == "dy" else (0, 0, k * 1.0))
            ok_pos = _eval(targets, M.T_world_base(*step), yaw0, bid0, obstacles)["good"]
            neg = tuple(-v for v in step)
            ok_neg = _eval(targets, M.T_world_base(*neg), yaw0, bid0, obstacles)["good"]
            if not (ok_pos and ok_neg):
                lim = (k - 1) * (10.0 if axis != "dyaw" else 1.0)
                break
        margin[axis] = lim if lim is not None else ">400 mm" if axis != "dyaw" else ">40 deg"
    rng = np.random.default_rng(0)
    bad = 0
    for _ in range(500):
        q = rng.uniform(-math.pi, math.pi, 6)
        T = M.ur_fk(q)
        sols = ur_ik_branches(T)
        if not sols or max(np.abs(M.ur_fk(s) - T).max() for s in sols.values()) > 1e-6:
            bad += 1
    reach_r = math.hypot(pc[0] - M.RV["base"][0], pc[1] - M.RV["base"][1])
    return {"targets": len(targets), "grid": f"{n} x {n} over 150 x 150 mm at Z = substrate and +40 mm",
            "plate_center_from_base_mm": round(reach_r, 0), "base_Z": M.RV["base"][2],
            "substrate_top_Z": M.RV["sub_top"],
            "criteria": "all targets on one IK branch within joint limits (elbow +-180 deg), |sin q5| >= 0.1, "
                        "|sin q3| >= 0.1, shoulder term >= 50 mm, link capsules >= 10 mm from table, heater, MiR and "
                        "from the head and its fiber exit",
            "yaw_branch_candidates_meeting_kinematic_criteria": n_full,
            "nominal": nominal, "docks": results, "docks_good": n_good, "docks_total": len(results),
            "max_plate_shift_mm": round(max(shifts), 1), "docking_margin_same_program": margin,
            "mir_spec_corners": spec,
            "ik_fk_roundtrip_bad_of_500": bad, "seconds": round(time.time() - t0, 1),
            "q_nominal_center_deg": [round(math.degrees(v), 1) for v in M.robot_home_working_pose(yaw0 - radial)]}


def robot_raster_poses():
    """Joint angles and per-link transforms along a raster over the plate (for the video worker)."""
    pc = M.RV["plate_c"]
    Twb = M.T_world_base()
    Tbw = np.linalg.inv(Twb)
    radial = math.atan2(pc[1] - M.RV["base"][1], pc[0] - M.RV["base"][0])
    return Twb, Tbw, radial


# ------------------------------------------------------------------------------------------------ fit, mass
def fit_and_mass():
    ps = M.machine_parts(*M.HOME, state=7)
    lo = np.min([M.part_mesh(p).bounds[0] for p in ps], axis=0)
    hi = np.max([M.part_mesh(p).bounds[1] for p in ps], axis=0)
    frame = (M.V("frame_w"), M.V("frame_d"), M.V("frame_h"))
    hood_top = max(M.part_mesh(p).bounds[1][2] for p in ps if p.name.startswith("Hood"))
    masses = {}
    for p in ps:
        masses[p.sub] = masses.get(p.sub, 0.0) + p.mass
    modules = [
        {"module": "frame with chamber and lower bay (one welded frame)", "w": frame[0], "d": frame[1],
         "h": frame[2]},
        {"module": "hood with Z tower (bolt-on)", "w": 660, "d": 610,
         "h": round(hood_top - M.D["roof_top"] + DZ(), 0)},
        {"module": "disc feeder cabinet (NTO class proxy, Raycham RC-PGF-S outline)", "w": M.FG.CAB["w"],
         "d": M.FG.CAB["d"], "h": M.FG.CAB["h"]},
        {"module": "weighing feeder on its stand", "w": M.FG.LAY["wf_stand"][1] - M.FG.LAY["wf_stand"][0],
         "d": M.FG.LAY["wf_stand"][3] - M.FG.LAY["wf_stand"][2], "h": round(M.FG.LAY["wf_stand"][4] +
                                                                           M.FG.wf_levels()["cap1"])},
        {"module": "gas panel", "w": M.FG.GP["PU"], "d": 220, "h": M.FG.GP["PV"]},
    ]
    if M.VARIANT == "rack":
        frame = (frame[0], frame[1], frame[2] - DZ())
        modules[0]["h"] = frame[2]
        modules.append({"module": "19-inch rack cabinet (estimate)", "w": M.RACK["y1"] - M.RACK["y0"],
                        "d": M.RACK["x1"] - M.RACK["x0"], "h": M.RACK["z1"]})
    for m in modules:
        m["min_horizontal_mm"] = min(m["w"], m["d"])
        m["passes_0.8m_rule"] = m["min_horizontal_mm"] < 800
    chamber_v = (M.V("ch_x1") - M.V("ch_x0")) * (M.V("ch_y1") - M.V("ch_y0")) * (M.V("ch_z1") - M.V("ch_z0")) / 1e9
    return {"overall_bbox_mm": {"x": [round(lo[0], 0), round(hi[0], 0)], "y": [round(lo[1], 0), round(hi[1], 0)],
                                "z": [round(lo[2], 0), round(hi[2], 0)]},
            "footprint_mm": [round(hi[0] - lo[0], 0), round(hi[1] - lo[1], 0)],
            "height_mm": round(hi[2], 0), "frame_mm": frame, "chamber_m3": round(chamber_v, 3),
            "door_swing_extra_depth_mm": M.V("door_w") + 50,
            "modules": modules, "mass_by_subsystem_kg": {k: round(v, 1) for k, v in sorted(masses.items())},
            "mass_total_kg": round(sum(masses.values()), 1)}


# ------------------------------------------------------------------------------------------------ report
def md_table(rows, cols):
    if not rows:
        return "(none)\n"
    s = "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n"
    for r in rows:
        s += "| " + " | ".join(str(r.get(c, "")) for c in cols) + " |\n"
    return s


def write_report(R):
    L = ["# CuDED-1 CAD checks (generated by `checks.py`)", "",
         f"Run {R['utc']} UTC, {R['seconds']} s. Model: `model.py`; home pose x = 0, y = 0, z = 40 mm "
         "(tip 12 mm over the finished 40 mm test wall). Every number here comes from the model; bought-part "
         "outlines are graded in `FIDELITY.md`.", ""]
    L += ["## Changes the model needed to fit the design notes", ""]
    L += [f"- **{a}:** {b}" for a, b in M.CHANGES] + [""]
    a = R["clash"]
    L += ["## (a) Clashes per build state", "",
          f"{a['pairs_intersected']} part pairs with overlapping bounding boxes were intersected (OpenCascade "
          f"exact booleans for solids, manifold3d for meshes), {a['seconds']} s. Every pair the booleans found "
          f"apart was intersected again as meshes with manifold3d ({a.get('mesh_second_opinion_overrides', 0)} "
          "disagreed), and a pair whose volume cannot be computed counts as a clash.", "",
          md_table(a["summary"], ["state", "parts", "clashes", "contacts"])]
    allc = [c for s in a["by_state"].values() for c in s["clashes"]]
    L += ["Clashes (not designed contacts):", "", md_table(allc, ["state", "a", "b", "volume_mm3"])]
    cont = [c for s in a["by_state"].values() for c in s["contacts"]]
    shared = [c for c in cont if c["volume_mm3"] is None or c["volume_mm3"] > VOL_TOL]
    L += [f"Designed contacts: {len(cont)}, of which {len(cont) - len(shared)} touch with no shared volume. "
          "These share volume on purpose (fittings screwed into a part, parts drawn inside an assembly's "
          "envelope, overlapping robot link capsules):", "",
          md_table(shared, ["state", "a", "b", "volume_mm3", "why"])]
    b = R["motion"]
    L += ["## (b) Motion sweep (python-fcl)", "",
          "Head group (head, clamp, arm, carriage, hoses in the bellows, the re-shaped fiber and main powder hose, "
          "and the bellows) over Z = 0-200 mm in 10 mm steps, against every fixed part. Smallest clearances:", "",
          md_table(b["head_vs_static"][:12], ["moving", "static", "min_mm", "at_z"]),
          "Bed groups (Y carriage and X module; table, heater stack, substrate, clamps, test wall) over the full "
          "300 x 300 mm travel in 25 mm steps, head at the top:", "",
          md_table(b["bed_vs_static"][:12], ["moving", "static", "min_mm", "at_xy"]),
          f"Bed with the finished 40 mm wall against the head: lowest Z that clears the full XY travel = "
          f"**{b['lowest_z_clearing_full_xy_with_wall']} mm** (tip {b['lowest_z_clearing_full_xy_with_wall']} mm "
          "above its lowest position).", "",
          md_table([{"z": k, **v} for k, v in b["head_vs_bed_by_z"].items()], ["z", "min_mm", "worst"]),
          "Door swing 0-100 degrees about the left hinge, against fixed parts:", "",
          md_table(b["door_swing"][:6], ["door_part", "other", "min_mm", "at_deg"])]
    c = R["standoff"]
    L += ["## (c) Nozzle stand-off, powder focus and bellows vs Z", "",
          md_table(c["rows"], ["z", "tip_Z", "standoff_to_substrate", "powder_focus_above_substrate", "bellows_len",
                               "max_layer_height_at_12mm_standoff"]),
          f"- {c['powder_focus_note']}.",
          f"- Bellows seat as the design notes wrote it (ring on the roof): clamp plate bottom at "
          f"Z {c['as_written_bellows_seat']['plate_bottom_at_z0']:.0f} vs head top at "
          f"Z {c['as_written_bellows_seat']['head_top_at_z0']:.0f} at the lowest Z: "
          f"{c['as_written_bellows_seat']['verdict']}. With the 80 mm sunk collar the plate clamps the head "
          f"{c['sunk_collar']['plate_at_z0_on_head_above_tip']:.0f} mm above the tip, leaving "
          f"{c['sunk_collar']['clamp_length_on_head_mm']:.0f} mm of head above the plate for the clamp block.", ""]
    d = R["bend"]
    L += ["## (d) Fiber and hose bend radii", "",
          md_table(d["fiber"], ["z", "min_radius_mm", "U_radius", "loop_top_Z", "length_mm", "fillet_problems"]),
          f"- Fiber minimum radius {d['fiber_min_radius_mm']} mm: meets 150 mm (task) = {d['fiber_ok_150']}, "
          f"meets 200 mm (armored estimate) = {d['fiber_ok_200']}.",
          f"- Route length {d['fiber_route_length_mm']:.0f} mm of the 10 m fiber; the spare "
          f"{d['fiber_spare_mm']:.0f} mm is {d['fiber_spare_turns_on_400mm_coil']} turns on the Ø400 coil in the "
          "lower bay.",
          f"- Main powder hose S-span: minimum radius {d['hose_min_radius_mm']} mm over the stroke "
          f"({d['hose_note']}; all powder lines ok = {d['hose_ok_100']}).",
          f"- The fiber loop sets the machine height: hood top Z {d['height_from_fiber_loop_mm']:.0f} mm.", "",
          md_table(d["hose"], ["z", "min_radius_mm", "at"]),
          "Every powder line (feeders_gas.py; carrier 5 L/min in 4 mm ID, estimate):", "",
          md_table(d["powder_lines"], ["line", "min_radius_mm", "length_mm", "rise_mm", "gas_m_s", "transit_s",
                                       "ok_100"]),
          f"Laser fit across the lower bay ({d['laser_fit_note']}):", "",
          md_table(d["laser_fit"], ["laser", "depth_mm", "rear_connector_room_mm", "largest_bend_mm", "ok_150",
                                    "ok_200", "frame_width_for_200_mm"])]
    e = R["glove"]
    L += ["## (e) Glove-port reach (estimate: ~600 mm from the port)", "",
          md_table(e["rows"], ["table_at", "max_corner_distance_mm", "corners_mm", "reachable"]),
          f"- Chamber floor's back corners: {e['chamber_back_floor_corners_mm']} mm from the nearer port.", ""]
    f = R["robot"]
    L += ["## (f) Robot variant: UR12e reach over the plate", "",
          f"Targets: {f['targets']} ({f['grid']}), the TCP at the powder focus on the surface, nozzle vertical. "
          f"Plate center {f['plate_center_from_base_mm']:.0f} mm from the base axis; base at Z {f['base_Z']:.0f}, "
          f"substrate top at Z {f['substrate_top_Z']:.0f}. Criteria: {f['criteria']}. IK checked by FK round "
          f"trip: {f['ik_fk_roundtrip_bad_of_500']} bad of 500.", "",
          f"**Docking errors that keep the whole plate and wall reachable: {f['docks_good']} of {f['docks_total']}** "
          f"(dx, dy in -10/0/+10 mm, yaw -1/0/+1 deg about the MiR center). The plate moves up to "
          f"{f['max_plate_shift_mm']} mm in the robot's frame across these errors, so the path must be "
          "re-registered after each docking (fiducial or touch probe) even where it stays reachable.", "",
          f"Same program, one axis at a time, the plate stays reachable up to dx +-{f['docking_margin_same_program']['dx']} "
          f"mm, dy {f['docking_margin_same_program']['dy']}, yaw {f['docking_margin_same_program']['dyaw']}. MiR's "
          "published accuracies, corners of each box: " + "; ".join(f"{k}: {v['corners_good']} of {v['of']} good"
                                                                 for k, v in f["mir_spec_corners"].items()) + ".", "",
          md_table([{**r["dock"], **{k: v for k, v in r.items() if k != "dock"}} for r in f["docks"]],
                   ["dx_mm", "dy_mm", "dyaw_deg", "good", "reached", "of", "yaw_deg_rel_radial", "branch",
                    "min_abs_sin_q5", "min_abs_sin_q3", "min_shoulder_term_mm", "min_link_clearance_mm",
                    "max_joint_spread_deg"])]
    g = R["fit"]
    L += ["## Fit, footprint and mass", "",
          f"- Overall bounding box {g['footprint_mm'][0]:.0f} x {g['footprint_mm'][1]:.0f} mm, height "
          f"{g['height_mm']:.0f} mm (frame {g['frame_mm'][0]} x {g['frame_mm'][1]} x {g['frame_mm'][2]}). "
          f"Chamber {g['chamber_m3']} m3. The door swings {g['door_swing_extra_depth_mm']} mm out in front.",
          "", md_table(g["modules"], ["module", "w", "d", "h", "min_horizontal_mm", "passes_0.8m_rule"]),
          "Mass by subsystem (kg; bought parts at the design notes' masses, made parts from volume x density):", "",
          md_table([{"subsystem": k, "kg": v} for k, v in g["mass_by_subsystem_kg"].items()], ["subsystem", "kg"]),
          f"**Total {g['mass_total_kg']} kg** (machine without the robot scene; estimate).", ""]
    (OUT / "checks.md").write_text("\n".join(L))


def write_variant_report(R):
    f, a, b, bd = R["fit"], R["clash"], R["motion"], R["bend"]
    allc = [c for s in a["by_state"].values() for c in s["clashes"]]
    cont = [c for s in a["by_state"].values() for c in s["contacts"]]
    shared = [c for c in cont if c["volume_mm3"] is None or c["volume_mm3"] > VOL_TOL]
    fz = bd["fiber"][0]
    L = ["# CuDED-1 rack variant: checks (generated by `checks.py --variant rack`)", "",
         f"Run {R['utc']} UTC, {R['seconds']} s. Model: `model.py --variant rack`. The laser, the electrical "
         "cabinet's contents (as 8U of rack-mount controls), the buck-boost transformer and the spare fiber coil "
         f"move into a 19-inch rack cabinet on the machine's left; the lower bay is {M.RACK_DZ:.0f} mm shorter "
         f"(top rail at Z {M.V('lb_top') - M.RACK_DZ:.0f} instead of {M.V('lb_top'):.0f}), so the chamber, motion, "
         f"head, feeders, enclosure and hood are the baseline's, {M.RACK_DZ:.0f} mm lower. The cooling skid, heat "
         "exchanger, drip tray, HEPA housing and gas panel stay where they were. The robot scene, glove reach and "
         "stand-off are the baseline's (the moved geometry is rigid) and are not repeated here.", "",
         "## Size and mass", "",
         f"- Height **{f['height_mm']:.0f} mm** (baseline 2,142); hood top from the fiber loop "
         f"{bd['height_from_fiber_loop_mm']:.0f} mm.",
         f"- Footprint with the rack **{f['footprint_mm'][0]:.0f} x {f['footprint_mm'][1]:.0f} mm** "
         f"(X {f['overall_bbox_mm']['x'][0]:.0f} to {f['overall_bbox_mm']['x'][1]:.0f}, Y "
         f"{f['overall_bbox_mm']['y'][0]:.0f} to {f['overall_bbox_mm']['y'][1]:.0f}); the machine alone keeps "
         "the baseline's 1,320 x 871 mm.",
         f"- Chamber {f['chamber_m3']} m3 (unchanged). Mass **{f['mass_total_kg']:.0f} kg** (estimate), "
         "by subsystem: " + ", ".join(f"{k} {v:.0f}" for k, v in f["mass_by_subsystem_kg"].items()) + ".", "",
         md_table(f["modules"], ["module", "w", "d", "h", "min_horizontal_mm", "passes_0.8m_rule"]),
         "## (a) Clashes per build state", "",
         f"{a['pairs_intersected']} part pairs with overlapping bounding boxes were intersected (exact booleans, "
         f"with a manifold3d second opinion: {a.get('mesh_second_opinion_overrides', 0)} disagreed).", "",
         md_table([s for s in a["summary"] if s["state"] <= 7], ["state", "parts", "clashes", "contacts"]),
         "Clashes:", "", md_table(allc, ["state", "a", "b", "volume_mm3"]),
         f"Designed contacts: {len(cont)}, of which {len(cont) - len(shared)} touch with no shared volume; these "
         "share volume on purpose:", "", md_table(shared, ["state", "a", "b", "volume_mm3", "why"]),
         "## (b) Motion sweep (python-fcl)", "",
         "Head group over Z = 0-200 mm against every fixed part:", "",
         md_table(b["head_vs_static"][:8], ["moving", "static", "min_mm", "at_z"]),
         "Bed groups over the full 300 x 300 mm travel:", "",
         md_table(b["bed_vs_static"][:8], ["moving", "static", "min_mm", "at_xy"]),
         f"Lowest Z that clears the finished 40 mm wall over the full XY travel: "
         f"**{b['lowest_z_clearing_full_xy_with_wall']} mm**.", "",
         "Door swing 0-100 degrees:", "", md_table(b["door_swing"][:4], ["door_part", "other", "min_mm", "at_deg"]),
         "## (d) Fiber and powder hose", "",
         f"- Fiber: laser front panel in the rack at X {M.RACK_FIBER['x']:.0f}, Y {M.RACK_FIBER['y']:.0f}, "
         f"Z {M.RACK_FIBER['z']:.0f}, heading +X; a {M.RACK_FIBER['R']:.0f} mm bend up into the frame's left gap "
         f"(X 56) and the baseline's rolling U-loop (radius {fz['U_radius']} mm) down to the QBH.",
         f"- **Minimum bend radius {bd['fiber_min_radius_mm']} mm** over the whole stroke (meets 150: "
         f"{bd['fiber_ok_150']}; meets 200: {bd['fiber_ok_200']}); route {bd['fiber_route_length_mm']:.0f} mm, "
         f"so {bd['fiber_spare_mm']:.0f} mm of the 10 m fiber coils in the rack "
         f"({bd['fiber_spare_turns_on_400mm_coil']} turns on Ø400).",
         f"- Main powder hose minimum radius {bd['hose_min_radius_mm']} mm; every powder line at least 100 mm: "
         f"{bd['hose_ok_100']} (the floor feeders stay put and their hoses are 150 mm shorter).", "",
         md_table(bd["fiber"], ["z", "min_radius_mm", "U_radius", "loop_top_Z", "length_mm"])]
    (OUT / "checks.md").write_text("\n".join(L))


def main():
    t0 = time.time()
    R = {"utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime())}
    global OUT
    variant = None
    if "--variant" in sys.argv:
        i = sys.argv.index("--variant")
        variant = sys.argv[i + 1]
        del sys.argv[i:i + 2]
        assert variant == "rack", "only --variant rack exists"
        M.VARIANT = variant
        M.robot_parts = lambda: []
        OUT = M.OUT / "variant-rack"
    which = sys.argv[1:] or (["clash", "motion", "bend", "fit"] if variant else
                             ["clash", "motion", "standoff", "bend", "glove", "robot", "fit"])
    prev = json.loads((OUT / "checks.json").read_text()) if (OUT / "checks.json").exists() else {}
    R.update({k: v for k, v in prev.items() if k not in ("utc", "seconds")})
    fns = {"clash": clash_check, "motion": motion_sweep, "standoff": standoff_table, "bend": bend_check,
           "glove": glove_reach, "robot": robot_reach, "fit": fit_and_mass}
    for k in which:
        t1 = time.time()
        R[k] = fns[k]()
        print(k, "done", round(time.time() - t1, 1), "s", flush=True)
    R["seconds"] = round(time.time() - t0, 1)
    (OUT / "checks.json").write_text(json.dumps(R, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist")
                                                else str(o)))
    if variant:
        if all(k in R for k in ("clash", "motion", "bend", "fit")):
            write_variant_report(R)
    elif all(k in R for k in fns):
        write_report(R)
    print("total", R["seconds"], "s")


if __name__ == "__main__":
    main()
