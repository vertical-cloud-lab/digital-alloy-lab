"""The refined rePowder model: byu-vcl's export (vertical-lab/repowder/export/), pinned at one commit.

byu-vcl PR 318 refined the rePowder model with Audrey Christiansen's readings at the machine (Dec 29) and the Dec 4
calipers on the cone, and exported it: STEP files with one named, coloured solid per part, and repowder_dims.json, where
every dimension is marked measured, video, vendor or assumed. That model grew out of this folder's model.py, so most
parts keep their names. Its origin is Mark A, the floor under the cone's axis, 288 mm right of this folder's origin (the
floor under the furnace axis), with the same axes.

This module downloads the export once into .cache/repowder/<commit>/, reads the machine and the cup, moves them into this
folder's frame, and gives each part the group the scenes move it by. model.parts() uses them when VIZ3D_MODEL is
"refined" (the default). overrides() gives model.py the numbers the scenes use, taken from the export: the joints (lid,
latch, door, door clamps), the chamber's underside, the cup's heights and the cabinet's front.

COMMIT is the only pin. To move to a newer export, change that one line, then run `python repowder.py` to see what
changed. Until the export carries them, two things from Audrey's answers of Dec 30 (digital-alloy-lab
atomizer-collection-cup/robot/readings.md, on claude/issue-646-20261223-1913) are applied here:

- The hose loop's far leg. Her 166 mm is to the hose's near side, so the leg spans 166-184 mm and its centre is 175, not
  166 (photo question 4). cone_hoses is rebuilt with 175, after checking that a rebuild with the export's own number
  gives the export's hoses. If a newer export already has the leg's centre at 175, nothing is rebuilt.
- Her stay-out zone: everything right of the couplings, from the coupling's closest edge (65.97 mm right of the cone's
  axis) and from the couplings down to the floor (KEEP_OUT, in this folder's frame). collide.py reports any moving part
  that enters it.

The ultrasonic stack is this folder's own (model.stack_parts), so VIZ3D_STACK still works. In the measured set-up it is
the export's, part for part.

    python repowder.py         # download (once), list what differs from the old model, check the hose fix
"""
from __future__ import annotations

import json
import math
import sys
import urllib.request
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# ----------------------------------------------------------------------------------------------- the pin
COMMIT = "e80a9256e319b5fd753796754903086a032157b9"      # byu-vcl e80a925 (PR 318, 2026-12-31): the one line to change
BASE = f"https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/{COMMIT}/vertical-lab/repowder/export/"
CACHE = HERE / ".cache" / "repowder" / COMMIT[:12]
FILES = ("repowder_dims.json", "repowder_machine.step", "repowder_cup.step", "README.md")

# Audrey, Dec 30 (readings.md): the 166 mm to the loop's far leg is to the hose's near side
LOOP_NEAR_SIDE = 166.0


def fetch(name: str) -> Path:
    """The export's file `name` at COMMIT, downloaded once into CACHE."""
    path = CACHE / name
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(BASE + name, headers={"User-Agent": "viz3d-repowder-loader"})
        with urllib.request.urlopen(req, timeout=180) as r:
            data = r.read()
        tmp = path.with_name(path.name + ".part")
        tmp.write_bytes(data)
        tmp.replace(path)
    return path


@lru_cache(maxsize=None)
def data() -> dict:
    """repowder_dims.json: the dimensions, every part (group, status, colour, box), the joints and the frames."""
    return json.loads(fetch("repowder_dims.json").read_text())


def dim(key: str):
    v = data()["dims"][key]["value"]
    return tuple(float(x) for x in v) if isinstance(v, list) else float(v)


def model_from_mark_a() -> np.ndarray:
    m = np.array(data()["frames"]["model_from_mark_a"], float)
    if not np.allclose(m[:3, :3], np.eye(3)):
        raise ValueError("model_from_mark_a is no longer a translation: repowder.py needs a rotation here")
    return m


def shift() -> np.ndarray:
    """Mark A -> this folder's frame: (288, 0, 0) at e80a925."""
    return model_from_mark_a()[:3, 3]


