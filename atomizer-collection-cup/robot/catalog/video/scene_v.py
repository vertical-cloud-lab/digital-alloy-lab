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
    # the support, turned for layout L2 (the pot slides out to the left, -x): cad_k draws it for an exit toward
    # the operator (-y), with the post and V stop behind the pot at +y
    support = [(n, s.rotate((0, 0, 0), (0, 0, 1), -90.0), c) for n, s, c, _ in CK.support()]
    import parts as PT
    flip = [(r, 2 * K.Z_FA - z) for r, z in CK.cap_profile(K.Z_FA)]
    cap = [("cap for the full pot: a second end cap 4322K224 (face down)", PT.revolve(flip), STEEL),
           ("its clamp (3 in)", CK.clamp3(K.Z_UPPER_JOINT, 180.0), CLAMP_C)]
    return dict(world=world, adapter=adapter, upper_gasket=upper_gasket, pot=pot, support=support, cap=cap)


def meshes():
    """{group: [(name, PolyData, color)]}: world (machine frame), adapter, upper_gasket, pot (the spool, the lower
    gasket and clamp and the end cap, seated), support (turned for layout L2), cap (a cap for the full pot, drawn
    where it sits on the seated pot: provisional, until the cap is designed). The upper clamp is drawn per frame by
    dixon_meshes(). Cached."""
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


def nest_yaw():
    """How far (deg, about z) a pot is turned when the solved carry sets it in the stand: the flange turns from the
    grip (clamp_ur_path.json's first pot frame) to the set-down (its last carry frame), and the pot with it."""
    import ur_reach_r as U
    d = json.loads((CAT / "out" / "clamp_ur_path.json").read_text())["options"]["dixon_L2"]
    R0 = U.fk(np.radians(d["pot"]["q_deg"][0]))[-1][:3, :3]
    R1 = U.fk(np.radians(d["carry"]["q_deg"][-1]))[-1][:3, :3]
    Rr = R1 @ R0.T
    return math.degrees(math.atan2(Rr[1, 0], Rr[0, 0]))


def stand_meshes(c):
    """A plate with two nests for the catalog pot, on a post to the floor. Drawn for the video (the stand for this pot
    isn't designed): the twist-collar cell's stand (params_r.POT_STAND, 170 mm pitch, its plate at nest_z), each nest
    a low ring round the lower clamp's band, open where the clamp's hinge lug comes down to the band's bottom (its
    0 deg, turned by nest_yaw(), as every pot in the stand is)."""
    import pyvista as pv
    cx, cy = c["stand_center"]
    zt = c["nest_z"]
    w, dd, t = R.POT_STAND["plate"]
    a = c["stand_deg"]
    plate = pv.Box((-w / 2, w / 2, -dd / 2, dd / 2, zt - t, zt)).rotate_z(a - 90.0, point=(0, 0, 0))
    plate = plate.translate((cx, cy, 0.0))
    out = [plate]
    yaw = math.radians(nest_yaw())
    for key, (x, y, _z) in stand_nests(c).items():
        ring = band_arc(58.5, 66.0, yaw + math.radians(22.0), yaw + math.radians(338.0), zt, zt + 3.0)
        out.append(ring.translate((x, y, 0.0), inplace=False))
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


# ----------------------------------------------------------------------------------- the upper clamp (Dixon)
def band_arc(r0, r1, a0, a1, z0, z1, n=None):
    """A band segment (mm): radii r0-r1, angles a0 to a1 (rad), heights z0-z1."""
    import pyvista as pv
    n = n or max(6, int(abs(a1 - a0) / math.radians(4.0)) + 1)
    R_, TH, Z = np.meshgrid([r0, r1], np.linspace(a0, a1, n), [z0, z1], indexing="ij")
    return pv.StructuredGrid(R_ * np.cos(TH), R_ * np.sin(TH), Z).extract_surface(algorithm="dataset_surface").triangulate()


def _plan_box(p, ang, lx, ly, z0, z1):
    """A box lx x ly (mm) in plan, centered on p, turned ang (rad) about z, from z0 to z1."""
    import pyvista as pv
    b = pv.Box((-lx / 2, lx / 2, -ly / 2, ly / 2, z0, z1)).rotate_z(math.degrees(ang), inplace=False)
    return b.translate((p[0], p[1], 0.0), inplace=False)


def _bar(p0, p1, wdt, z0, z1):
    d = np.asarray(p1, float) - np.asarray(p0, float)
    L = float(np.hypot(*d))
    return _plan_box((np.asarray(p0) + np.asarray(p1)) / 2, math.atan2(d[1], d[0]), L, wdt, z0, z1)


