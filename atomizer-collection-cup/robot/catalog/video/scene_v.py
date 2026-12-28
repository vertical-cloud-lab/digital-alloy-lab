"""The 3-D scene for the catalog cup's video: the machine round the cone, the all-catalog cup on it, the support
under the pot, the UR10e on its pedestal at the chosen base, and the pot stand.

Everything is taken from the folder's own models, nothing is re-derived here:
- the machine near the cone: robot/cad_r.py's machine() (the cone with its measured KF flange and side port, the KF
  joint, the estimated water couplings, the base rails, the cabinet and the chamber);
- the cup and the support: robot/catalog/cad_k.py (the P109688 adapter, the gaskets, the 3 in clamps, the spool, the
  end cap, the support plate, slide top and V stop), sizes from params_k.py;
- the arm: robot/ur_reach_r.py's kinematics and link capsules on the base robot/fixed_base_r.py picked
  (params_r.PEDESTAL: 450 mm left of the cone's axis, 1.05 m in front, its base 400 mm above the floor);
- the pedestal and the stand's place: robot/out/ur_path.json (the fixed cell's).

The CAD is tessellated once and cached in /tmp/catalog_video_cache (delete it after the CAD changes).
Units are mm in the machine frame (z = 0 at the KF joint's mid-plane, the floor at params.Z_FLOOR, x to the
operator's right, y away from the operator), as in the rest of the folder.
"""

import json
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CAT = HERE.parent
ROBOT = CAT.parent
ROOT = ROBOT.parent
for p_ in (ROOT, ROOT / "cad", ROBOT, CAT):
    if str(p_) not in sys.path:
        sys.path.insert(0, str(p_))
import params as P  # noqa: E402
import params_k as K  # noqa: E402
import params_r as R  # noqa: E402

CACHE = Path("/tmp/catalog_video_cache")
ZF = P.Z_FLOOR

# colors
STEEL = (0.76, 0.78, 0.82)
STEEL_DK = (0.52, 0.54, 0.58)
CLAMP_C = (0.80, 0.82, 0.86)
FKM_C = (0.10, 0.10, 0.10)
PTFE_C = (0.96, 0.96, 0.93)
ALU = (0.72, 0.75, 0.80)
UHMW = (0.93, 0.93, 0.86)
GRAY = (0.42, 0.43, 0.46)
UR_LINK = (0.86, 0.87, 0.89)
UR_JOINT = (0.33, 0.45, 0.62)
GRIP_C = (0.22, 0.23, 0.25)
HIGHLIGHT = (0.95, 0.55, 0.10)


# --------------------------------------------------------------------------------------------- transforms
def Tr(x, y, z):
    T = np.eye(4)
    T[:3, 3] = (x, y, z)
    return T


