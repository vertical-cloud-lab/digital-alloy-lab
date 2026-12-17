#!/usr/bin/env python
"""Can a robot refill FT-1's powder feed, or swap a dose chamber, through the box door? (issue 422)

FT-1 has no robot features (fast-track README section 1), and its door, the box's lid, opens under the gantry,
camera and scan head; this study opens it to 21 degrees (P['door_open_deg'], hinge along x at the back), 4 short of
the 25 it swings free to (P['door_free_deg'], issue 493; not re-run at 25). This asks whether the lab's arm
could still do the powder jobs through that opening, today's and the dose chamber's, and what the opening would
have to be.

The scene is FT-1 as drawn (ft1_meshes.py: cad/ft_model.py's parts near the opening, per-solid convex hulls, the
door at 21 degrees; the box body as five walls) with the UR10e and Robotiq 2F-85 from google-deepmind/
mujoco_menagerie at analysis/robot/robot_ops.py's pinned commit (the lab's UR12e is the UR10e renamed). Jobs, each
with what the gripper holds:

  hopper_refill   today: a 40 mm bottle held at its neck, its mouth 10 mm over the T3 hopper's top at the left park
  chamber_refill  the variant: the same bottle, its mouth 15 mm over a 30 x 52 mm chamber at x -75 (carriage parked
                  at the right)
  *_lance         the same two refills through a 260 mm fill lance (Ø12 tube under a funnel) held by the gripper,
                  so the wrist can stay outside the box
  chamber_swap    the variant: a chamber cartridge (sleeve and piston, 36 x 58 x 95 mm, a 20 mm handle on top) held
                  by its handle, lifted until its bottom clears the deck

For each job and each arm placement it searches the approach (tilt 0-75 degrees from vertical in 8 directions, two
wrist rolls; every IK seed of robot_ops.Cell.seeds), keeps the collision-free pose with the most clearance (MuJoCo
contacts with a 40 mm margin: the distance from the arm, gripper and held part to the machine), then walks a
few ways out (back along the tool, up then out through the front opening, or straight out) and reports the
tightest point of the best. Placements: the MiR250 at the
bench's front edge, or an arm bolted to the bench in front of the box. Door states: 21 degrees (labeled "as built")
and the lid off.

    python ft1_meshes.py --cache /tmp/ft1_robot        # once, ~2 min
    MUJOCO_GL=egl python robot_access.py --cache /tmp/ft1_robot [--render]
Writes out/mujoco/robot_access.json, robot_access.md and with --render robot_access_<job>_<door>.png.
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FP = HERE.parent
OUT = FP / "out" / "mujoco"
ROBOT = FP.parents[1] / "analysis" / "robot"
sys.path.insert(0, str(ROBOT))
import robot_ops as RO  # noqa: E402  (fetch_menagerie, MENAGERIE_SHA, grip_R, quat_of)

DOOR_PREFIX = ("Box door", "Window ring", "Window, ", "Window retaining flange", "Window-stack screws",
               "Inner clamp ring", "Cover-slide holder", "Cover slide", "Camera port", "Layer camera", "Camera post",
               "Quarter-turn latch", "Poured-in-place door gasket", "Lid interlock key")
BENCH_FRONT_Y = -360.0       # bench top B1 front edge (CAD bounding box)
BENCH_Z = -272.6             # bench top
PLACEMENTS = {
    # name: base position (mm) and yaw of the arm's zero pan (toward +y, the machine)
    "MiR250 at the bench front": (-60.0, BENCH_FRONT_Y - 260.0, BENCH_Z - 170.0),
    "arm bolted to the bench front": (-60.0, BENCH_FRONT_Y + 70.0, BENCH_Z),
}
HOPPER_TOP = (-64.0, 8.5, 95.0)          # T3 hopper (30 x 57 x 95) at the left park, from the CAD
CHAMBER_TOP = (-75.0, 8.5, 0.0)          # 30 x 52 chamber, x -90..-60 (layout_time.py)
BOTTLE = dict(r=20.0, L=110.0, neck=25.0)   # bottle: TCP at the neck; its mouth 25 mm past the TCP, body behind
CART = dict(x=36.0, y=58.0, z=95.0, handle=20.0)
LANCE = 260.0                # fill lance length past the pads (a funnel above the gripper feeds it): an option
MARGIN = 0.04


def scene(cache: pathlib.Path, men: pathlib.Path, base_mm, lid_off=False, carriage_dx=0.0, held="bottle"):
    import mujoco
    man = json.loads((cache / "manifest.json").read_text())
    spec = mujoco.MjSpec()
    spec.option.timestep = 0.002
    spec.visual.global_.offwidth, spec.visual.global_.offheight = 1280, 800
    spec.add_texture(name="sky", type=mujoco.mjtTexture.mjTEXTURE_SKYBOX, builtin=mujoco.mjtBuiltin.mjBUILTIN_GRADIENT,
                     rgb1=[1, 1, 1], rgb2=[0.86, 0.88, 0.91], width=64, height=64)
    wb = spec.worldbody
    lt = wb.add_light()
    lt.pos, lt.dir = [0.0, -0.6, 1.2], [0.0, 0.5, -1.0]
    mach = wb.add_body(name="machine")
    labels = {}
    for s in man["solids"]:
        if lid_off and s["part"].startswith(DOOR_PREFIX):
            continue
        if carriage_dx and s["group"] == "recoater":
            if s["part"].startswith(("Hopper", "Vibration motor")):
                continue                                   # the variant: no hopper on the carriage
        if s["part"].startswith("Beam tube centre section"):
            continue
        nm = s["file"][:-4]
        spec.add_mesh(name=nm, file=str(cache / s["file"]), scale=[1e-3] * 3)
        g = mach.add_geom(name=nm, type=mujoco.mjtGeom.mjGEOM_MESH, meshname=nm)
        if s["group"] == "recoater" and carriage_dx:
            g.pos = [carriage_dx * 1e-3, 0, 0]
        g.contype, g.conaffinity, g.margin = 2, 1, MARGIN
        g.rgba = [0.70, 0.72, 0.75, 1.0] if not s["part"].startswith(DOOR_PREFIX) else [0.55, 0.65, 0.80, 0.85]
        labels[nm] = s["part"]
    # the box body as walls (its hull would fill the box): outside 406.4 x 304.8, walls 1.9, up to the collar
    t = man["box_t"]
    x0, x1, y0, y1, z0, z1 = -231.2, 175.2, -107.4, 197.4, -64.6, 159.2
    for nm, lo, hi in (("box_floor", (x0, y0, z0), (x1, y1, z0 + t)), ("box_wall_front", (x0, y0, z0), (x1, y0 + t, z1)),
                       ("box_wall_back", (x0, y1 - t, z0), (x1, y1, z1)), ("box_wall_left", (x0, y0, z0), (x0 + t, y1, z1)),
                       ("box_wall_right", (x1 - t, y0, z0), (x1, y1, z1))):
        lo, hi = np.array(lo), np.array(hi)
        g = mach.add_geom(name=nm, type=mujoco.mjtGeom.mjGEOM_BOX, size=list((hi - lo) / 2e3), pos=list((hi + lo) / 2e3))
        g.contype, g.conaffinity, g.margin = 2, 1, MARGIN
        g.rgba = [0.78, 0.80, 0.82, 0.35]
        labels[nm] = "Saginaw box (body): " + nm[4:].replace("_", " ")
    # bench top
    g = mach.add_geom(name="bench", type=mujoco.mjtGeom.mjGEOM_BOX, size=[0.92, 0.46, 0.022],
                      pos=[0.05, 0.095, (BENCH_Z - 22.0) / 1e3])
    g.contype, g.conaffinity, g.margin, g.rgba = 2, 1, MARGIN, [0.80, 0.68, 0.50, 1]
    labels["bench"] = "Bench top"
    # robot + gripper (robot_ops.build_model's assembly), the held part on the gripper's base
    robot = mujoco.MjSpec.from_file(str(men / "universal_robots_ur10e/ur10e.xml"))
    grip = mujoco.MjSpec.from_file(str(men / "robotiq_2f85/2f85.xml"))
    gb = grip.body("base")
    s = gb.add_site()
    s.name = "tcp"
    s.pos = [0, 0, 0.1311]                                  # between the pads (robot_ops: tcp_pad)
    if held == "bottle":                                    # neck at the TCP, mouth BOTTLE['neck'] ahead, body behind
        h = gb.add_geom(name="held_neck", type=mujoco.mjtGeom.mjGEOM_CYLINDER, size=[0.011, BOTTLE["neck"] / 2e3],
                        pos=[0, 0, 0.1311 + BOTTLE["neck"] / 2e3])
        h.rgba = [0.95, 0.95, 0.98, 1]
        h2 = gb.add_geom(name="held_body", type=mujoco.mjtGeom.mjGEOM_CYLINDER,
                         size=[BOTTLE["r"] / 1e3, BOTTLE["L"] / 2e3], pos=[0.0, 0.055, 0.1311 - 0.005])
        h2.quat = [0.7071068, 0.7071068, 0, 0]               # the body hangs off sideways (held at the neck)
        h2.rgba = [0.95, 0.95, 0.98, 1]
    elif held == "lance":                                    # a slim fill lance: Ø12 tube, LANCE mm past the pads
        h = gb.add_geom(name="held_lance", type=mujoco.mjtGeom.mjGEOM_CAPSULE, size=[0.006],
                        fromto=[0, 0, 0.1311 - 0.02, 0, 0, 0.1311 + LANCE / 1e3])
        h.rgba = [0.85, 0.85, 0.88, 1]
        h2 = gb.add_geom(name="held_funnel", type=mujoco.mjtGeom.mjGEOM_CYLINDER, size=[0.025, 0.03],
                         pos=[0, 0, 0.1311 - 0.05])
        h2.rgba = [0.85, 0.85, 0.88, 1]
    else:                                                    # cartridge under the handle, along the approach axis
        h = gb.add_geom(name="held_handle", type=mujoco.mjtGeom.mjGEOM_BOX, size=[0.006, 0.02, CART["handle"] / 2e3],
                        pos=[0, 0, 0.1311 + CART["handle"] / 2e3])
        h.rgba = [0.6, 0.6, 0.62, 1]
        h2 = gb.add_geom(name="held_cartridge", type=mujoco.mjtGeom.mjGEOM_BOX,
                         size=[CART["x"] / 2e3, CART["y"] / 2e3, CART["z"] / 2e3],
                         pos=[0, 0, 0.1311 + (CART["handle"] + CART["z"] / 2) / 1e3])
        h2.rgba = [0.82, 0.84, 0.86, 1]
    for hg in (h, h2):
        hg.contype, hg.conaffinity, hg.margin = 1, 2, MARGIN
    site = robot.site("attachment_site")
    robot.attach(grip, site=site, prefix="g_")
    fr = wb.add_frame()
    fr.pos = [base_mm[0] / 1e3, base_mm[1] / 1e3, base_mm[2] / 1e3]
    fr.quat = [0.7071068, 0, 0, 0.7071068]
    spec.attach(robot, frame=fr, prefix="ur_")
    if base_mm[2] < BENCH_Z - 50:                            # MiR250 + cabinet as a block under the arm (PR 318 class)
        floor = -1187.0                                      # the bench's feet (CAD)
        pb = wb.add_geom(name="mir", type=mujoco.mjtGeom.mjGEOM_BOX, size=[0.29, 0.40, (base_mm[2] - floor) / 2e3],
                         pos=[base_mm[0] / 1e3, (base_mm[1] - 120.0) / 1e3, (base_mm[2] + floor) / 2e3])
        pb.contype, pb.conaffinity, pb.rgba = 0, 0, [0.3, 0.3, 0.32, 1]
    model = spec.compile()
    return model, labels


class Arm:
    def __init__(self, model, labels):
        import mujoco
        self.mj, self.m, self.labels = mujoco, model, labels
        self.d = mujoco.MjData(model)
        m = model
        self.arm_j = [m.joint(f"ur_{n}").id for n in ("shoulder_pan_joint", "shoulder_lift_joint", "elbow_joint",
                                                       "wrist_1_joint", "wrist_2_joint", "wrist_3_joint")]
        self.qa = np.array([m.jnt_qposadr[j] for j in self.arm_j])
        self.va = np.array([m.jnt_dofadr[j] for j in self.arm_j])
        self.lo, self.hi = m.jnt_range[self.arm_j, 0].copy(), m.jnt_range[self.arm_j, 1].copy()
        self.site = m.site("ur_g_tcp").id
        mach = m.body("machine").id
        self.mach_geoms = set(np.where(m.geom_bodyid == mach)[0].tolist())
        self.robot_geoms = set(np.where((m.geom_bodyid != mach) & (m.geom_bodyid != 0))[0].tolist())

    def fk(self, q):
        self.d.qpos[self.qa] = q
        self.mj.mj_kinematics(self.m, self.d)
        self.mj.mj_comPos(self.m, self.d)
        return self.d.site_xpos[self.site].copy(), self.d.site_xmat[self.site].reshape(3, 3).copy()

    def ik(self, q0, p_mm, R, iters=150):
        p = np.asarray(p_mm) / 1e3
        q = q0.copy()
        jp, jr = np.zeros((3, self.m.nv)), np.zeros((3, self.m.nv))
        for _ in range(iters):
            x, Rc = self.fk(q)
            ep = p - x
            qe = RO.quat_of(R @ Rc.T)
            if qe[0] < 0:
                qe = -qe
            er = 2 * qe[1:]
            if np.linalg.norm(ep) < 5e-5 and np.linalg.norm(er) < 5e-4:
                break
            self.mj.mj_jacSite(self.m, self.d, jp, jr, self.site)
            J = np.vstack([jp[:, self.va], 0.5 * jr[:, self.va]])
            e = np.concatenate([ep, 0.5 * er])
            dq = J.T @ np.linalg.solve(J @ J.T + 0.02 ** 2 * np.eye(6), e)
            n = np.linalg.norm(dq)
            if n > 0.3:
                dq *= 0.3 / n
            q = np.clip(q + dq, self.lo, self.hi)
        x, Rc = self.fk(q)
        qe = RO.quat_of(R @ Rc.T)
        return q, np.linalg.norm(p - x) * 1e3, math.degrees(2 * math.acos(min(1.0, abs(qe[0]))))

    def seeds(self, p_mm):
        b = self.d.xpos[self.m.body("ur_base").id] * 1e3
        yaw = math.atan2(p_mm[1] - b[1], p_mm[0] - b[0])
        return [np.array([yaw - math.pi / 2 + po, sl, el, w1, w2, 0.0]) for po in (0.0, math.pi)
                for sl in (-0.6, -1.4, -2.3) for el in (1.2, 2.2, -1.2, -2.2) for w1 in (-1.57, 0.0)
                for w2 in (1.57, -1.57)]

    def clearance(self, q):
        """Smallest distance (mm) from the arm, gripper and held part to the machine, and the pair."""
        self.d.qpos[self.qa] = q
        self.mj.mj_kinematics(self.m, self.d)
        self.mj.mj_collision(self.m, self.d)
        best, pair = MARGIN * 1e3, None
        for k in range(self.d.ncon):
            c = self.d.contact[k]
            g1, g2 = c.geom1, c.geom2
            if g1 in self.mach_geoms and g2 in self.robot_geoms:
                g1, g2 = g2, g1
            if not (g1 in self.robot_geoms and g2 in self.mach_geoms):
                continue
            if c.dist * 1e3 < best:
                best = c.dist * 1e3
                r = self.m.geom(g1).name or self.m.body(self.m.geom_bodyid[g1]).name
                pair = (r.replace("ur_g_", "gripper ").replace("ur_", "arm "),
                        self.labels.get(self.m.geom(g2).name, self.m.geom(g2).name))
        return best, pair


def approach_frames():
    """Approach directions (gripper z) tilted 0-75 deg from straight down, in 8 azimuths, and two wrist rolls."""
    out = []
    for tilt in (0, 15, 30, 45, 60, 75):
        for az in ((0,) if tilt == 0 else range(0, 360, 45)):
            t, a = math.radians(tilt), math.radians(az)
            z = np.array([math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), -math.cos(t)])
            for roll in (0, 90):
                c0 = np.array([math.cos(math.radians(roll)), math.sin(math.radians(roll)), 0.0])
                if abs(c0 @ z) > 0.95:
                    c0 = np.array([0.0, 0.0, 1.0])
                out.append((tilt, az, roll, RO.grip_R(z, c0)))
    return out


def best_pose(arm, target_mm, offset_mm):
    """target: where the held part's working point must be; offset: that point in the TCP frame (mm, along z)."""
    best = None
    for tilt, az, roll, R in approach_frames():
        tcp = np.asarray(target_mm) - R[:, 2] * offset_mm
        for s in arm.seeds(tcp):
            q, ep, er = arm.ik(s, tcp, R, iters=90)
            if ep > 0.5 or er > 0.3:
                continue
            c, pair = arm.clearance(q)
            if best is None or c > best["clear"]:
                best = dict(clear=c, pair=pair, q=q, tilt=tilt, az=az, roll=roll, R=R, tcp=tcp)
        if best is not None and best["clear"] >= MARGIN * 1e3:
            break
    return best


