#!/usr/bin/env python3
"""The three camera units from the Onshape export, placed on the refined rePowder model (refined.py).

The Onshape Part Studio (../exports/onshape_partstudio.step) draws the units round a rough machine whose ports are
where the training-video frames put them. refined.py reads the one refined model of the whole machine, byu-vcl's
`vertical-lab/repowder/export/` at a pinned commit, and moves it into the model frame. Both use the same axes (x to
the operator's right, y away from the operator, z up from the floor, furnace axis at x = y = 0), but the refined model
puts each window a little elsewhere. So each unit is moved, rigidly, from its Onshape port to the refined model's:

- front: the port's axis, from where it leaves the chamber face (fp_x, fp_z, fp_tilt, fp_yaw), goes to the axis of
  the refined model's port glass, where it meets the chamber's front. The model's own 12-sided flange and glass are
  left out, and the Onshape port nut, glass and AMAZEMET's LED cover and cable pod are drawn in their place, since
  those are what the socket fits.
- left: the sight glass ring's base on the door's outer face goes to the refined model's ring base on the door's
  raised panel. The Onshape ring (65 across, 30 proud) is drawn over the model's.
- top: the magnetic base and the post stay on the blue frame's top, which is in the same place in both. The hub,
  arm, camera pod and display box slide down the post (the detent collar sets that height) until the camera's line
  of sight passes through the center of the refined model's lid window.

Then every unit is checked against the machine, standing and moving (motion()): the door swinging open with the left
unit on it, the door's two swing bolts, the lid opening with the top arm parked, the walkway line and the zone right
of the couplings.

    python units.py      # prints the moves and the checks -> ../exports/placement.json
"""
from __future__ import annotations

import json
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "viz3d"))             # scene.py, the drawing framework
sys.path.insert(1, str(HERE.parent / "onshape"))

import cadquery as cq                               # noqa: E402
import refined as R                                 # noqa: E402  (the machine: byu-vcl's export, pinned)
from check import EXPORTS, read_named_solids        # noqa: E402
from variables import VARIABLES                     # noqa: E402

VAR = {name: value for name, value, _, _ in VARIABLES}
UNITS = ("front", "left", "top")

# the refined model's door sight glass: its ring stands on the door's raised panel; the base is where the glass's axis
# meets that panel (refined.windows())
SIGHT_BASE = R.windows()["sight_base"]

# the Onshape machine parts kept, because the units fit them; the rest of the machine comes from the model
FRONT_PORT = ("(machine) front port nut", "(machine) front port glass", "(machine) AMAZEMET LED cover and cable pod")
LEFT_PORT = ("(machine) door sight glass ring", "(machine) door sight glass")
HIDE_IN_MODEL = ("viewport_flange", "viewport_glass")      # replaced by FRONT_PORT