def dixon_setup():
    import clamp_ur as CU
    return CU, CU.CLAMPS["dixon"], CU.LAYOUTS["L2"]


def dixon_meshes(state):
    """The Dixon 13MHLA300 toggle clamp on the upper joint in layout L2 (hinge at the back, latch at the front), drawn
    from robot/catalog/clamp_ur.py's own model of it (clamp_points: its estimated sizes, the lever's pivot and tip,
    the unhook and the free half's swing about the hinge) for state = (lever deg, unhook mm, swing deg).
    Returns {"fixed": PolyData (the half held by the bracket, its hinge knuckle and the latch's hook), "free": the
    free half with its knuckle and the lever's pivot block, "lever": the lever, "link": the latch's link}."""
    import pyvista as pv
    CU, c, lay = dixon_setup()
    ld, uh, sw = (float(v) for v in state)
    k = CU.clamp_points(c, lay, ld, uh, sw)
    th = math.radians(lay["hinge_deg"])
    latch, sgn = th + math.pi, lay["swing_sign"]
    zc, w = c["z"], c["w"]
    z0, z1 = zc - w / 2, zc + w / 2
    gap = math.radians(2.5)                            # the split, where the latch's link bridges the two ends
    hinge = k["hinge"]
    # the fixed half: from the split round to the hinge, the other way from the free half
    fixed = [band_arc(c["r_in"], c["r_out"], latch - sgn * gap, latch - sgn * math.pi, z0, z1)]
    a_hook = latch - sgn * math.radians(8.0)
    hook_p = (c["r_out"] + 4.0) * np.array([math.cos(a_hook), math.sin(a_hook)])
    fixed.append(_plan_box(hook_p, a_hook, 10.0, 9.0, zc - 7, zc + 7))
    knuckle = hinge - 5.0 * np.array([math.cos(th), math.sin(th)])     # the hinge's knuckles, one per half
    fixed.append(_plan_box(knuckle, th, 14.0, 12.0, z0, zc - 0.5))
    fixed.append(pv.Cylinder(center=(hinge[0], hinge[1], zc), direction=(0, 0, 1), radius=4.0, height=w + 6.0,
                             resolution=20))
    # the free half, its knuckle and the lever's pivot block, then swung about the hinge
    free = [band_arc(c["r_in"], c["r_out"], latch + sgn * gap, latch + sgn * math.pi, z0, z1)]
    free.append(_plan_box(knuckle, th, 14.0, 12.0, zc + 0.5, z1))
    a_piv = latch + sgn * math.radians(8.0)
    piv0 = (c["r_out"] + 4.0) * np.array([math.cos(a_piv), math.sin(a_piv)])
    free.append(_plan_box(piv0, a_piv, 10.0 + uh, 9.0, zc - 8, zc + 8).translate(
        (*(uh / 2 * np.array([math.cos(a_piv), math.sin(a_piv)])), 0.0), inplace=False))
    Tsw = Tr(hinge[0], hinge[1], 0.0) @ Rz(sgn * sw) @ Tr(-hinge[0], -hinge[1], 0.0)
    free = pv.merge(free).transform(Tsw, inplace=False)
    # the lever: a flat bar from its pivot to its tip (where the fingers hold it)
    lever = _bar(k["piv"], k["tip"] + 4.0 * k["lev_dir"], 8.0, zc - 7, zc + 7)
    lever = pv.merge([lever, pv.Cylinder(center=(k["piv"][0], k["piv"][1], zc), direction=(0, 0, 1), radius=5.0,
                                         height=18.0, resolution=16)])
    # the latch's link: from the lever, just behind its pivot, to the hook on the fixed half while it is hooked;
    # unhooked, it comes away with the lever and swings with the free half
    near = k["piv"] - c["link_e"] * k["lev_dir"]
    far = hook_p + uh * np.array([math.cos(a_piv), math.sin(a_piv)])
    if sw:
        far = hinge + CU.rot2(far - hinge, sgn * sw)
    link = _bar(near, far, 4.0, zc - 3, zc + 3)
    return dict(fixed=pv.merge(fixed), free=free, lever=lever, link=link)


def bracket_mesh():
    """The bracket that holds the clamp's fixed half (clamp_ur.md: without it the opened clamp falls): a tab from the
    support's post up to the fixed half's outside. Not designed yet; drawn so it's clear where it would go."""
    CU, c, lay = dixon_setup()
    zt = K.Z_LOWEST - K.DROP + 70.0                   # the post's top (cad_k.support)
    return _plan_box((c["r_out"] + 5.0, 0.0), 0.0, 10.0, 18.0, zt, c["z"] + 8.0)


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