def Rz(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    T = np.eye(4)
    T[:2, :2] = [[c, -s], [s, c]]
    return T


def Rx(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    T = np.eye(4)
    T[1:3, 1:3] = [[c, -s], [s, c]]
    return T


# ---------------------------------------------------------------------------------------------- meshes
def tess(shape, tol=0.12, ang=0.35):
    import pyvista as pv
    v, t = shape.tessellate(tol, ang)
    pts = np.array([(q.x, q.y, q.z) for q in v], float)
    faces = np.hstack([np.full((len(t), 1), 3), np.array(t, int)]).ravel()
    return pv.PolyData(pts, faces).compute_normals(split_vertices=True, feature_angle=35.0, auto_orient_normals=False)


def _shapes():
    """{group: [(name, cadquery shape, color)]}, each group in its own frame (see meshes())."""
    import cad_k as CK
    import cad_r as CR
    world = [(n, s, c) for n, s, c, _ in CR.machine() if not n.startswith("concrete")]
    cup = CK.cup_parts()
    adapter = [(n, s, c) for n, s, c, _ in cup if n.startswith("P109688")]
    upper_gasket = [(n, s, c) for n, s, c, _ in cup if n.startswith("upper gasket")]
    pot = [(n, s, c) for n, s, c, _ in CK.pot_parts()]
    support = [(n, s, c) for n, s, c, _ in CK.support()]
    import parts as PT
    flip = [(r, 2 * K.Z_FA - z) for r, z in CK.cap_profile(K.Z_FA)]
    cap = [("cap for the full pot: a second end cap 4322K224 (face down)", PT.revolve(flip), STEEL),
           ("its clamp (3 in)", CK.clamp3(K.Z_UPPER_JOINT, 180.0), CLAMP_C)]
    clamps = {}
    for deg in OPEN_STEPS:
        clamps[f"upper_clamp_{deg:03d}"] = [("upper clamp (3 in)", CK.clamp3(K.Z_UPPER_JOINT, 180.0, open_deg=deg),
                                             CLAMP_C)]
    return dict(world=world, adapter=adapter, upper_gasket=upper_gasket, pot=pot, support=support, cap=cap, **clamps)


OPEN_STEPS = (0, 15, 30, 45, 60, 75, 90, 105, 120)


def meshes():
    """{group: [(name, PolyData, color)]}: world (machine frame), adapter, upper_gasket, pot (the spool, the lower
    gasket and clamp and the end cap, seated), support, cap (a cap for the full pot, drawn where it sits on the seated
    pot: provisional, until the cap is designed), upper_clamp_<deg> (the upper clamp seated, its second half swung open
    by <deg>). Cached."""
    import pyvista as pv
    idx = CACHE / "index.json"
    if idx.exists():
        d = json.loads(idx.read_text())
        return {g: [(n, pv.read(str(CACHE / fn)), tuple(c)) for n, fn, c in items] for g, items in d.items()}
    t0 = time.time()
    CACHE.mkdir(parents=True, exist_ok=True)
    out, d = {}, {}
    for g, items in _shapes().items():
        out[g], d[g] = [], []
        for k, (n, s, c) in enumerate(items):
            m = tess(s)
            fn = f"{g}_{k}.vtp"
            m.save(str(CACHE / fn))
            out[g].append((n, m, tuple(c)))
            d[g].append((n, fn, list(c)))
    idx.write_text(json.dumps(d))
    print(f"tessellated ({time.time() - t0:.0f} s)", flush=True)
    return out


# ------------------------------------------------------------------------------------------- the cell
def cell():
    """The fixed cell's layout (mm): the arm's base and the pot stand, from robot/out/ur_path.json (the base
    fixed_base_r.py picked; the stand 750 mm further left, its nests' floor 150 mm under the base's top)."""
    d = json.loads((ROBOT / "out" / "ur_path.json").read_text())
    return dict(base=list(d["base_mm"]), base_T=np.array(d["base_T"]), stand_center=list(d["stand_center"]),
                stand_deg=d["stand_deg"], nest_z=d["nest_z"], pitch=R.POT_STAND["pitch"])


def pedestal_meshes(c):
    import pyvista as pv
    bx, by, bz = c["base"]
    return [pv.Box((bx - 225, bx + 225, by - 225, by + 225, ZF, ZF + 20)),
            pv.Box((bx - 100, bx + 100, by - 100, by + 100, ZF + 20, bz - 20)),
            pv.Box((bx - 120, bx + 120, by - 120, by + 120, bz - 20, bz))]


def stand_nests(c):
    """The two nests' centers (x, y) and the height (z) of the pot's frame when it stands in one: the pot rests on its
    lower clamp's band (its lowest point) on the nest's floor."""
    cx, cy = c["stand_center"]
    a = math.radians(c["stand_deg"])
    t = np.array([-math.sin(a), math.cos(a)]) * c["pitch"] / 2
    z = c["nest_z"] - K.Z_LOWEST
    return dict(full=(cx + t[0], cy + t[1], z), clean=(cx - t[0], cy - t[1], z))


def stand_meshes(c):
    """A plate with two ring nests for the catalog pot, on a post to the floor. Drawn for the video: the twist-collar
    cell's stand (params_r.POT_STAND, 170 mm pitch, its plate at nest_z) with rings sized for the 3 in clamp's band."""
    import pyvista as pv
    cx, cy = c["stand_center"]
    zt = c["nest_z"]
    w, dd, t = R.POT_STAND["plate"]
    a = c["stand_deg"]
    plate = pv.Box((-w / 2, w / 2, -dd / 2, dd / 2, zt - t, zt)).rotate_z(a - 90.0, point=(0, 0, 0))
    plate = plate.translate((cx, cy, 0.0))
    out = [plate]
    for key, (x, y, _z) in stand_nests(c).items():
        # a low locating ring round the lower clamp's band (Ø112): 3 mm tall, under the clamp's lug and hinge
        ring = pv.CylinderStructured(center=(x, y, zt + 1.5), direction=(0, 0, 1), radius=[58.5, 66.0], height=3.0,
                                     theta_resolution=72, z_resolution=2).extract_surface().triangulate()
        out.append(ring)
    out.append(pv.Box((cx - 30, cx + 30, cy - 30, cy + 30, ZF, zt - t)))
    return out


def room_meshes():
    """The rest of the atomizer round the cone, ghosted for orientation: params_r.ROOM's estimates (from DAL PR 189's and
    byu-vcl PR 318's whole-machine models), the chamber, the furnace and its lid, the door's ultrasonic stack, the
    touchscreen, the cabinet, and the schematic heat exchanger and vacuum pump. [(name, PolyData, color, opacity)]"""
    import pyvista as pv
    rm = R.ROOM
    out = []
    (x0, y0, z0), (x1, y1, z1) = rm["chamber"]
    out.append(("chamber (estimated)", pv.Box((x0, x1 - 120, y0, y1, z0, z1)), (0.70, 0.72, 0.76), 0.16))
    out.append(("chamber's round end", pv.Cylinder(center=(x1 - 120, 0, (z0 + z1) / 2), direction=(0, 0, 1),
                                                   radius=(y1 - y0) / 2, height=z1 - z0, resolution=48),
                (0.70, 0.72, 0.76), 0.16))
    fu = rm["furnace"]
    out.append(("furnace", pv.Cylinder(center=(fu["c"][0], fu["c"][1], sum(fu["z"]) / 2), direction=(0, 0, 1),
                                       radius=fu["r"], height=fu["z"][1] - fu["z"][0], resolution=48),
                (0.80, 0.78, 0.72), 0.18))
    out.append(("furnace lid", pv.Cylinder(center=(fu["c"][0], fu["c"][1], (fu["z"][1] + fu["lid_top"]) / 2),
                                           direction=(0, 0, 1), radius=fu["r"] * 0.9,
                                           height=fu["lid_top"] - fu["z"][1], resolution=48), (0.80, 0.78, 0.72), 0.18))
    (x0, y0, z0), (x1, y1, z1) = rm["stack"]
    out.append(("door and ultrasonic stack", pv.Box((x0, x1, y0, y1, z0, z1)), (0.62, 0.55, 0.75), 0.18))
    (x0, y0, z0), (x1, y1, z1) = rm["cabinet"]
    out.append(("blue cabinet", pv.Box((x0, x1, y0, y1, z0, z1)), (0.45, 0.60, 0.82), 0.10))
    h = rm["hmi"]
    hmi = pv.Box((-h["w"] / 2, h["w"] / 2, -15, 15, -h["h"] / 2, h["h"] / 2)).rotate_z(h["turn_deg"], inplace=False)
    out.append(("touchscreen", hmi.translate(h["c"], inplace=False), (0.20, 0.35, 0.55), 0.35))
    for k in ("heat_exchanger", "vacuum_pump"):
        (x0, y0, z0), (x1, y1, z1) = rm[k]
        out.append((k.replace("_", " ") + " (schematic)", pv.Box((x0, x1, y0, y1, z0, z1)), (0.82, 0.82, 0.82), 0.10))
    return out


# ------------------------------------------------------------------------------------------------ the arm
def arm_mesh(q):
    """(links, joints) PolyData for joint angles q (rad), on ur_reach_r's link capsules (mm)."""
    import pyvista as pv
    import ur_reach_r as U
    segs, _ = U.link_segments(q)
    links, joints = [], []
    for name, (p0, p1, r) in segs.items():
        p0, p1 = np.asarray(p0) * 1000.0, np.asarray(p1) * 1000.0
        L = float(np.linalg.norm(p1 - p0))
        if L < 1e-3:
            continue
        cyl = pv.Cylinder(center=(p0 + p1) / 2, direction=(p1 - p0) / L, radius=r * 1000.0, height=L, resolution=36)
        (links if name in ("upper arm", "forearm") else joints).append(cyl)
        joints.append(pv.Sphere(radius=r * 1000.0 * 0.98, center=p1, theta_resolution=24, phi_resolution=16))
    return pv.merge(links), pv.merge(joints)


def flange_T(q):
    """The UR flange's frame (mm) for joint angles q."""
    import ur_reach_r as U
    T = U.fk(q)[-1].copy()
    T[:3, 3] *= 1000.0
    return T


def gripper_mesh(Tf, gap):
    """The Robotiq 2F-85 with its coupling and a tool changer on the UR flange, as robot/cad_r.py's envelope (GRIP),
    on the flange frame Tf (mm; z along the approach, x the closing direction): the flange plate 0-8 mm, the changer
    8-38, the coupling 38-51.5, the body 51.5-136.5 (150 x 40), the fingers 136.5-202.5, gap mm apart between the pads.
    Returns (body, fingers) PolyData in the machine frame."""
    import pyvista as pv
    body = [pv.Cylinder(center=(0, 0, 4.0), direction=(0, 0, 1), radius=31.5, height=8.0, resolution=36),
            pv.Cylinder(center=(0, 0, 23.0), direction=(0, 0, 1), radius=35.0, height=30.0, resolution=36),
            pv.Cylinder(center=(0, 0, 44.75), direction=(0, 0, 1), radius=37.5, height=13.5, resolution=36),
            pv.Box((-75, 75, -20, 20, 51.5, 136.5))]
    fingers = []
    for s_ in (-1, 1):
        x0, x1 = s_ * (gap / 2 + 2.0), s_ * (gap / 2 + 18.0)
        fingers.append(pv.Box((min(x0, x1), max(x0, x1), -11, 11, 136.5, 202.5)))
    b = pv.merge(body).transform(Tf, inplace=False)
    f = pv.merge(fingers).transform(Tf, inplace=False)
    return b, f


if __name__ == "__main__":
    M = meshes()
    for g, items in M.items():
        print(g, [(n, m.n_cells) for n, m, c in items])
    print(cell())
