"""Pictures and the animation of the twist-collar cup. Needs a display, so on a headless machine:

    python robot/render_r.py section                      # out/img/joint_section.png (2D, no display needed)
    xvfb-run -a python robot/render_r.py stills           # out/img/cutaway.png, exploded.png, gripper.png
    xvfb-run -a python robot/render_r.py anim             # out/img/ur10e_cycle.mp4 / .gif, path_grid.png

The parts are cad_r.py's (tessellated once, cached in /tmp/render_r_cache). The arm is drawn as cylinders on
UR's DH frames (ur_reach_r.link_segments, the same ones its clearance check uses), driven by out/ur_path.json; the
frames between its 89 poses are interpolated in Cartesian space and solved by IK, so the tool stays on the pot.
The pot (steel) and its collar (bronze) are always drawn solid; the machine, the cart and the gripper's body are
ghosted so they never hide it.
"""

import json
import math
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for p_ in (ROOT, ROOT / "cad", HERE):
    sys.path.insert(0, str(p_))
import params as P  # noqa: E402
import params_r as R  # noqa: E402

IMG = HERE / "out" / "img"
CACHE = Path("/tmp/render_r_cache")
STEEL = (0.74, 0.77, 0.82)
BRONZE = (0.86, 0.60, 0.28)
FKM = (0.12, 0.12, 0.12)
ALU = (0.70, 0.74, 0.80)
DARK = (0.28, 0.29, 0.31)
UR_LINK = (0.86, 0.87, 0.89)
UR_JOINT = (0.47, 0.60, 0.78)