def path_out(arm, pose):
    """Ways out from the pose, orientation held: polylines of straight moves (mm) walked in 8 mm steps with IK
    continuation. Back along the tool's own axis; up, then out through the door's front opening (-y); and straight
    out at a few angles. Returns the best: the one whose tightest point has the most clearance."""
    up = np.array([0.0, 0.0, 1.0])
    out_y = np.array([0.0, -1.0, 0.0])
    back = -pose["R"][:, 2]
    routes = {
        "back along the tool axis, then out": [back * 120.0, out_y * 300.0],
        "up 40, then out": [up * 40.0, out_y * 320.0],
        "up 80, then out": [up * 80.0, out_y * 320.0],
        "up 150, then out": [up * 150.0, out_y * 320.0],
        "out and up at 20 deg": [np.array([0.0, -0.94, 0.34]) * 360.0],
        "out and up at 40 deg": [np.array([0.0, -0.77, 0.64]) * 360.0],
    }
    best = None
    for name, segs in routes.items():
        q, worst, wpair, p0, ok = pose["q"].copy(), 1e9, None, pose["tcp"].copy(), True
        for seg in segs:
            n = max(2, int(np.linalg.norm(seg) / 8.0))
            for k in range(1, n + 1):
                q, ep, er = arm.ik(q, p0 + seg * k / n, pose["R"], iters=60)
                if ep > 1.0 or er > 0.5:
                    ok, worst, wpair = False, -999.0, ("IK", "no solution on the way out")
                    break
                c, pair = arm.clearance(q)
                if c < worst:
                    worst, wpair = c, pair
            if not ok:
                break
            p0 = p0 + seg
        row = dict(route=name, min_clear=round(float(worst), 1), pair=wpair, ik_ok=ok)
        if best is None or row["min_clear"] > best["min_clear"]:
            best = row
    return best