def unit(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def frame(origin, z, x) -> np.ndarray:
    """4 x 4 matrix of the right-handed frame at `origin` with z along `z` and x along `x` (made square to z)."""
    z = unit(z)
    x = unit(np.asarray(x, float) - z * (np.asarray(x, float) @ z))
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, np.cross(z, x), z, origin
    return m


def translate(v) -> np.ndarray:
    m = np.eye(4)
    m[:3, 3] = v
    return m


# ------------------------------------------------------------------------------------------------ the three moves
def front_move() -> np.ndarray:
    """Onshape's frontCS(out = 0), the port axis where it leaves the chamber face, onto the model's view port."""
    t, w = math.radians(VAR["fp_tilt"]), math.radians(VAR["fp_yaw"])
    n_o = np.array([-math.sin(w) * math.cos(t), -math.cos(w) * math.cos(t), math.sin(t)])
    f_o = frame([VAR["fp_x"], VAR["ch_front_y"], VAR["fp_z"]], n_o, np.cross([0, 0, 1], n_o))
    n_v = unit(R.windows()["viewport_n"])
    o_v = R.windows()["viewport_face"]                                   # where the model's axis crosses its face
    f_v = frame(o_v, n_v, np.cross([0, 0, 1], n_v))
    return f_v @ np.linalg.inv(f_o)


def left_move() -> np.ndarray:
    """The sight glass ring's base on Onshape's door face onto the model's ring base, on the door's raised panel."""
    o = np.array([VAR["ch_left_x"] - VAR["door_t"], VAR["lp_y"], VAR["lp_z"]])
    return translate(SIGHT_BASE - o)


def lid_window_onshape() -> np.ndarray:
    """lidFacet() in viewport_mounts.fs: the window centre on the lid's front facet."""
    a = math.radians(VAR["lid_facet_angle"])
    rb = VAR["lid_r"] * math.cos(math.radians(30))
    z1 = VAR["furn_top_z"] + VAR["lid_h1"]
    s = (VAR["tw_z"] - z1) / math.sin(a)
    return np.array([VAR["tw_x"], -rb, z1]) + np.array([0.0, math.cos(a), math.sin(a)]) * s


def lid_window_model() -> np.ndarray:
    """The refined model's lid window: the center of its glass (hood_window), on the lid's front facet."""
    return np.array(R.windows()["lid_window"], float)


def top_drop() -> float:
    """How far (mm, negative = down) the arm slides on the post so that the camera's line, unchanged in direction,
    passes through the model's lid window."""
    a_o = np.array([0.0, 0.0, VAR["aim_z"]])
    u = unit(lid_window_onshape() - a_o)
    w = lid_window_model()
    return float(w[2] - (a_o[2] + w[1] / u[1] * u[2]))


def top_move() -> np.ndarray:
    return translate([0.0, 0.0, top_drop()])


def sight_line() -> tuple[np.ndarray, np.ndarray]:
    """(aim point on the furnace axis, unit vector up the line to the camera), on the model."""
    a_o = np.array([0.0, 0.0, VAR["aim_z"]])
    u = unit(lid_window_onshape() - a_o)
    return a_o + np.array([0.0, 0.0, top_drop()]), u


MOVES = {"front": front_move, "left": left_move, "top": top_move}


# ------------------------------------------------------------------------------------------------ parts
def colour(name: str) -> tuple[tuple[float, float, float], float]:
    n = name.lower()
    if "glass" in n or "window" in n:
        return (0.55, 0.80, 0.95), 0.55
    if "amazemet" in n:
        return (0.33, 0.34, 0.37), 1.0
    if n.startswith("(machine)"):
        return (0.76, 0.77, 0.79), 1.0
    if "face plate" in n or "detent collar" in n:
        return (0.93, 0.47, 0.10), 1.0
    if "(print)" in n:
        return (0.16, 0.16, 0.18), 1.0
    if "screen" in n:
        return (0.12, 0.30, 0.62), 1.0
    if "lens" in n or "connector" in n or "display" in n or "magnetic" in n:
        return (0.06, 0.06, 0.07), 1.0
    if "camera" in n or "raspberry pi 5" in n:
        return (0.07, 0.45, 0.22), 1.0
    if "cooler" in n:
        return (0.30, 0.31, 0.34), 1.0
    if "extrusion" in n or "post rod" in n:
        return (0.80, 0.81, 0.83), 1.0
    return (0.80, 0.81, 0.83), 1.0


def unit_of(name: str, shape) -> str | None:
    m = re.match(r"(FRONT|LEFT|TOP)\b", name)
    if m:
        return m.group(1).lower()
    base = name.split(" [")[0]
    if base in FRONT_PORT:
        return "front"
    if base in LEFT_PORT:
        return "left"
    if name.startswith("(bought)"):
        bb = shape.BoundingBox()
        if bb.zmin >= 1590:
            return "top"
        return "left" if bb.xmax < -140 else "front"
    return None             # the rest of Onshape's rough machine: the model replaces it


def step_of(u: str, name: str) -> str:
    """The assembly step a part belongs to (assembly.py moves each step's parts together)."""
    n = name.lower()
    if n.startswith("(machine)"):
        return "port"
    if u == "front":
        for key, words in (("socket", ("socket",)), ("face", ("face plate",)), ("hq", ("hq camera", "(bought) lens")),
                           ("wide", ("camera module 3",)), ("pi", ("pi 5",)), ("display", ("display",))):
            if any(w in n for w in words):
                return key
    if u == "left":
        for key, words in (("collar", ("collar",)), ("face", ("face plate",)), ("cam", ("camera module 3",)),
                           ("pi", ("pi 5",)), ("display", ("display",))):
            if any(w in n for w in words):
                return key
    if u == "top":
        for key, words in (("base", ("magnetic base",)), ("post", ("post rod",)), ("collar", ("detent collar",)),
                           ("hub", ("hub",)), ("arm", ("extrusion",)), ("pod", ("camera pod", "hq camera", "(bought) lens"))):
            if any(w in n for w in words):
                return key
        return "box"
    raise ValueError(f"no step for {u}: {name}")


@dataclass
class Piece:
    name: str                 # Onshape's part name ("[k]" when one part has several solids)
    unit: str                 # front | left | top
    step: str                 # assembly step, see step_of()
    shape: cq.Shape           # placed on the model
    color: tuple
    opacity: float


def to_location(m: np.ndarray) -> cq.Location:
    from OCP.gp import gp_Trsf
    t = gp_Trsf()
    t.SetValues(*[float(m[i, j]) for i in range(3) for j in range(4)])
    return cq.Location(t)


def pieces() -> list[Piece]:
    """Every Onshape part the render uses, moved onto the model."""
    out = []
    for name, shape in read_named_solids(EXPORTS / "onshape_partstudio.step"):
        u = unit_of(name, shape)
        if u is None:
            continue
        st = step_of(u, name)
        m = MOVES[u]()
        if u == "top" and st in ("base", "post"):
            m = np.eye(4)                   # they stay on the frame's top
        c, op = colour(name)
        out.append(Piece(name, u, st, shape.moved(to_location(m)), c, op))
    return out


def tess(shape, tol=0.15):
    import pyvista as pv
    v, t = shape.tessellate(tol, 0.25)
    pts = np.array([[p.x, p.y, p.z] for p in v])
    m = pv.PolyData(pts, np.hstack([[3, *tri] for tri in t]))
    return m.compute_normals(split_vertices=True, feature_angle=35, auto_orient_normals=False)


# ------------------------------------------------------------------------------------------------ checks
def clearances(ps: list[Piece]) -> dict:
    """Every unit part against every model part near it: the smallest gap per unit, and any overlap."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps

    machine = [p for p in R.parts() if p.name.split(" [")[0] not in HIDE_IN_MODEL]
    res = {}
    for u in UNITS:
        mine = [p for p in ps if p.unit == u and p.step != "port"]
        best, hits = (math.inf, "", ""), []
        for p in mine:
            bb = p.shape.BoundingBox()
            for q in machine:
                qb = q.shape.BoundingBox()
                if (bb.xmin - 60 > qb.xmax or qb.xmin - 60 > bb.xmax or bb.ymin - 60 > qb.ymax or qb.ymin - 60 > bb.ymax
                        or bb.zmin - 60 > qb.zmax or qb.zmin - 60 > bb.zmax):
                    continue
                d = BRepExtrema_DistShapeShape(p.shape.wrapped, q.shape.wrapped)
                d.Perform()
                gap = d.Value() if d.IsDone() else math.nan
                if gap < best[0]:
                    best = (gap, p.name, q.name)
                if gap < 1e-6:
                    op = BRepAlgoAPI_Common(p.shape.wrapped, q.shape.wrapped)
                    op.Build()
                    g = GProp_GProps()
                    BRepGProp.VolumeProperties_s(op.Shape(), g)
                    if g.Mass() > 0.01:
                        hits.append({"unit_part": p.name, "model_part": q.name, "overlap_mm3": round(g.Mass(), 2)})
        res[u] = {"nearest_model_part": best[2], "unit_part": best[1], "gap_mm": round(best[0], 1),
                  "interference": hits}
    return res


# ------------------------------------------------------------------------------------------------ moving parts
def _gap(a, b, margin=80.0) -> float:
    """Shortest distance between two shapes (inf when their boxes are more than `margin` apart)."""
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if (ba.xmin - margin > bb.xmax or bb.xmin - margin > ba.xmax or ba.ymin - margin > bb.ymax
            or bb.ymin - margin > ba.ymax or ba.zmin - margin > bb.zmax or bb.zmin - margin > ba.zmax):
        return math.inf
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value() if d.IsDone() else math.nan


_MESH: dict = {}


def _mesh_of(name: str, shape):
    """A part's surface mesh (cached by name), for the sweeps: exact B-rep distances against the long hose solids
    take minutes per angle, and a 0.3 mm tessellation is close enough to find the nearest pair."""
    key = (name, id(shape))
    if key not in _MESH:
        _MESH[key] = tess(shape, 0.3)
    return _MESH[key]


def _signed_min(points_mesh, surface) -> float:
    """The smallest signed distance from a mesh's points to a closed surface (negative: inside it)."""
    if points_mesh.n_points == 0:
        return math.inf
    d = points_mesh.compute_implicit_distance(surface)["implicit_distance"]
    return float(np.min(d))


def _nearest(moving, still, m=None, margin=80.0):
    """(gap, moving part, still part): the closest pair, with `moving` turned by the 4 x 4 `m`. Gaps come from the
    parts' meshes, both ways (each one's vertices against the other's surface); a negative gap is an overlap that
    deep, reported as 0."""
    best = (math.inf, "", "")
    st = [(nb, _mesh_of(nb, b)) for nb, b in still]
    for na, a in moving:
        ma = _mesh_of(na, a)
        if m is not None:
            ma = ma.transform(np.asarray(m, float), inplace=False)
        xa0, xa1, ya0, ya1, za0, za1 = ma.bounds
        for nb, mb in st:
            xb0, xb1, yb0, yb1, zb0, zb1 = mb.bounds
            if (xa0 - margin > xb1 or xb0 - margin > xa1 or ya0 - margin > yb1 or yb0 - margin > ya1
                    or za0 - margin > zb1 or zb0 - margin > za1):
                continue
            g = _signed_min(ma, mb)
            near = mb.clip_box((xa0 - margin, xa1 + margin, ya0 - margin, ya1 + margin, za0 - margin, za1 + margin),
                               invert=False)
            if near.n_points:
                g = min(g, _signed_min(near.extract_surface(algorithm="dataset_surface"), ma))
            if g < best[0]:
                best = (g, na, nb)
    return (max(best[0], 0.0) if not math.isinf(best[0]) else best[0], best[1], best[2])


def _rec(angle, best) -> dict:
    return {"deg": angle, "gap_mm": None if math.isinf(best[0]) else round(best[0], 1), "unit_part": best[1],
            "nearest": best[2]}


def motion(ps: list[Piece]) -> dict:
    """The units against the machine's moving parts, and against the limits Audrey gave (Dec 29-30)."""
    machine = [p for p in R.parts() if p.name.split(" [")[0] not in HIDE_IN_MODEL]
    by_unit = {u: [(p.name, p.shape) for p in ps if p.unit == u] for u in UNITS}
    out = {}

    # 1. the door swings on its back-edge hinge, the left unit and its sight glass ring riding on it. The export draws
    #    the door 236 wide, reaching 268 from the hinge to its ears; Audrey read a swing radius of about 300. So the
    #    sweep is run twice: about the drawn hinge, and about a hinge 32 mm further back, which makes the ears' radius
    #    300 (one reading of the 300; what it was measured to is open)
    door = R.joint("door")
    still = [(p.name, p.shape) for p in machine if p.group not in ("door",)] + by_unit["front"] + by_unit["top"]
    left = by_unit["left"]
    ears = R.part("door").BoundingBox()
    hinge = door["point"]
    r_ears = float(np.hypot(ears.xmin - hinge[0] if abs(ears.xmin - hinge[0]) > abs(ears.xmax - hinge[0])
                            else ears.xmax - hinge[0], ears.ymin - hinge[1]))
    sweeps = {}
    for label, dy in (("drawn hinge", 0.0), ("hinge 32 mm further back (ears on a 300 mm radius)", 32.0)):
        pt = hinge + np.array([0.0, dy, 0.0])
        m_move = translate([0.0, dy, 0.0]) if dy else np.eye(4)
        recs = []
        for a in range(0, int(door["deg"]) + 1, 5):
            m = R.joint_matrix("door", a, point=pt)
            if dy:          # the door itself is drawn about the drawn hinge: move unit and door together
                m = m @ m_move @ translate([0.0, -dy, 0.0])
            recs.append(_rec(a, _nearest(left, still, m)))
        first = next((r["deg"] for r in recs if r["gap_mm"] is not None and r["gap_mm"] < 0.05), None)
        reach = 0.0
        for _, shp in left:
            bb = shp.BoundingBox()
            for x in (bb.xmin, bb.xmax):
                for y in (bb.ymin, bb.ymax):
                    reach = max(reach, float(np.hypot(x - pt[0], y - pt[1])))
        sweeps[label] = {"hinge": np.round(pt, 1).tolist(), "first_contact_deg": first,
                         "smallest_gap": min((r for r in recs if r["gap_mm"] is not None), key=lambda r: r["gap_mm"]),
                         "left_unit_reach_from_hinge_mm": round(reach, 0), "steps": recs}
    out["door_swing"] = {"opens_deg": door["deg"], "door_reach_to_ears_mm": round(r_ears, 0),
                         "audrey_swing_radius_mm": R.DOOR_SWING_R, "sweeps": sweeps}

    # 2. the door's two swing bolts (star knobs) on the chamber's front, left of the view port: shut, and turned
    #    0-180 deg about their pins, over the top (the export's open position), against the front and left units
    #    (the units' own parts, and the Onshape LED cover, port nut and glass the front socket fits, apart)
    bolts = {}
    own = [(p.name, p.shape) for p in ps if p.unit in ("front", "left") and p.step != "port"]
    port = [(p.name, p.shape) for p in ps if p.unit == "front" and p.step == "port"]
    for jn in ("clamp0", "clamp1"):
        j = R.joint(jn)
        mine = [(p.name, p.shape) for p in machine if p.group == jn]
        recs = {"units": [], "led_cover_nut_glass": []}
        for a in range(0, int(j["deg"]) + 1, 15):
            m = R.joint_matrix(jn, a)
            recs["units"].append(_rec(a, _nearest(mine, own, m)))
            recs["led_cover_nut_glass"].append(_rec(a, _nearest(mine, port, m)))
        bolts[jn] = {"pin": np.round(j["point"], 1).tolist(),
                     **{k: {"shut": v[0], "first_contact_deg": next((r["deg"] for r in v if r["gap_mm"] is not None
                                                                     and r["gap_mm"] < 0.05), None),
                            "smallest_gap": min((r for r in v if r["gap_mm"] is not None), key=lambda r: r["gap_mm"],
                                                default=None), "steps": v} for k, v in recs.items()}}
    out["swing_bolts"] = bolts

    # 3. the lid opens about its left hinge (105 deg), with the top unit's arm parked (swung PARK deg about the post)
    #    and, to show the arm must be parked first, in its working position
    lid = R.joint("lid")
    lid_parts = [(p.name, p.shape) for p in machine if p.group == "lid"]
    top = [(p.name, p.shape) for p in ps if p.unit == "top"]
    swing = [(p.name, p.shape) for p in ps if p.unit == "top" and p.step in ("hub", "arm", "pod", "box")]
    fixed = [(p.name, p.shape) for p in ps if p.unit == "top" and p.step not in ("hub", "arm", "pod", "box")]
    park = rotation_z(PARK_DEG, POST_XY)
    parked = [(n, s.moved(to_location(park))) for n, s in swing] + fixed
    parked = [(n, s.moved(to_location(park))) for n, s in swing]      # the arm, hub, pod and box: base and post apart
    lid_out = {}
    for label, unit_parts in (("arm parked", parked), ("arm working", swing), ("base and post", fixed)):
        recs = [_rec(a, _nearest(lid_parts, unit_parts, R.joint_matrix("lid", a))) for a in range(0, int(lid["deg"]) + 1, 5)]
        first = next((r["deg"] for r in recs if r["gap_mm"] is not None and r["gap_mm"] < 0.05), None)
        lid_out[label] = {"first_contact_deg": first,
                          "smallest_gap": min((r for r in recs if r["gap_mm"] is not None), key=lambda r: r["gap_mm"],
                                              default=None), "steps": recs}
    # the arm's own swing to its park, with the lid shut, against the machine
    still_top = [(p.name, p.shape) for p in machine]
    arm = [_rec(a, _nearest(swing, still_top, rotation_z(a, POST_XY))) for a in range(0, int(PARK_DEG) + 1, 15)]
    lid_out["arm swinging to park, lid shut"] = {"smallest_gap": min((r for r in arm if r["gap_mm"] is not None),
                                                                     key=lambda r: r["gap_mm"], default=None),
                                                 "steps": arm}
    out["lid"] = {"hinge": np.round(lid["point"], 1).tolist(), "opens_deg": lid["deg"], "park_deg": PARK_DEG, **lid_out}

    # 4. the walkway: nothing fixed more than 400 mm in front of Mark A (Audrey, F1)
    out["walkway"] = {u: {"front_most_y": round(min(s.BoundingBox().ymin for _, s in by_unit[u]), 1),
                          "margin_mm": round(min(s.BoundingBox().ymin for _, s in by_unit[u]) - R.WALKWAY_Y, 1)}
                      for u in UNITS}

    # 5. the zone right of the couplings (Audrey, Dec 30): x from the coupling's near edge, the floor up to the stub
    out["coupling_zone"] = {u: {"gap_mm": round(_box_gap(by_unit[u], R.COUPLING_ZONE_X, R.COUPLING_ZONE_TOP), 0)}
                            for u in UNITS}

    # 6. the magnetic base's footprint on the cabinet's top: its margins to the top's left and front edges
    base = [s for n, s in fixed if "magnetic" in n.lower()][0].BoundingBox()
    out["magnetic_base_on_cabinet"] = {"to_left_edge_mm": round(base.xmin - R.CABINET_LEFT_X, 1),
                                       "to_front_edge_mm": round(base.ymin - R.CABINET_FRONT_Y, 1),
                                       "base_bottom_z": round(base.zmin, 1), "cabinet_top_z": R.CABINET_TOP}
    return out


PARK_DEG = 90.0                      # Onshape's `park`: the arm swings this far about the post to its parked dimple
POST_XY = (-90.0, 195.0)             # the post's axis (Onshape's post_x and post rod)


def rotation_z(deg, xy) -> np.ndarray:
    return R.rotation((xy[0], xy[1], 0.0), (0.0, 0.0, 1.0), deg)


def _box_gap(shapes, x0, z1) -> float:
    """Gap from the shapes' boxes to the box x >= x0, z <= z1 (any y)."""
    g = math.inf
    for _, s in shapes:
        bb = s.BoundingBox()
        dx = max(0.0, x0 - bb.xmax)
        dz = max(0.0, bb.zmin - z1)
        g = min(g, math.hypot(dx, dz))
    return g


def window_fit(ps: list[Piece]) -> dict:
    """The top camera's view through the refined lid window: where its line crosses the glass, and how big its view
    is there against the glass (60 x 64, 54 x 58 clear inside the plate)."""
    aim, up = sight_line()
    w, n = R.windows()["lid_window"], R.windows()["lid_window_n"]
    s = float((w - aim) @ n / (up @ n))
    hit = aim + up * s
    lens = [p for p in ps if p.unit == "top" and p.name.split(" [")[0] == "(bought) lens"][0].shape.BoundingBox()
    lens_c = np.array([(lens.xmin + lens.xmax) / 2, (lens.ymin + lens.ymax) / 2, (lens.zmin + lens.zmax) / 2])
    d = float(np.linalg.norm(lens_c - hit))
    hq = (math.degrees(math.atan(6.287 / 2 / 16.0)), math.degrees(math.atan(4.712 / 2 / 16.0)))
    cos_i = abs(float(up @ n))
    foot = (14.0 + 2 * (d - 10.0) * math.tan(math.radians(hq[0])), (14.0 + 2 * (d - 10.0) * math.tan(math.radians(hq[1]))) / cos_i)
    return {"line_hits_glass_at": np.round(hit, 1).tolist(), "off_center_mm": round(float(np.linalg.norm(hit - w)), 1),
            "line_to_glass_normal_deg": round(math.degrees(math.acos(cos_i)), 1),
            "lens_to_glass_mm": round(d, 0), "view_on_glass_mm": [round(foot[0], 0), round(foot[1], 0)],
            "glass_mm": [60, 64], "clear_in_plate_mm": [54, 58]}


def main() -> None:
    ps = pieces()
    fm = front_move()
    w_o, w_v = lid_window_onshape(), lid_window_model()
    aim, up = sight_line()
    win = R.windows()
    n_v = unit(win["viewport_n"])
    report = {
        "model": R.SOURCE + " (repowder_machine.step and repowder_dims.json, moved into the model frame)",
        "moves": {
            "front": {"matrix": np.round(fm, 4).tolist(),
                      "onshape_port": [VAR["fp_x"], VAR["ch_front_y"], VAR["fp_z"]],
                      "model_port": np.round(win["viewport_face"], 1).tolist(),
                      "onshape_axis_tilt_yaw_deg": [VAR["fp_tilt"], VAR["fp_yaw"]],
                      "model_axis_tilt_yaw_deg": [round(math.degrees(math.asin(n_v[2])), 1),
                                                  round(math.degrees(math.atan2(-n_v[0], -n_v[1])), 1)]},
            "left": {"translation_mm": np.round(left_move()[:3, 3], 1).tolist(),
                     "onshape_sight_glass": [VAR["lp_y"], VAR["lp_z"]],
                     "model_sight_glass": np.round(SIGHT_BASE[1:], 1).tolist()},
            "top": {"arm_lowered_mm": round(-top_drop(), 1),
                    "onshape_lid_window": np.round(w_o, 1).tolist(), "model_lid_window": np.round(w_v, 1).tolist(),
                    "aim_point": np.round(aim, 1).tolist(),
                    "line_below_horizontal_deg": round(math.degrees(math.asin(up[2])), 1)},
        },
        "clearances": clearances(ps),
        "top_window": window_fit(ps),
        "motion": motion(ps),
    }
    path = EXPORTS / "placement.json"
    path.write_text(json.dumps(report, indent=1) + "\n")
    short = {k: v for k, v in report.items() if k != "motion"}
    print(json.dumps(short, indent=1))
    mo = report["motion"]
    for label, sw in mo["door_swing"]["sweeps"].items():
        print("door,", label, "first contact", sw["first_contact_deg"], "smallest", sw["smallest_gap"],
              "reach", sw["left_unit_reach_from_hinge_mm"])
    for jn, b in mo["swing_bolts"].items():
        for k in ("units", "led_cover_nut_glass"):
            print(jn, k, "shut", b[k]["shut"], "first contact", b[k]["first_contact_deg"], "smallest", b[k]["smallest_gap"])
    for k in ("arm parked", "arm working", "base and post", "arm swinging to park, lid shut"):
        print("lid,", k, mo["lid"][k].get("first_contact_deg"), mo["lid"][k]["smallest_gap"])
    print("walkway", mo["walkway"])
    print("coupling zone", mo["coupling_zone"])
    print("magnetic base", mo["magnetic_base_on_cabinet"])


if __name__ == "__main__":
    main()