# --------------------------------------------------------------------------------------------- 2D section
def section():
    """Half section of the seated joint through a pin, with the parts' names and the sizes that matter."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Ellipse, Polygon as MPoly
    import cad_r as C
    sys.path.insert(0, str(ROOT / "cad"))
    import parts as PT
    a, p, c = R.AD, R.POT, R.COL
    fig, ax = plt.subplots(figsize=(8.6, 9.6))

    def poly(pts, fc, ec="k", lw=0.6, z=2, mirror=True, alpha=1.0):
        for s in ((1, -1) if mirror else (1,)):
            ax.add_patch(MPoly([(s * x, y) for x, y in pts], closed=True, fc=fc, ec=ec, lw=lw, zorder=z, alpha=alpha))
    kf = P.JOINT
    g = kf.ring_thk / 2
    cone = PT.kf_flange_profile(P.CONE_KF, +g, down=False, tube_len=P.CONE_OUTLET_LEN, recess=False)
    poly(cone, (0.80, 0.80, 0.80))
    poly([(kf.ring_id / 2, -g), (kf.ring_od / 2, -g), (kf.ring_od / 2, g), (kf.ring_id / 2, g)], (0.65, 0.65, 0.68))
    poly([(kf.ring_od / 2, -g), (kf.ring_od / 2 + 4.9, -g), (kf.ring_od / 2 + 4.9, g), (kf.ring_od / 2, g)], FKM)
    ad, zz = C.adapter_profile()
    poly(ad, STEEL)
    pp = C.pot_profile()
    poly(pp, (0.62, 0.66, 0.73))
    poly(C.collar_profile(), BRONZE)
    zt, zb = a["z_groove_top"], a["z_groove_top"] - a["groove_w"]
    ax.add_patch(MPoly([(a["sock_d"] / 2, zb), (a["groove_root_d"] / 2, zb), (a["groove_root_d"] / 2, zt),
                        (a["sock_d"] / 2, zt)], closed=True, fc="white", ec="k", lw=0.5, zorder=3))
    ax.add_patch(MPoly([(-a["sock_d"] / 2, zb), (-a["groove_root_d"] / 2, zb), (-a["groove_root_d"] / 2, zt),
                        (-a["sock_d"] / 2, zt)], closed=True, fc="white", ec="k", lw=0.5, zorder=3))
    for s in (1, -1):
        ax.add_patch(Ellipse((s * (a["sock_d"] + a["groove_root_d"]) / 4, (zt + zb) / 2),
                             a["groove_root_d"] / 2 - a["sock_d"] / 2, a["oring_cs"] * 1.16, fc=FKM, ec="k", lw=0.4,
                             zorder=4))
    # the pin, in the section through it (right side); the slot it runs in is cut through the collar's wall
    pr0, pr1 = a["pin_r_tip"] - 2 * a["pin_depth"], a["pin_r_tip"]
    ax.add_patch(MPoly([(pr0, a["z_pin"] - 3), (pr1, a["z_pin"] - 3), (pr1, a["z_pin"] + 3), (pr0, a["z_pin"] + 3)],
                       closed=True, fc=(0.35, 0.35, 0.38), ec="k", lw=0.5, zorder=5))
    ax.add_patch(MPoly([(c["wall_id"] / 2, a["z_pin"] - 3.2 - c["pocket_extra"] / 2),
                        (c["wall_od"] / 2, a["z_pin"] - 3.2 - c["pocket_extra"] / 2),
                        (c["wall_od"] / 2, a["z_pin"] + 3.2), (c["wall_id"] / 2, a["z_pin"] + 3.2)],
                       closed=True, fc="white", ec="k", lw=0.4, ls="--", zorder=4))
    # retaining ring
    gt = c["z_bot"] - p["circlip"]["play"]
    for s in (1, -1):
        ax.add_patch(MPoly([(s * p["circlip"]["groove_d"] / 2, gt - p["circlip"]["s"]),
                            (s * p["circlip"]["od"] / 2, gt - p["circlip"]["s"]), (s * p["circlip"]["od"] / 2, gt),
                            (s * p["circlip"]["groove_d"] / 2, gt)], closed=True, fc=(0.3, 0.3, 0.32), ec="k", lw=0.4,
                           zorder=5))
    # fingertip ledge (left side, dashed: the robot's)
    f = R.FINGERTIP
    xi = f["closed_gap"] / 2 + f["ledge_dr"]
    ax.add_patch(MPoly([(-xi, f["z_pad_top"]), (-(f["closed_gap"] / 2 + f["arm_t"]), f["z_pad_top"]),
                        (-(f["closed_gap"] / 2 + f["arm_t"]), c["z_bot"] - f["z_ledge_gap"]),
                        (-xi, c["z_bot"] - f["z_ledge_gap"])], closed=True, fc=(0.7, 0.85, 0.95), ec="C0", lw=0.8,
                       ls="--", zorder=1, alpha=0.8))
    ax.add_patch(MPoly([(-f["closed_gap"] / 2, f["z_bot"]), (-(f["closed_gap"] / 2 + f["arm_t"]), f["z_bot"]),
                        (-(f["closed_gap"] / 2 + f["arm_t"]), f["z_pad_top"]), (-f["closed_gap"] / 2, f["z_pad_top"])],
                       closed=True, fc=(0.7, 0.85, 0.95), ec="C0", lw=0.8, ls="--", zorder=1, alpha=0.8))
    ax.axvline(0, color="0.4", lw=0.6, ls="-.")
    notes = [
        ((24, 8), (70, 18), "cone's KF-50 flange (machine)"),
        ((32, 0), (70, 8), "KF centering ring + FKM O-ring (B′'s joint, unchanged)"),
        ((30, -18), (70, -4), "adapter, 316L (B′'s KF end and neck)"),
        ((37.5, -42.5), (70, -18), "1.0 mm seat gap, shadowed by the 71.9 bore above"),
        ((41.8, -49.6), (70, -30), "AS568-235 FKM in a female gland, 80.0 H8 socket"),
        ((38.6, -52), (70, -41), "spigot 80.0 f7, 1.0 x 20° nose; 7 mm through the O-ring"),
        ((54, -53), (70, -52), "3 x Ø6 pins in the adapter's band (one shown)"),
        ((55, -66), (70, -64), "twist collar, C95400 (45° to lock)"),
        ((43, -79), (70, -80), "spiral retaining ring (82 mm shaft)"),
        ((38.1, -150), (70, -150), "B′'s 3 in tube, end cap, puck and liner"),
        ((-55, -92), (-118, -100), "fingertip ledge and pad\n(robot, dashed)"),
    ]
    for (x0, y0), (x1, y1), t in notes:
        ax.annotate(t, (x0, y0), (x1, y1), fontsize=8, va="center",
                    arrowprops=dict(arrowstyle="-", lw=0.5, color="0.3"))
    ax.annotate("", (-p["tube_od"] / 2, -130), (p["tube_od"] / 2, -130), arrowprops=dict(arrowstyle="<->", lw=0.6))
    ax.text(0, -127, "Ø76.2", ha="center", fontsize=7)
    ax.annotate("", (-c["wall_od"] / 2, -36), (c["wall_od"] / 2, -36), arrowprops=dict(arrowstyle="<->", lw=0.6))
    ax.text(0, -34, "collar Ø111", ha="center", fontsize=7)
    ax.annotate("", (-70, -2), (-70, P.Z_FLOOR), arrowprops=dict(arrowstyle="<->", lw=0.6))
    ax.text(-72, -120, "240 KF face to floor", rotation=90, ha="right", va="center", fontsize=7)
    ax.annotate("", (-60, p["z_bot"]), (-60, P.Z_FLOOR), arrowprops=dict(arrowstyle="<->", lw=0.6))
    ax.text(-58, (p["z_bot"] + P.Z_FLOOR) / 2, "26", fontsize=7, va="center")
    ax.axhline(P.Z_FLOOR, color="0.3", lw=1.2)
    ax.text(-100, P.Z_FLOOR + 2, "floor", fontsize=7)
    ax.set_xlim(-125, 160)
    ax.set_ylim(P.Z_FLOOR - 6, 30)
    ax.set_aspect("equal")
    ax.set_xlabel("r (mm)")
    ax.set_ylabel("z (mm), 0 = KF joint mid-plane")
    ax.set_title("Twist-collar cup, seated and locked: section through a pin", fontsize=10)
    IMG.mkdir(parents=True, exist_ok=True)
    fig.savefig(IMG / "joint_section.png", dpi=130, bbox_inches="tight")
    # zoom on the joint
    ax.set_xlim(-10, 135)
    ax.set_ylim(-100, 25)
    for t in ax.texts[:]:
        if t.get_text() in ("Ø76.2", "26", "floor", "240 KF face to floor"):
            t.set_visible(False)
    fig.set_size_inches(9.5, 7.4)
    fig.savefig(IMG / "joint_section_zoom.png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    print("wrote", IMG / "joint_section.png")


# ---------------------------------------------------------------------------------------------- meshes
def tess(shape, tol=0.08, ang=0.3):
    import pyvista as pv
    v, t = shape.tessellate(tol, ang)
    pts = np.array([(q.x, q.y, q.z) for q in v], float)
    faces = np.hstack([np.full((len(t), 1), 3), np.array(t, int)]).ravel()
    return pv.PolyData(pts, faces).compute_normals(split_vertices=True, feature_angle=35.0, auto_orient_normals=False)


def meshes():
    """{group: [(name, mesh, color)]} in each group's own frame: world, cup (adapter), pot, collar, tool, lid, fork."""
    import pyvista as pv
    idx = CACHE / "index.json"
    if idx.exists():
        d = json.loads(idx.read_text())
        return {g: [(n, pv.read(str(CACHE / fn)), tuple(c)) for n, fn, c in items] for g, items in d.items()}
    import cad_r as C
    t0 = time.time()
    CACHE.mkdir(parents=True, exist_ok=True)
    groups = {"world": [(n, s, c) for n, s, c, _ in C.machine() if not n.startswith("concrete")],
              "cup": [(n, s, c) for n, s, c, _ in C.static_cup()],
              "pot": [(n, s, c) for n, s, c, _ in C.pot_items()],
              "collar": [("twist collar", C.cached("collar", C.collar_home), BRONZE)],
              "tool": ([(f"fingertip {i}", s, ALU) for i, s in enumerate(C.fingertips(79.0))] +
                       [(f"gripper {i}", s, DARK) for i, s in enumerate(C.gripper_body(79.0))]),
              "lid": [(n, s, c) for n, s, c, _ in C.static_lid()[:C.N_LID]],
              "fork": [(f"fork plate {i}", s, (0.36, 0.37, 0.40)) for i, s in enumerate(C.lid_fork())]}
    out, d = {}, {}
    for g, items in groups.items():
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