def to_model(p) -> np.ndarray:
    """A point in Mark A's frame -> this folder's frame."""
    return np.asarray(p, float) + shift()


def ax(x_a: float) -> float:
    return float(x_a) + float(shift()[0])


# ------------------------------------------------------------------------------------------- joints
# each joint's parts move as one scene group; the names the scenes already use where the old model had the joint
JOINT_GROUP = {"lid": "hood", "latch": "latch", "loop": "loop", "bolt": "bolt", "door": "door",
               "cone_latch_l": "cone_latch_l", "cone_latch_r": "cone_latch_r"}


@lru_cache(maxsize=None)
def joints() -> dict:
    """The export's joints in this folder's frame: {name: dict(kind, parts, parent, point, axis, deg | vec)}."""
    out = {}
    for name, j in data()["joints"].items():
        d = dict(j)
        if j["kind"] == "hinge":
            d["point"] = to_model(j["point"])
            d["axis"] = np.asarray(j["axis"], float) / np.linalg.norm(j["axis"])
        else:
            d["vec"] = np.asarray(j["vec"], float)
        out[name] = d
    return out


def group_of_joint(name: str) -> str:
    return JOINT_GROUP.get(name, name)          # clamp0, clamp1: their own groups, as in the old model


def hinge_matrix(point, axis, deg) -> np.ndarray:
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    t = math.radians(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    R = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
    m = np.eye(4)
    m[:3, :3] = R
    m[:3, 3] = np.asarray(point, float) - R @ np.asarray(point, float)
    return m


def joint_matrix(name: str, value: float) -> np.ndarray:
    """4x4 of joint `name` at `value` (0 = as built, 1 = its full travel), about its axis as built: for a child joint
    (the loop on the latch's lever) in its parent's frame, as byu-vcl's model.joint_matrix()."""
    j = joints()[name]
    if j["kind"] == "slide":
        m = np.eye(4)
        m[:3, 3] = j["vec"] * value
        return m
    return hinge_matrix(j["point"], j["axis"], j["deg"] * value)


# -------------------------------------------------------------------------------------------- parts
# Parts the old model doesn't have: (group, cut in cutaways, tessellation tolerance), as byu-vcl's model.py builds them
# at COMMIT. A joint's parts go in its group (JOINT_GROUP) whatever this says.
NEW_PARTS = {
    "furnace_ext": ("furnace", True, 0.4), "hood_window_plate": ("hood", True, 0.2), "hood_hinge_leaf": ("hood", True, 0.2),
    "latch_foot": ("furnace", True, 0.2), "latch_base": ("furnace", True, 0.15), "latch_pin": ("furnace", True, 0.1),
    "latch_lever": ("latch", True, 0.2), "latch_loop": ("loop", True, 0.12), "latch_keeper": ("hood", True, 0.2),
    "latch_bolt": ("bolt", True, 0.1), "bolt_housing": ("furnace", True, 0.2),
    "door_kf_clamp": ("door", False, 0.3),
    "cone_latch_l": ("cone_latch_l", False, 0.2), "cone_latch_l_grip": ("cone_latch_l", False, 0.2),
    "cone_latch_r": ("cone_latch_r", False, 0.2), "cone_latch_r_grip": ("cone_latch_r", False, 0.2),
    "cone_couplings": ("couplings", False, 0.2), "cone_hoses": ("couplings", False, 0.4),
}
PIPE = ("pipes", False, 0.5)         # pipe_*: the utility lines, swept solids here (the old model drew them in PyVista)
STACK_PARTS = ("plate", "connector", "upper_sonotrode", "sonotrode", "booster", "transducer", "stack_cover")


@lru_cache(maxsize=None)
def solids(group: str) -> dict:
    """{name: (shape in this folder's frame, (r, g, b), opacity)} of repowder_<group>.step ("machine" or "cup")."""
    import cadquery as cq
    a = cq.Assembly.importStep(str(fetch(f"repowder_{group}.step")))
    dx = cq.Vector(*map(float, shift()))
    out = {}

    def walk(node, loc):
        here = loc * node.loc if node.loc is not None else loc
        if node.obj is not None:
            shape = node.obj.moved(here) if here is not None else node.obj
            c = node.color.toTuple() if node.color is not None else (0.7, 0.7, 0.7, 1.0)
            out[node.name] = (shape.translate(dx), tuple(round(float(v), 3) for v in c[:3]), round(float(c[3]), 3))
        for ch in node.children:
            walk(ch, here)
    for ch in a.children:
        walk(ch, cq.Location())
    return out


# ------------------------------------------------------------------------------- the hose fix (Audrey, Dec 30)
def hose_paths(far: float) -> dict:
    """byu-vcl's model.hose_paths() at COMMIT, in this folder's frame, with the loop's far leg centred `far` mm from the
    cone's axis. The export builds it with dim('couplings.loop_far_r')."""
    cx = to_model((0.0, 0.0, 0.0))[0]                            # the cone's axis: Mark A
    fy = dim("cabinet.front_y")
    kf = dim("cone.kf_face_z")
    coupling_x = cx + dim("couplings.edge_r") + dim("couplings.body_d") / 2
    zc0 = kf - dim("couplings.bottom_below_face")
    stub = dim("couplings.stub_z")
    zf = zc0 - dim("couplings.fitting_d")
    first = [(coupling_x, 0, zf), (coupling_x, -4, zf - 60), (coupling_x + 8, -10, 42), (cx + 118, -14, 15),
             (cx + 150, -8, 28), (cx + far, 0, 90), (cx + far, 22, 200), (cx + far + 4, 70, 300),
             (cx + far + 14, fy - 10, 360), (cx + far + 18, fy + 12, 380)]
    second = [(coupling_x - 16, 26, stub - 6), (coupling_x - 12, 40, stub - 60), (cx + 112, 62, 150),
              (cx + 130, 100, 92), (cx + 150, fy - 8, 84), (cx + 158, fy + 12, 90)]
    return {"first": first, "second": second}


def hose(pts, r: float):
    """byu-vcl's model.hose(): a round hose of radius r swept along a spline through pts."""
    import cadquery as cq
    V = cq.Vector
    vs = [V(*map(float, p)) for p in pts]
    path = cq.Wire.assembleEdges([cq.Edge.makeSpline(vs)])
    t0 = path.tangentAt(0.0)
    x0 = t0.cross(V(0, 0, 1)) if abs(t0.z) < 0.9 else t0.cross(V(1, 0, 0))
    plane = cq.Plane(origin=vs[0], xDir=x0.normalized(), normal=t0)
    return cq.Workplane(plane).circle(r).sweep(cq.Workplane().add(path), transition="round").val()


def hoses(far: float):
    import cadquery as cq
    r = dim("couplings.hose_d") / 2
    return cq.Compound.makeCompound([hose(p, r) for p in hose_paths(far).values()])


def loop_far_centre() -> float:
    """Where the far leg's centre belongs: Audrey's near-side reading plus the hose's radius (175 at e80a925)."""
    return LOOP_NEAR_SIDE + dim("couplings.hose_d") / 2


@lru_cache(maxsize=None)
def hose_fix() -> dict:
    """Rebuild cone_hoses with the far leg's centre at loop_far_centre(), if the export still has it elsewhere and a
    rebuild with the export's own number reproduces the export's hoses. {"shape": the hoses to use, "note": what was done}."""
    shape = solids("machine")["cone_hoses"][0]
    used = dim("couplings.loop_far_r")
    want = loop_far_centre()
    if abs(used - want) < 0.5:
        return dict(shape=shape, fixed=False, note=f"the export already has the far leg's centre at {used:g} mm")
    check = hoses(used)
    b0, b1 = shape.BoundingBox(), check.BoundingBox()
    box_d = max(abs(getattr(b0, k) - getattr(b1, k)) for k in ("xmin", "xmax", "ymin", "ymax", "zmin", "zmax"))
    vol_d = abs(shape.Volume() - check.Volume()) / shape.Volume()
    if box_d > 0.2 or vol_d > 1e-3:
        return dict(shape=shape, fixed=False,
                    note=f"not rebuilt: a rebuild with the export's {used:g} mm differs from its hoses by {box_d:.2f} mm "
                         f"(box) and {100 * vol_d:.2f} % (volume), so the route has changed: check hose_paths()")
    return dict(shape=hoses(want), fixed=True,
                note=f"rebuilt with the far leg's centre {want:g} mm from the cone's axis (the export: {used:g}); a "
                     f"rebuild with {used:g} matches the export's hoses to {box_d:.3f} mm")


# --------------------------------------------------------------------------------- the stay-out zone (Audrey)
def keep_out() -> dict:
    """Audrey's stay-out zone (Dec 30), as an axis-aligned box in this folder's frame: everything right of the
    couplings, from the coupling's closest edge (couplings.edge_r right of the cone's axis), from the couplings' top down
    to the floor. Front to back it runs from the walkway line (nothing may stand further out) to the cabinet's front."""
    x0 = ax(dim("couplings.edge_r"))
    z1 = solids("machine")["cone_couplings"][0].BoundingBox().zmax
    y0 = dim("room.walkway_y") if "room.walkway_y" in data()["dims"] else -400.0
    y1 = dim("cabinet.front_y")
    return dict(name="right of the couplings", lo=np.array([x0, y0, 0.0]), hi=np.array([x0 + 2000.0, y1, z1]),
                source="Audrey, Dec 30 (readings.md, change 4): stay out of everything right of the couplings, "
                       "from the couplings down to the floor; the zone starts at the coupling's closest edge, "
                       f"{dim('couplings.edge_r'):g} mm right of the axis")


# ----------------------------------------------------------------------------------------- for model.py
def parts(old: list, stack: list) -> list:
    """The refined machine and cup as model.Part's in this folder's frame. `old` is the old model's parts (their groups,
    cut flags and tolerances are kept for the names they share, and its floor is kept); `stack` is model.stack_parts()
    for the current VIZ3D_STACK set-up."""
    from model import Part
    by_name = {p.name: p for p in old}
    in_joint = {n: group_of_joint(j) for j, jd in joints().items() for n in jd["parts"]}
    fix = hose_fix()
    out = [by_name["floor"]]
    for group in ("machine", "cup"):
        for name, (shape, color, opacity) in solids(group).items():
            if name in STACK_PARTS:
                continue
            if name == "cone_hoses":
                shape = fix["shape"]
            if name in by_name:
                p = by_name[name]
                g, cut, tol = p.group, p.cut, p.tol
            elif name.startswith("pipe_"):
                g, cut, tol = PIPE
            else:
                g, cut, tol = NEW_PARTS.get(name, ("machine", True, 0.3))
            out.append(Part(name, shape, color, in_joint.get(name, g), opacity=opacity, cut=cut, tol=tol))
    return out + list(stack)


def overrides(old: dict) -> dict:
    """model.py's constants that differ in the refined model, from the export. `old` is model.py's globals: the cup is
    moved by as much as the export's container moved from the old one."""
    j = joints()
    ch_x = (ax(dim("chamber.left_x")), ax(dim("chamber.round_c_x")))
    ch_y = (dim("chamber.front_y"), dim("chamber.front_y") + dim("chamber.depth"))
    ch_top, ch_bottom = dim("chamber.top_z"), dim("chamber.underside_z")
    cup = solids("cup")
    dz = cup["container"][0].BoundingBox().zmin - old["CONT_Z"][0]
    up = lambda z: (z[0] + dz, z[1] + dz)
    fr_x = tuple(ax(x) for x in dim("cabinet.x"))
    fr_y = (dim("cabinet.front_y"), dim("cabinet.back_y"))
    fr_z = (dim("cabinet.underside_z"), dim("cabinet.top_z"))
    vn = old["VIEWPORT_N"]
    glass = solids("machine")["viewport_glass"][0].Center()
    viewport = np.array([glass.x, glass.y, glass.z]) - vn * 7.0        # the glass is built 4-10 mm out along the normal
    clamps = sorted(k for k in j if k.startswith("clamp"))
    lid, door = j["lid"], j["door"]
    o = dict(
        CH_X=ch_x, CH_Y=ch_y, CH_TOP=ch_top, CH_BOTTOM=ch_bottom, CH_Z=(ch_bottom, ch_top),
        SLOPE_C=ch_bottom + ch_x[1], CH_RIGHT=ch_x[1] + ch_y[1],
        KF_FACE=dim("cone.kf_face_z"), CHUTE_Z=(dim("cone.kf_face_z"), ch_bottom),
        VALVE_Z=up(old["VALVE_Z"]), CLAMP_Z=up(old["CLAMP_Z"]), CVALVE_Z=up(old["CVALVE_Z"]), CONT_Z=up(old["CONT_Z"]),
        VIEWPORT=viewport,
        HINGE=np.asarray(lid["point"], float), LID_AXIS=tuple(lid["axis"]), LID_OPEN_DEG=float(lid["deg"]),
        DOOR_HINGE=np.asarray(door["point"][:2], float), DOOR_AXIS=tuple(door["axis"]), DOOR_OPEN_DEG=float(door["deg"]),
        CLAMP_PTS=[np.asarray(j[k]["point"], float) for k in clamps], CLAMP_AXES=[np.asarray(j[k]["axis"]) for k in clamps],
        CLAMP_SWING=tuple(float(j[k]["deg"]) for k in clamps),
        FR_X=fr_x, FR_Y=fr_y, FR_Z=fr_z,
        PANEL_C=np.array([fr_x[1] - 145.0, fr_y[0] + 20.0, 1350.0]),
        SWITCH_C=np.array([fr_x[1] - 110.0, fr_y[0] - 14.0, 1100.0]),
        HMI_C=np.array([fr_x[1] + 170.0, 40.0, 1450.0]),
        KEEP_OUT=[keep_out()],
        LATCH=latch_setup(),
    )
    # the chute's inside, for the particles and the argon: the measured cone's bore up to its spigot, then the funnel
    rb = dim("cone.bore") / 2
    z1 = dim("cone.kf_face_z") + dim("cone.spigot_len")
    o["CHUTE_INNER"] = [(o["CONT_Z"][1], rb), (z1, rb), (z1 + dim("cone.h") - 4.0, dim("cone.top_d") / 2 - 3.0),
                        (ch_bottom, dim("cone.top_d") / 2 - 3.0)]
    return o


# ------------------------------------------------------------------------------------ the lid's draw latch
def _cylinders(shape):
    """(radius, point on the axis, axis direction) of each cylindrical face of `shape`."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Cylinder
    out = []
    for f in shape.Faces():
        s = BRepAdaptor_Surface(f.wrapped)
        if s.GetType() == GeomAbs_Cylinder:
            c = s.Cylinder()
            p, d = c.Axis().Location(), c.Axis().Direction()
            out.append((c.Radius(), np.array([p.X(), p.Y(), p.Z()]), np.array([d.X(), d.Y(), d.Z()])))
    return out


@lru_cache(maxsize=None)
def latch_setup() -> dict:
    """What the scenes need to undo the lid's draw latch (joints latch, loop, bolt): the hook, where the loop's cross
    bar sits on the keeper's lip with everything shut. The export has no hook point, so it is read off the loop: the
    axis of its cylinder, parallel to the pins, that lies furthest from the loop's pivot (its cross bar)."""
    j = joints()
    loop = j["loop"]
    shape = solids("machine")["latch_loop"][0]
    a, q0 = loop["axis"], loop["point"]
    best = None
    for r, p, d in _cylinders(shape):
        if abs(abs(d @ a) - 1.0) > 1e-6:
            continue
        v = p - q0
        dist = np.linalg.norm(v - (v @ a) * a)
        if best is None or dist > best[0]:
            best = (dist, p)
    hook = best[1] - ((best[1] - q0) @ a) * a          # on the loop's pivot plane
    # the over-centre: as the lever opens, the pivot-to-hook distance grows to a peak (dead centre), then falls back to
    # its rest length, where the loop hangs slack and can be lifted off ("slack", 37 deg at e80a925)
    vs = np.linspace(0.0, 1.0, 601)
    dist = np.array([np.linalg.norm(hook - (joint_matrix("latch", v) @ np.r_[q0, 1.0])[:3]) for v in vs])
    k = int(np.argmax(dist))
    back = np.flatnonzero((vs > vs[k]) & (dist <= dist[0]))
    slack = float(vs[back[0]]) if len(back) else min(1.0, float(vs[k]) + 0.1)
    return dict(hook=hook, dead_centre=float(vs[k]), draw=float(dist[k] - dist[0]), slack=slack,
                lever_open=float(j["latch"]["deg"]), loop_open=float(loop["deg"]))


def loop_aim(latch_value: float) -> float:
    """The loop joint's value (0..1 of its travel) that keeps its cross bar aimed at the hook while the lever stands at
    `latch_value`, the loop still hooked on (byu-vcl's model.loop_aim_deg(), from the export's joints)."""
    j = joints()
    L = latch_setup()
    ml = joint_matrix("latch", latch_value)
    q0 = j["loop"]["point"]
    q = (ml @ np.r_[q0, 1.0])[:3]
    d_rest = L["hook"] - q0
    d_now = ml[:3, :3].T @ (L["hook"] - q)                 # in the lever's own (shut) frame
    a = j["loop"]["axis"]
    ang = math.degrees(math.atan2(a @ np.cross(d_rest, d_now), d_rest @ d_now))
    return ang / j["loop"]["deg"]


# --------------------------------------------------------------------------------------------- report
def _box(shape):
    b = shape.BoundingBox()
    return np.array([b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax])


def report() -> str:
    """What differs from the old model (model.py with VIZ3D_MODEL=videos), part by part, and what repowder.py did."""
    import os
    os.environ["VIZ3D_MODEL"] = "videos"
    import model as M
    old = {p.name: p for p in M.parts()}
    new = {**solids("machine"), **solids("cup")}
    same, changed = [], []
    for n, p in old.items():
        if n not in new:
            continue
        db = float(np.abs(_box(p.shape) - _box(new[n][0])).max())
        dv = abs(p.shape.Volume() - new[n][0].Volume()) / max(p.shape.Volume(), 1e-9)
        (same if db < 0.05 and dv < 1e-3 else changed).append((n, db, dv))
    lines = [f"byu-vcl {COMMIT[:7]}: {len(new)} parts (machine and cup), Mark A -> this frame: +{shift().tolist()}", "",
             f"Same as the old model ({len(same)}): " + ", ".join(n for n, _, _ in same), "",
             f"Changed ({len(changed)}):"]
    lines += [f"  {n:20s} box moved up to {db:6.1f} mm, volume {100 * dv:6.1f} %" for n, db, dv in changed]
    lines += ["", "Only in the old model: " + ", ".join(n for n in old if n not in new),
              "Only in the refined model: " + ", ".join(n for n in new if n not in old), "",
              "Hoses: " + hose_fix()["note"], f"Latch hook (loop's cross bar): {np.round(latch_setup()['hook'], 2).tolist()}"]
    z = keep_out()
    lines += [f"Stay-out zone: x >= {z['lo'][0]:.2f}, y {z['lo'][1]:g} to {z['hi'][1]:g}, z 0 to {z['hi'][2]:.1f} "
              f"(this frame)"]
    return "\n".join(lines)


if __name__ == "__main__":
    for f in FILES:
        print(f"{f:24s} {fetch(f).stat().st_size / 1e6:6.2f} MB  ({CACHE.relative_to(HERE)})")
    print()
    print(report())
    sys.exit(0)