def render(model, q, arm, path, title):
    import mujoco
    from PIL import Image, ImageDraw
    d = arm.d
    d.qpos[arm.qa] = q
    mujoco.mj_forward(model, d)
    r = mujoco.Renderer(model, 600, 960)
    cam = mujoco.MjvCamera()
    cam.lookat[:] = [-0.07, -0.10, 0.08]
    cam.distance, cam.azimuth, cam.elevation = 1.15, 62.0, -20.0
    r.update_scene(d, camera=cam)
    im = Image.fromarray(r.render())
    ImageDraw.Draw(im).text((14, 10), title, fill=(25, 25, 25))
    im.save(path)


def main():
    import os
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="/tmp/ft1_robot")
    ap.add_argument("--menagerie", default="/tmp/menagerie")
    ap.add_argument("--render", action="store_true")
    args = ap.parse_args()
    cache, men = pathlib.Path(args.cache), pathlib.Path(args.menagerie)
    RO.fetch_menagerie(men)
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = {
        "hopper_refill": dict(held="bottle", target=(HOPPER_TOP[0], HOPPER_TOP[1], HOPPER_TOP[2] + 10.0),
                              offset=BOTTLE["neck"], carriage_dx=0.0, label="today: bottle over the T3 hopper"),
        "chamber_refill": dict(held="bottle", target=(CHAMBER_TOP[0], CHAMBER_TOP[1], 15.0), offset=BOTTLE["neck"],
                               carriage_dx=140.5, label="variant: bottle over the dose chamber"),
        "hopper_refill_lance": dict(held="lance", target=(HOPPER_TOP[0], HOPPER_TOP[1], HOPPER_TOP[2] + 10.0),
                                    offset=LANCE, carriage_dx=0.0, label="today: 260 mm fill lance into the T3 hopper"),
        "chamber_refill_lance": dict(held="lance", target=(CHAMBER_TOP[0], CHAMBER_TOP[1], 15.0), offset=LANCE,
                                     carriage_dx=140.5, label="variant: 260 mm fill lance over the dose chamber"),
        "chamber_swap": dict(held="cartridge", target=(CHAMBER_TOP[0], CHAMBER_TOP[1], 2.0 + CART["z"] + CART["handle"]),
                             offset=0.0, carriage_dx=140.5, label="variant: chamber cartridge lifted clear of the deck"),
    }
    rows = []
    t0 = time.time()
    for door in ("21 deg (as built)", "lid off"):
        for pname, base in PLACEMENTS.items():
            for jname, j in jobs.items():
                model, labels = scene(cache, men, base, lid_off=(door == "lid off"), carriage_dx=j["carriage_dx"],
                                      held=j["held"])
                arm = Arm(model, labels)
                tgt = np.array(j["target"], float)
                if j["held"] == "cartridge":
                    tgt_tcp = tgt.copy()           # the TCP grips the handle; the cartridge hangs below along z
                    pose = best_pose(arm, tgt_tcp, 0.0)
                else:
                    pose = best_pose(arm, tgt, j["offset"])
                row = dict(job=jname, label=j["label"], door=door, placement=pname, base_mm=base)
                if pose is None:
                    row.update(reach=False)
                else:
                    pth = path_out(arm, pose)
                    row.update(reach=True, clear_mm=round(float(pose["clear"]), 1), pair=pose["pair"],
                               tilt_deg=pose["tilt"], az_deg=pose["az"], roll_deg=pose["roll"],
                               q=[round(float(x), 4) for x in pose["q"]], path=pth)
                    if args.render and pname == "MiR250 at the bench front":
                        render(model, pose["q"], arm, OUT / f"robot_access_{jname}_{'lid_off' if door == 'lid off' else 'door21'}.png",
                               f"{j['label']}; door {door}; {pname}: clearance {pose['clear']:.1f} mm")
                rows.append(row)
                print(jname, door, pname, row.get("clear_mm"), row.get("pair"), (row.get("path") or {}).get("min_clear"),
                      (row.get("path") or {}).get("pair"), (row.get("path") or {}).get("route"), f"{time.time() - t0:.0f}s", flush=True)
    res = dict(menagerie_sha=RO.MENAGERIE_SHA, margin_mm=MARGIN * 1e3, rows=rows)
    (OUT / "robot_access.json").write_text(json.dumps(res, indent=1, default=str))
    L = ["# Robot access to FT-1's powder feed through the door (MuJoCo)", "",
         "Written by `mujoco/robot_access.py`: UR10e + Robotiq 2F-85 (mujoco_menagerie "
         f"`{RO.MENAGERIE_SHA[:7]}`) against FT-1 as drawn (cad/ft_model.py, per-solid hulls; door at 21 degrees or "
         "off). Clearance: the smallest distance from the arm, gripper and held part to the machine (MuJoCo contacts, "
         "40 mm margin; 40 means 40 or more; negative is a collision). Way out: the best of six routes with the "
         "orientation held (back along the tool's axis then out, up 40/80/150 mm then out through the front, or "
         "straight out and up at 20 or 40 degrees), walked in 8 mm steps; a planner that also turns the wrist "
         "(analysis/robot/ops.py's RRT-Connect) could do better.", "",
         "| Job | Door | Arm placement | Best pose: clearance (mm) | Closest pair | Tilt from vertical | Way out: route | Its tightest clearance (mm) | Closest pair there |",
         "|---|---|---|---:|---|---:|---|---:|---|"]
    for r in rows:
        if not r["reach"]:
            L.append(f"| {r['label']} | {r['door']} | {r['placement']} | no IK solution | | | | | |")
            continue
        pr = r["pair"] or ("", "")
        pp = r["path"]["pair"] or ("", "")
        L.append(f"| {r['label']} | {r['door']} | {r['placement']} | {r['clear_mm']:.1f} | {pr[0]} / {pr[1][:60]} | "
                 f"{r['tilt_deg']} | {r['path']['route']} | {r['path']['min_clear']:.1f} | {pp[0]} / {str(pp[1])[:60]} |")
    (OUT / "robot_access.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