# ------------------------------------------------------------------------------------------- transforms
def Tr(x, y, z):
    T = np.eye(4)
    T[:3, 3] = (x, y, z)
    return T


def Rz(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    T = np.eye(4)
    T[:2, :2] = [[c, -s], [s, c]]
    return T


def poses(fr):
    """Machine-frame transforms (mm) of the pot, the collar, the tool and its two fingers for one path frame."""
    x, y, z = fr["pot"]
    Tp = Tr(x, y, z) @ Rz(fr["psi"])
    t = fr["tool"]
    Tt = Tp @ Rz(t["yaw"]) @ Tr(0, t["dyl"], t["dzt"])
    dx = (t["gap"] - R.FINGERTIP["closed_gap"]) / 2
    return dict(pot=Tp, collar=Tp @ Rz(fr["twist"]), tool=Tt, finger_m=Tt @ Tr(-dx, 0, 0), finger_p=Tt @ Tr(dx, 0, 0))


def lerp_frame(a, b, s):
    out = dict(seg=a["seg"] if s < 0.5 else b["seg"], lid=b["lid"])
    for k in ("psi", "twist"):
        out[k] = a[k] + (b[k] - a[k]) * s
    out["pot"] = [u + (v - u) * s for u, v in zip(a["pot"], b["pot"])]
    out["tool"] = {k: a["tool"][k] + (b["tool"][k] - a["tool"][k]) * s for k in a["tool"]}
    return out


def arm_mesh(q):
    """Two PolyData (links, joint housings) for joint angles q (rad), in mm."""
    import pyvista as pv
    import ur_reach_r as U
    segs, _ = U.link_segments(q)
    links, joints = [], []
    for name, (p0, p1, r) in segs.items():
        p0, p1 = np.asarray(p0) * 1000.0, np.asarray(p1) * 1000.0
        L = float(np.linalg.norm(p1 - p0))
        if L < 1e-3:
            continue
        cyl = pv.Cylinder(center=(p0 + p1) / 2, direction=(p1 - p0) / L, radius=r * 1000.0, height=L, resolution=40)
        (links if name in ("upper arm", "forearm") else joints).append(cyl)
        joints.append(pv.Sphere(radius=r * 1000.0 * 0.98, center=p1, theta_resolution=24, phi_resolution=16))
    return pv.merge(links), pv.merge(joints)


# ------------------------------------------------------------------------------------------------ scene
GHOST = {"world": 0.22, "cup": 0.45, "fork": 0.55, "lid": 0.6, "gripper": 0.35, "fingertip": 0.75}


def add_scene(pl, M, ghost=True, cart=True):
    """Static meshes and the moving actors (returned) in the current renderer."""
    import pyvista as pv
    act = {"pot": [], "collar": [], "tool": [], "finger_m": [], "finger_p": [], "lid": []}
    for n, m, c in M["world"]:
        op = 1.0
        if ghost:
            op = 0.10 if n.startswith(("chamber", "blue cabinet")) else (0.3 if n.startswith("base rail") else 0.35)
        pl.add_mesh(m, color=c, opacity=op, smooth_shading=True)
    for n, m, c in M["cup"]:
        pl.add_mesh(m, color=c, opacity=GHOST["cup"] if ghost else 1.0, smooth_shading=True)
    for n, m, c in M["pot"]:
        if n.startswith(("catch puck", "liner")):
            continue
        act["pot"].append(pl.add_mesh(m, color=STEEL if n.startswith("pot") else c, smooth_shading=True,
                                      specular=0.4))
    for n, m, c in M["collar"]:
        act["collar"].append(pl.add_mesh(m, color=BRONZE, smooth_shading=True, specular=0.5))
    for i, (n, m, c) in enumerate(M["tool"]):
        if n.startswith("fingertip"):
            key = "finger_m" if i == 0 else "finger_p"
            act[key].append(pl.add_mesh(m, color=ALU, opacity=GHOST["fingertip"], smooth_shading=True))
        else:
            k = int(n.split()[-1])
            key = {0: "finger_m", 1: "finger_p"}.get(k, "tool")
            act[key].append(pl.add_mesh(m, color=DARK, opacity=GHOST["gripper"], smooth_shading=True))
    T_fork = Tr(*R.CART["fork"])
    for n, m, c in M["lid"]:
        a_ = pl.add_mesh(m, color=ALU if n.startswith("lid (") else c, opacity=GHOST["lid"], smooth_shading=True)
        a_.user_matrix = T_fork
        act["lid"].append(a_)
    for n, m, c in M["fork"]:
        pl.add_mesh(m.transform(T_fork, inplace=False), color=c, opacity=GHOST["fork"], smooth_shading=True)
    if cart:
        cz, zf = R.CART, P.Z_FLOOR
        x0, x1 = cz["x"]
        yf, dp = cz["y_front"], cz["depth"]
        pl.add_mesh(pv.Box((x0, x1, yf - dp, yf, zf, zf + 350.0)), color=(0.25, 0.26, 0.28), opacity=0.35)
        pl.add_mesh(pv.Box((x0 + 20, x1 - 20, yf - dp + 20, yf - 20, zf + 350.0, cz["top_z"])), color=(0.82, 0.82, 0.80),
                    opacity=0.3)
        fx, fy, fz = cz["fork"]
        pl.add_mesh(pv.Box((fx - 20, fx + 20, fy + 75, fy + 95, cz["top_z"], fz - 34)), color=(0.36, 0.37, 0.40),
                    opacity=0.5)
        bx, by, bz = cz["base"]
        pl.add_mesh(pv.Cylinder(center=(bx, by, bz - 15), direction=(0, 0, 1), radius=110, height=30),
                    color=(0.4, 0.4, 0.42))
    pl.add_mesh(pv.Plane(center=(150, -450, P.Z_FLOOR - 0.5), direction=(0, 0, 1), i_size=3200, j_size=3200),
                color=(0.93, 0.93, 0.92))
    return act


def place(act, ps):
    for k in ("pot", "collar", "tool", "finger_m", "finger_p"):
        for a_ in act[k]:
            a_.user_matrix = ps[k]


# ---------------------------------------------------------------------------------------------- stills
def _plotter(size):
    import pyvista as pv
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    return pl


def stills():
    import pyvista as pv
    M = meshes()
    IMG.mkdir(parents=True, exist_ok=True)
    seated = dict(pot=[0, 0, 0], psi=0.0, twist=R.COL["twist_deg"],
                  tool=dict(yaw=22.5, dyl=0.0, dzt=0.0, gap=R.FINGERTIP["closed_gap"]), lid="fork", seg="")
    # 1. cutaway: everything axisymmetric cut through the axis (the x < 0 half kept), the tool engaged
    pl = _plotter((1500, 1300))
    ps = poses(seated)

    def cut(m, T=None):
        m2 = m.transform(T, inplace=False) if T is not None else m
        try:
            c = m2.clip_closed_surface(normal=(1, 0, 0), origin=(0, 0, 0))
            if c.n_points:
                return c
        except Exception:  # noqa: BLE001
            pass
        return m2.clip(normal=(1, 0, 0), origin=(0, 0, 0))
    for n, m, c in M["world"]:
        if n.startswith(("cone", "joint")):
            pl.add_mesh(cut(m), color=c, smooth_shading=True)
    for n, m, c in M["cup"]:
        pl.add_mesh(cut(m), color=c, smooth_shading=True)
    for n, m, c in M["pot"]:
        pl.add_mesh(cut(m), color=STEEL if n.startswith("pot") else c, smooth_shading=True)
    pl.add_mesh(cut(M["collar"][0][1], ps["collar"]), color=BRONZE, smooth_shading=True)
    for i, (n, m, c) in enumerate(M["tool"][:2]):
        pl.add_mesh(m.transform(ps["finger_m" if i == 0 else "finger_p"], inplace=False), color=ALU, opacity=0.5,
                    smooth_shading=True)
    pl.camera_position = [(520, -330, 40), (0, 0, -95), (0, 0, 1)]
    pl.camera.view_angle = 30
    pl.add_text("Seated and locked, cut through the axis (fingertips ghosted)", font_size=11, color="k")
    pl.screenshot(str(IMG / "cutaway.png"))
    pl.close()
    # 2. exploded: adapter (with pins and O-ring), pot with collar and ring, lid, fingertips
    pl = _plotter((1500, 1300))
    for n, m, c in M["cup"]:
        pl.add_mesh(m, color=c, smooth_shading=True)
    dz = -75.0
    for n, m, c in M["pot"]:
        if n.startswith(("catch puck", "liner")):
            pl.add_mesh(m.transform(Tr(0, 0, dz - 250), inplace=False), color=c, smooth_shading=True)
        else:
            pl.add_mesh(m.transform(Tr(0, 0, dz), inplace=False), color=STEEL if n.startswith("pot") else c,
                        smooth_shading=True)
    pl.add_mesh(M["collar"][0][1].transform(Tr(0, 0, dz + 30) @ Rz(0.0), inplace=False), color=BRONZE,
                smooth_shading=True)
    for n, m, c in M["lid"]:
        pl.add_mesh(m.transform(Tr(260, 0, -40), inplace=False), color=ALU if n.startswith("lid (") else c,
                    smooth_shading=True)
    for i, (n, m, c) in enumerate(M["tool"][:2]):
        pl.add_mesh(m.transform(Tr(0, -140, dz) @ Rz(22.5), inplace=False), color=ALU, smooth_shading=True)
    pl.camera_position = [(700, -900, 240), (90, -40, -150), (0, 0, 1)]
    pl.camera.view_angle = 32
    pl.add_text("Adapter with pins and O-ring (stays on the machine); pot with collar, retaining ring, puck and liner;\n"
                "lid (same socket and pins); the two fingertips", font_size=10, color="k")
    pl.screenshot(str(IMG / "exploded.png"))
    pl.close()
    # 3. on the machine with the tool engaged, from the robot's side, machine ghosted
    pl = _plotter((1500, 1200))
    act = add_scene(pl, M, ghost=True, cart=False)
    place(act, ps)
    pl.camera_position = [(-420, -620, 120), (0, -40, -80), (0, 0, 1)]
    pl.camera.view_angle = 34
    pl.add_text("Gripper engaged under the collar (ribs in two of its eight notches); machine ghosted",
                font_size=10, color="k")
    pl.screenshot(str(IMG / "gripper.png"))
    pl.close()
    print("wrote stills", flush=True)


# --------------------------------------------------------------------------------------------- animation
SEG_TEXT = {"tool in": "tool in, open and 4.5 mm low", "tool up": "ribs up into the collar's notches",
            "close": "close the 2F-85", "unlock": "turn the collar 45° (unlock); the helix lowers the pot",
            "drop": "drop 18.5 mm: spigot out of the socket", "slide out": "slide out toward the robot",
            "lift": "lift", "carry to fork": "carry to the lid fork on the cart", "into fork": "into the fork, under the lid",
            "up into lid": "up into the lid's socket", "lock lid": "turn the collar 45°: lid locked",
            "let go": "open and drop the ribs", "tool out": "tool out; the lidded pot hangs in the fork"}


def timeline(sub=3):
    """[(phase, frame dict, q0 guess)] at the animation's rate: remove (all 89 poses), then refit as the removal's
    first part backward (a clean pot from the cart to the machine)."""
    d = json.loads((HERE / "out" / "ur_path.json").read_text())
    fr, qd = d["frames"], np.radians(np.array(d["q_deg"]))
    seq = []

    def run(idx, phase):
        for a, b in zip(idx[:-1], idx[1:]):
            for k in range(sub):
                s = k / sub
                seq.append((phase, lerp_frame(fr[a], fr[b], s), qd[a] + (qd[b] - qd[a]) * s))
        seq.append((phase, fr[idx[-1]], qd[idx[-1]]))
    hold = lambda i, n, ph: seq.extend([(ph, fr[i], qd[i])] * n)     # noqa: E731
    hold(0, 12, "remove")
    run(list(range(len(fr))), "remove")
    hold(len(fr) - 1, 12, "remove")
    last_lift = max(i for i, f in enumerate(fr) if f["seg"] == "lift")
    hold(last_lift, 18, "refit")
    run(list(range(last_lift, -1, -1)), "refit")
    hold(0, 18, "refit")
    return seq


def anim(sub=3, size=(1600, 800), only=None):
    import pyvista as pv
    import ur_reach_r as U
    M = meshes()
    IMG.mkdir(parents=True, exist_ok=True)
    seq = timeline(sub)
    if only is not None:
        seq = [seq[i] for i in only]
    pl = pv.Plotter(off_screen=True, window_size=size, shape=(1, 2), border=False)
    acts = []
    for j in range(2):
        pl.subplot(0, j)
        pl.set_background("white")
        acts.append(add_scene(pl, M, ghost=True, cart=True))
        pass                                        # depth peeling crashes Mesa under Xvfb with two renderers
    pl.subplot(0, 0)
    pl.camera_position = [(2350, -2250, 1500), (150, -430, 260), (0, 0, 1)]
    pl.camera.view_angle = 30
    fdir = Path("/tmp/render_r_frames")
    fdir.mkdir(parents=True, exist_ok=True)
    for f_ in fdir.glob("*.png"):
        f_.unlink()
    q_prev = None
    t0 = time.time()
    view_dir = np.array([0.75, -0.45, 0.35])      # from the operator's right: clear of the arm and the cart
    view_dir /= np.linalg.norm(view_dir)
    focus = None
    for i, (phase, fr, q0) in enumerate(seq):
        guess = q0 if q_prev is None else 0.5 * (q0 + q_prev)
        q, perr, _ = U.ik(U.flange_target(fr), guess, reg=0.05)
        if perr > 1e-3:
            q = q0
        q_prev = q
        ps = poses(fr)
        links, joints = arm_mesh(q)
        for j in range(2):
            pl.subplot(0, j)
            place(acts[j], ps)
            pl.add_mesh(links, color=UR_LINK, name="links", smooth_shading=True, opacity=0.9 if j == 0 else 0.45)
            pl.add_mesh(joints, color=UR_JOINT, name="joints", smooth_shading=True, opacity=0.9 if j == 0 else 0.45)
        pl.subplot(0, 0)
        pl.add_text(f"{phase.upper()}: {SEG_TEXT.get(fr['seg'], fr['seg'])}", font_size=12, color="k", name="cap")
        if phase == "refit" and fr["seg"] in ("lift", "slide out", "drop", "unlock", "close", "tool up", "tool in"):
            pl.add_text("refit = the removal path backward, with a clean pot", position="lower_left", font_size=9,
                        color="dimgray", name="cap2")
        pl.subplot(0, 1)
        c = ps["pot"][:3, 3] + np.array([0.0, 0.0, -110.0])
        focus = c
        pl.camera_position = [tuple(focus + 700.0 * view_dir), tuple(focus), (0, 0, 1)]
        pl.camera.view_angle = 30
        pl.add_text("following the pot", font_size=10, color="dimgray", name="cap3")
        pl.screenshot(str(fdir / f"f{i:04d}.png"))
        if i % 25 == 0:
            print(f"frame {i}/{len(seq)} ({time.time() - t0:.0f} s)", flush=True)
    pl.close()
    return fdir, len(seq)


def encode(fdir, fps=24):
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    mp4, gif = IMG / "ur10e_cycle.mp4", IMG / "ur10e_cycle.gif"
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(fdir / "f%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", "-movflags", "+faststart", str(mp4)],
                   check=True)
    vf = ("fps=8,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=80[p];"
          "[b][p]paletteuse=dither=bayer:bayer_scale=3")     # under 5 MB, so GitHub shows it inline
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(fdir / "f%04d.png"),
                    "-vf", vf, str(gif)], check=True)
    print("wrote", mp4, mp4.stat().st_size // 1024, "kB;", gif, gif.stat().st_size // 1024, "kB")


def grid(fdir, picks):
    """A 3 x 2 sheet of animation frames."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.image as mpimg
    fig, axs = plt.subplots(3, 2, figsize=(16, 12.4))
    for ax, (i, label) in zip(axs.ravel(), picks):
        ax.imshow(mpimg.imread(str(fdir / f"f{i:04d}.png")))
        ax.set_title(label, fontsize=10)
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(IMG / "path_grid.png", dpi=80)
    plt.close(fig)


def main(argv):
    what = argv[0] if argv else "all"
    if what in ("section", "all"):
        section()
    if what in ("stills", "all"):
        stills()
    if what in ("anim", "all"):
        fdir, n = anim()
        encode(fdir)
        seq = timeline()
        want = ["unlock", "slide out", "lift", "carry to fork", "lock lid", "tool out"]
        picks = []
        for w in want:
            idx = [i for i, (ph, fr, _) in enumerate(seq) if ph == "remove" and fr["seg"] == w]
            picks.append((idx[len(idx) // 2] if w != "tool out" else idx[-1], SEG_TEXT[w]))
        grid(fdir, picks)
    if what == "test":
        anim(only=[0, 60, 120, 170, 250, 330])


if __name__ == "__main__":
    main(sys.argv[1:])
