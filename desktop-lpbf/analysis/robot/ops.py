"""Every tending job of the desktop LPBF, done by a UR12e (the UR10e, renamed) + Robotiq 2F-85 on a MiR250, simulated the way
byu-vcl PR 318 simulates its cell (round 14, commit 11d4410): FCL on the meshes as drawn (cell.py), every IK branch tried nearest
first, the straight joint line or else RRT-Connect (1.5 deg edges, shortcut), Cartesian lines for the approaches and the work itself,
and every frame audited: the gripper, its tools and a held part may touch the part being handled and that part's fixtures only up
to 1.5 mm deep; anything else the arm, the gripper, a tool or a held part touches is a collision at any depth; and everything else
that moves (doors, drawer, wings, reservoir, plate, module) is checked against everything else every frame ("movers").

Per job it reports pass/fail and the step that fails, the tightest clearance (FCL distance from the robot and what it holds to
everything it may not touch), peak static joint torque against the UR12e's limits, the forces the job needs against the arm's force
mode (100 N, Edison r3-robot-tending: UR10e spec) and PFL limits (50-250 N, UR safety configuration), the MiR250's tip-over margin
with PR 318's 131 kg ballast (PR 318's alloy_atomize.stability(), ported), and an estimated cycle time.

Run (one command; it rebuilds the model from cad/lpbf_low.py, so it re-runs on whatever the model is now):
    OMP_NUM_THREADS=1 /tmp/capmem 3 python desktop-lpbf/analysis/robot/ops.py                    # every job, M50 (+ S25, L75 for plate/module)
    python desktop-lpbf/analysis/robot/ops.py --jobs plate_drawbar --modules S25,M50,L75 --render
    --modules M50,S25,L75,M50C,B3 adds the tensile-bar modules (2026-12-09): plate and bin jobs on both, the module swap on the M50C
Writes analysis/out/robot/ops.json, ops.md, and with --render ops_<job>_<module>.gif (<= 60 frames, 480 px) and _tightest.png.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "cad"))
import cell as C  # noqa: E402
import eoat as E  # noqa: E402

OUT = HERE.parent / "out" / "robot"
REGION = ((-480.0, 730.0), (-600.0, 260.0), (-262.0 - C._MP.FRAME_RISE, 420.0))   # z from -402 (was -262): the 140 mm rise (2026-12-09)
DEG = math.pi / 180.0

# timing (estimates, for the cycle time): joint moves at 60 deg/s on the largest joint, free lines at 150 mm/s, fine lines
# (in the chamber, in contact) at 30 mm/s, a grip or release 0.8 s, wrist twists at 45 deg/s
T_JOINT = 60.0 * DEG
V_FREE, V_FINE = 150.0, 30.0
T_GRIP = 0.8
FORCE_MODE_N = 100.0           # UR10e/UR12e force mode, Edison r3-robot-tending (UR10e spec: up to 100 N, accuracy 5.5 N)
PFL_N = (50.0, 250.0)          # UR safety configuration: force limit settable 50-250 N
GRIP_N = (20.0, 235.0)         # 2F-85 grip force range (Robotiq)
GRIPPER_KG = 0.925 + 0.3       # 2F-85 + coupling + D405 and bracket (PR 318: 1.2 kg)

# MiR250 + cabinet + arm masses, PR 318 (alloy_atomize.MASS, WHEELS, MU, DRIVE_SHARE)
MIR_MASS = dict(mir250=97.0, ur=33.3, control_box=12.0, cabinet=25.0)
UR_LINKS = (7.369, 13.051, 3.989, 2.1, 1.98, 0.615)
WHEELS = (325.0, 225.0)
MU, DRIVE_SHARE = 0.6, 0.5


# ------------------------------------------------------------------------------------------------ helpers
def R_of(approach, closing):
    return C.frame(approach, closing)


def T_of(R, p):
    return C.Tm(R, p)


def rotx(deg):
    return C.rot((1, 0, 0), deg)


def rotz(deg):
    return C.rot((0, 0, 1), deg)


def roty(deg):
    return C.rot((0, 1, 0), deg)


def part_mass(p, M):
    if p.mass_kg is not None:
        return float(p.mass_kg)
    rho = M.MAT.get(p.mat, {}).get("rho", 1000.0)
    try:
        return float(p.shape.Volume()) * 1e-9 * rho
    except Exception:  # noqa: BLE001
        return 0.0


# ------------------------------------------------------------------------------------------------ the cell for one module
class Cell:
    def __init__(self, module="M50"):
        import lpbf_low as M
        self.M = M
        self.module = module
        t0 = time.time()
        self.parts = M.build(module=module)
        self.byname = {p.name: p for p in self.parts}
        self.sc = C.Scene(self.parts, region=REGION, deck=True)
        for nm, (b, p) in list(self.sc.machine.items()):
            # fits: the zero-point pins (round 6) run in their modules' bores with 0.2 mm radial clearance, which 0.4 mm chords close
            if any(k in nm for k in ("Build plate", "Heater block", "Plate rim wiper", "Build module", "Blade holder", "Recoater arm",
                                     "Recoater carriage block", "lid with robot handle", "Dovetail rails", "Chamber floor plate",
                                     "Zero-point clamping", "Port insert")):
                v, f = C.tess(p.shape, 0.05, 0.2)
                nb = C.Body(nm, v, f, kind="machine", group=p.group, color=p.color, mat=p.mat)
                nb.place(b.M)
                self.sc.world.add(nb)
                self.sc.machine[nm] = (nb, p)
        self.arm = C.Arm()
        self.ck = C.Checker(self.sc, self.arm)
        self.build_s = round(time.time() - t0, 1)
        print(f"[cell {module}] {len(self.sc.world.bodies)} bodies in {self.build_s} s", flush=True)

    def names(self, *subs, group=None):
        out = []
        for n, (b, p) in self.sc.machine.items():
            if group is not None and p.group != group:
                continue
            if all(s in n for s in subs):
                out.append(n)
        return out

    def name(self, *subs):
        n = self.names(*subs)
        if not n:
            raise KeyError(subs)
        return n[0]

    def group_names(self, group):
        return [n for n, (b, p) in self.sc.machine.items() if p.group == group]


# ------------------------------------------------------------------------------------------------ a job
class Fail(Exception):
    pass


class Job:
    """Builds the frames of one job step by step (planned joint moves, Cartesian lines, grips, machine moves), then audits them."""

    def __init__(self, cell: Cell, name, arm_x=0.0, caps=None, wand=False, state0=None, note=""):
        self.c, self.name, self.note = cell, name, note
        self.arm = cell.arm
        self.sc = cell.sc
        self.arm_x = arm_x
        self.arm.base = C.Tm(None, (arm_x, C.ARM_Y, C.AMR_TOP))
        self.sc.move_mir(arm_x)
        self.arm.held = None
        self.arm.set_caps(caps)
        self.tool_kg = GRIPPER_KG + (caps.get("mass_kg", 0.0) if caps else 0.0)
        self.wand = None
        self.wand_T0 = None          # the wand's pose in its cradle, while it is not held
        if wand:
            (v, f), tip = E.wand_mesh()
            self.wand = C.Body("wand (ATEX vacuum wand, collar, crevice tool)", v, f, kind="held", color="#30343a")
            self.arm.held = (self.wand, np.eye(4))
            self.wand_tip = tip
            self.tool_kg += E.WAND["mass_kg"]
        self.state = dict(state0 or {})
        self.ov = {}
        self.sc.set_state(self.state, self.ov)
        self.close = 0.0
        self.q = self.stow()
        self.frames = []
        self.steps = []
        self.hold = None            # dict(names, body, T0 (tcp at grasp), Tw {name: world pose at grasp}, kg)
        self.holds = []             # every hold, in order (the audit replays them)
        self.hold_idx = -1
        self.payload = 0.0
        self.failed = None

    # ---- poses
    def stow(self):
        """A compact pose over the MiR250, clear of everything (searched once per cell)."""
        cands = [[-90, -100, 120, -110, -90, 0], [-90, -110, 130, -110, -90, 0], [90, -80, -120, -70, 90, 0],
                 [-90, -80, 120, -130, -90, 0], [-90, -120, 140, -110, -90, 0], [-90, -60, 100, -130, -90, 0]]
        for c_ in cands:
            q = np.radians(c_)
            if self.c.ck.free(q, 0.0):
                return q
        return np.radians(cands[0])

    def tcp(self, q=None, close=None):
        return self.arm.tcp(self.q if q is None else q, self.close if close is None else close)

    def moved(self, d=(0.0, 0.0, 0.0), R=None, about=None):
        """The current TCP pose translated by d (world mm), or turned by R about the vertical axis through `about` (world mm)."""
        T = self.tcp()
        if R is not None:
            c = np.asarray(about, float)
            T = C.Tm(None, c) @ C.Tm(R) @ C.Tm(None, -c) @ T
        return C.Tm(T[:3, :3], T[:3, 3] + np.asarray(d, float))

    # ---- frames
    def _frame(self, label, dt, force=(0.0, 0.0, 0.0), allow=frozenset(), kind="move", s=None):
        self.frames.append(dict(q=self.q.copy(), close=self.close, state=dict(self.state), ov={k: v.copy() for k, v in self.ov.items()},
                                label=label, dt=dt, force=tuple(float(f) for f in force), allow=frozenset(allow), kind=kind,
                                payload=self.payload, held=(tuple(self.hold["names"]) if self.hold else ()), hold=self.hold_idx,
                                wand=bool(self.wand is not None and self.arm.held is not None and self.arm.held[0] is self.wand),
                                step=len(self.steps)))

    def _step(self, label, t0, n0, ok=True, why="", extra=None):
        self.steps.append(dict(label=label, ok=ok, why=why, frames=len(self.frames) - n0,
                               secs=round(sum(f["dt"] for f in self.frames[n0:]), 2), **(extra or {})))
        if not ok:
            self.failed = dict(step=label, why=why)
            raise Fail(f"{label}: {why}")

    def ik_near(self, T, seed):
        sols = self.arm.ik_all(T, seed)
        return sols

    # ---- step kinds
    def lookahead(self, q1, then):
        """Can the lines that follow (then = [(T, allow, close)]) be followed from q1 without a branch flip, out-of-reach or collision
        (sampled every 15 mm / 5 deg)? The planner's IK-branch choice uses it, so a branch that dead-ends a few lines later is skipped."""
        q = q1
        T0 = self.arm.tcp(q, self.close)
        for T, allow, close in then:
            d = float(np.linalg.norm(T[:3, 3] - T0[:3, 3]))
            ang = float(np.degrees(np.arccos(np.clip((np.trace(T0[:3, :3].T @ T[:3, :3]) - 1) / 2, -1, 1))))
            n = max(1, int(math.ceil(max(d / 15.0, ang / 5.0))))
            for i in range(1, n + 1):
                s_ = i / n
                Tm_ = C.Tm(C.slerp(T0[:3, :3], T[:3, :3], s_), T0[:3, 3] + (T[:3, 3] - T0[:3, 3]) * s_)
                sols = self.arm.ik_all(Tm_, q)
                if not sols or np.abs(sols[0] - q).max() > 0.6:
                    return False, f"line to {np.round(T[:3, 3])}: {'no IK' if not sols else 'branch flip'} at s = {s_:.2f}"
                q = sols[0]
                bad = self.c.ck.collisions(q, self.close if close is None else close, allow, first=True)
                if bad:
                    return False, f"line to {np.round(T[:3, 3])}: hits {bad[0][1]} at s = {s_:.2f}"
            T0 = T
        self.arm.place(self.q, self.close)
        return True, ""

    def goto(self, T, label, allow=frozenset(), close=None, then=()):
        """Planned joint move to a TCP pose: every IK branch nearest first, the first that is clear, that the following lines can be
        followed from (lookahead) and that the straight joint line or RRT-Connect reaches (byu-vcl collide.plan_joint_move)."""
        n0, t0 = len(self.frames), time.time()
        if close is not None:
            self.close = close
        self.sc.set_state(self.state, self.ov)
        sols = self.arm.ik_all(T, self.q)
        if not sols:
            self._step(label, t0, n0, False, "no IK solution (out of reach)")
        tried = []
        if then:
            good, rest = [], []
            for q1 in sols:
                ok, why = self.lookahead(q1, then)
                (good if ok else rest).append((q1, why))
            sols = [q for q, _ in good] + [q for q, _ in rest]
            tried += [dict(lookahead=w) for _, w in rest[:3]]
        for k, q1 in enumerate(sols):
            bad = self.c.ck.collisions(q1, self.close, allow, first=True)
            if bad:
                tried.append(dict(branch=k, why=f"goal pose hits {bad[0][1]}" if bad[0][2] != "self" else f"self-collision {bad[0][:2]}"))
                continue
            path, info = self.c.ck.plan(self.q, q1, self.close, allow, seed=k, iters=1500)
            if path is None:
                tried.append(dict(branch=k, why=info.get("reason", "no path")))
                continue
            dense = C.densify(path)
            for qa, qb in zip(dense[:-1], dense[1:]):
                self.q = qb
                self._frame(label, float(np.abs(qb - qa).max()) / T_JOINT, allow=allow, kind="plan")
            self._step(label, t0, n0, True, extra=dict(branch=k, branches=len(sols), planned=bool(info.get("planned")),
                                                       waypoints=len(path), tried=tried[:4]))
            return
        self._step(label, t0, n0, False, f"no clear branch or path: {tried[:3]}")

    def line(self, T1, label, allow=frozenset(), fine=True, step_mm=2.0, step_deg=1.5, state_fn=None, force=(0.0, 0.0, 0.0),
             close_fn=None, max_jump=0.35):
        """Cartesian straight line of the TCP to T1 (slerp in orientation); state_fn(s) -> (state updates, override updates) moves the
        machine (or a held part) along with it."""
        n0, t0 = len(self.frames), time.time()
        T0 = self.tcp()
        d = float(np.linalg.norm(T1[:3, 3] - T0[:3, 3]))
        ang = float(np.degrees(np.arccos(np.clip((np.trace(T0[:3, :3].T @ T1[:3, :3]) - 1) / 2, -1, 1))))
        n = max(1, int(math.ceil(max(d / step_mm, ang / step_deg))))
        v = V_FINE if fine else V_FREE
        for i in range(1, n + 1):
            s = i / n
            R = C.slerp(T0[:3, :3], T1[:3, :3], s)
            p = T0[:3, 3] + (T1[:3, 3] - T0[:3, 3]) * s
            if close_fn is not None:
                self.close = close_fn(s)
            sols = self.arm.ik_all(C.Tm(R, p), self.q)
            if not sols:
                self._step(label, t0, n0, False, f"no IK at s = {s:.2f} (out of reach)")
            q1 = sols[0]
            if np.abs(q1 - self.q).max() > max_jump:
                self._step(label, t0, n0, False, f"IK branch flip at s = {s:.2f} (joint jump {np.degrees(np.abs(q1 - self.q).max()):.0f} deg)")
            dt = max(d / n / v, np.abs(q1 - self.q).max() / T_JOINT, ang / n / 45.0)
            self.q = q1
            if state_fn is not None:
                st, ov = state_fn(s)
                self.state.update(st or {})
                self.ov.update(ov or {})
            self._frame(label, dt, force=force, allow=allow, kind="line", s=s)
        self._step(label, t0, n0, True, extra=dict(length_mm=round(d, 1), turn_deg=round(ang, 1)))

    def grip(self, gap, label, allow=frozenset(), n=5):
        n0, t0 = len(self.frames), time.time()
        c1 = self.arm.close_for_gap(gap)
        c0 = self.close
        for i in range(1, n + 1):
            self.close = c0 + (c1 - c0) * i / n
            self._frame(label, T_GRIP / n, allow=allow, kind="grip")
        self._step(label, t0, n0, True, extra=dict(gap_mm=round(gap, 2)))

    def machine(self, label, secs, state_fn=None, n=10, allow=None):
        """The robot holds still while the machine moves (the door drive, the latch cylinders, a release). It keeps the
        previous frame's allowances (a part still in the fingers stays allowed)."""
        n0, t0 = len(self.frames), time.time()
        if allow is None:
            allow = self.frames[-1]["allow"] if self.frames else frozenset()
        for i in range(1, n + 1):
            if state_fn is not None:
                st, ov = state_fn(i / n)
                self.state.update(st or {})
                self.ov.update(ov or {})
            self._frame(label, secs / n, allow=allow, kind="machine")
        self._step(label, t0, n0, True)

    # ---- holding machine parts
    def attach(self, names, label):
        """The robot now carries these machine parts: they become one held body that rides on the TCP."""
        T0 = self.tcp()
        Ti = C.inv(T0)
        vs, fs, n, kg = [], [], 0, 0.0
        Tw = {}
        for nm in names:
            b, p = self.sc.machine[nm]
            Tw[nm] = b.M.copy()
            v = (np.c_[b.v, np.ones(len(b.v))] @ (Ti @ b.M).T)[:, :3]
            vs.append(v)
            fs.append(b.f + n)
            n += len(v)
            kg += part_mass(p, self.c.M)
            self.sc.world.remove(nm)
        body = C.Body(f"held: {label}", np.vstack(vs), np.vstack(fs), kind="held", color="#c8a040")
        self.arm.held = (body, np.eye(4))
        self.hold = dict(names=list(names), body=body, T0=T0, Tw=Tw, kg=kg)
        self.holds.append(self.hold)
        self.hold_idx = len(self.holds) - 1
        self.payload = kg
        self.arm.place(self.q, self.close)

    def detach(self):
        """Put the carried parts back into the world where they now are (as overrides on their group poses)."""
        h = self.hold
        Tn = self.tcp()
        for nm in h["names"]:
            b, p = self.sc.machine[nm]
            Tnew = Tn @ C.inv(h["T0"]) @ h["Tw"][nm]
            Mg = C.loc_matrix(self.c.M.part_location(p, self.state))
            self.ov[nm] = Tnew @ C.inv(Mg)
            self.sc.world.add(b)
        self.arm.held = (self.wand, np.eye(4)) if self.wand is not None else None
        self.hold = None
        self.hold_idx = -1
        self.payload = 0.0
        self.sc.set_state(self.state, self.ov)

    def restore(self):
        """Put every held part back into the world (the audit and the next job start from the full scene)."""
        for h in self.holds:
            for nm in h["names"]:
                self.sc.world.add(self.sc.machine[nm][0])
        self.arm.held = None
        if self.wand is not None:
            self.sc.world.remove(self.wand.name)

    def set_wand(self, held):
        """The wand rides on the TCP, or lies in its cradle as a world body."""
        if self.wand is None:
            return
        if held:
            self.sc.world.remove(self.wand.name)
            self.arm.held = (self.wand, np.eye(4))
        else:
            if self.arm.held is not None and self.arm.held[0] is self.wand:
                self.arm.held = None
            if self.wand_T0 is not None:
                self.sc.world.add(self.wand)
                self.wand.place(self.wand_T0)


# ------------------------------------------------------------------------------------------------ the audit
def audit(job: Job, every_clear=3):
    """Re-check every frame the way byu-vcl's collide.Auditor does (round 11 rules), measure clearances, torques and stability."""
    c, sc, arm = job.c, job.sc, job.arm
    held_body = None
    rows = []
    prev_pose = {}
    baseline = {}
    worst_clear = (math.inf, None, None, None)
    peak_tau = (0.0, None, None)
    tip_min = (math.inf, None, None)
    job.restore()
    holding = -1
    for k, f in enumerate(job.frames):
        # what the robot holds at this frame: replay the job's holds (the held parts leave the world and ride on the TCP)
        if f["hold"] != holding:
            if holding >= 0:
                for nm in job.holds[holding]["names"]:
                    sc.world.add(sc.machine[nm][0])
            holding = f["hold"]
            if holding >= 0:
                for nm in job.holds[holding]["names"]:
                    sc.world.remove(nm)
                arm.held = (job.holds[holding]["body"], np.eye(4))
            else:
                arm.held = None
            prev_pose = {}
        if holding < 0:
            job.set_wand(f.get("wand", False))
        sc.set_state(f["state"], f["ov"])
        arm.place(f["q"], f["close"])
        hits = c.ck.collisions(f["q"], f["close"], f["allow"])
        coll = [(a, b, d) for a, b, d in hits]
        # movers: machine bodies that moved since the last frame, against everything else (not their own group)
        movers = []
        for nm, (b, p) in sc.machine.items():
            if nm not in sc.world.bodies:
                continue
            M_ = b.M
            moved = nm in prev_pose and not np.allclose(prev_pose[nm], M_, atol=1e-6)
            prev_pose[nm] = M_.copy()
            if not moved:
                baseline.pop(nm, None)
                continue
            if nm not in baseline:
                # contacts it had before it started moving are its baseline (a door on its hinge, a drawer in its slot)
                baseline[nm] = set()
                first = True
            else:
                first = False
            others = C.Group([o for on, o in sc.world.bodies.items() if on != nm and not
                              (on in sc.machine and sc.machine[on][1].group and sc.machine[on][1].group == p.group)])
            for x, y in C.group_hits(C.Group([b]), others):
                if first:
                    baseline[nm].add(y.name)
                    continue
                if y.name in baseline[nm]:
                    continue
                d = C.depth(x, y, upto=C.DEPTH_MM)
                if d > C.DEPTH_MM:
                    movers.append((nm, y.name, d))
            if not first:
                still = {y.name for _, y in C.group_hits(C.Group([b]), others)}
                baseline[nm] &= still
        # clearance: robot (and what it holds) to everything it may not touch
        if k % every_clear == 0 or k == len(job.frames) - 1:
            allowed = {n for kind, n in f["allow"]}
            world = C.Group([o for on, o in sc.world.bodies.items() if on not in allowed])
            robot = C.Group([b for b in arm.bodies() if b.group != "base"])
            d, a, b = C.group_distance(robot, world, margin=40.0)
            if d < worst_clear[0]:
                worst_clear = (d, a.name if a else None, b.name if b else None, k)
            f["clear"] = d
        # torques: gravity, tool, payload and the reaction of the force the robot applies
        F = np.asarray(f["force"], float)
        tau = C.static_torques(arm, f["q"], F_world=-F, payload_kg=f["payload"], tool_kg=job.tool_kg)
        pct = np.abs(tau) / np.asarray(C.UR12E["tau_lim"]) * 100.0
        j = int(np.argmax(pct))
        if pct[j] > peak_tau[0]:
            peak_tau = (float(pct[j]), j, k)
        if k % every_clear == 0 or np.linalg.norm(F) > 0:
            st = stability(job, f["q"], F, f["payload"])
            if st["factor"] < tip_min[0]:
                tip_min = (st["factor"], st, k)
        rows.append(dict(k=k, coll=[(a, b, d) for a, b, d in coll], movers=movers))
    job.restore()
    bad = [r for r in rows if r["coll"] or r["movers"]]
    return dict(frames=len(rows), frames_in_collision=len([r for r in rows if r["coll"]]),
                frames_movers=len([r for r in rows if r["movers"]]),
                first_bad=[dict(frame=r["k"], label=job.frames[r["k"]]["label"],
                                arm=[(a, b, (round(d, 1) if isinstance(d, float) else d)) for a, b, d in r["coll"][:3]],
                                movers=[(a, b, round(d, 1)) for a, b, d in r["movers"][:3]]) for r in bad[:6]],
                bad_frames=[r["k"] for r in bad],
                min_clearance_mm=(round(worst_clear[0], 1) if worst_clear[0] < math.inf else None),
                min_clearance_pair=[worst_clear[1], worst_clear[2]], min_clearance_frame=worst_clear[3],
                peak_torque_pct=round(peak_tau[0], 1), peak_torque_joint=["base", "shoulder", "elbow", "wrist 1", "wrist 2", "wrist 3"][peak_tau[1]]
                if peak_tau[1] is not None else None,
                tip=tip_min[1], tip_frame=tip_min[2])


def stability(job: Job, q, F_applied, payload_kg):
    """byu-vcl PR 318 alloy_atomize.stability(), on this cell: the force (along the applied force's line, on the robot it is the
    reaction) that tips the MiR250 + ballast + cabinet + arm about its weakest support edge, and the factor over the job's force;
    with no force, the margin of the centre of gravity inside the support rectangle."""
    arm = job.arm
    H, CH = C.MIR["H"], C.MIR["cab_h"]
    mx, my, mz = job.arm_x, C.MIR_Y, C.FLOOR_Z               # MiR-local origin: its centre on the floor
    F = arm.fk(q)
    pos = {k: (arm.base @ F[k])[:3, 3] - np.array([mx, my, mz]) for k in ("base", "shoulder", "upper_arm", "forearm", "wrist1",
                                                                            "wrist2", "wrist3", "tool0")}
    tcp = arm.tcp(q)[:3, 3] - np.array([mx, my, mz])
    items = [(MIR_MASS["mir250"], (0.0, 0.0, 120.0)), (MIR_MASS["control_box"], (0.0, 0.0, H + 150.0)),
             (MIR_MASS["cabinet"], (0.0, 0.0, H + CH / 2)), (C.BALLAST["kg"], (0.0, 0.0, H + C.BALLAST["T"] / 2)),
             (MIR_MASS["ur"] - sum(UR_LINKS), pos["base"]), (UR_LINKS[0], pos["shoulder"]),
             (UR_LINKS[1], (pos["upper_arm"] + pos["forearm"]) / 2), (UR_LINKS[2], (pos["forearm"] + pos["wrist1"]) / 2),
             (UR_LINKS[3], pos["wrist1"]), (UR_LINKS[4], pos["wrist2"]), (UR_LINKS[5], pos["wrist3"]),
             (job.tool_kg, pos["tool0"]), (payload_kg, tcp)]
    m = sum(k for k, _ in items)
    G = sum(k * np.asarray(p, float) for k, p in items) / m
    Wt = m * 9.81
    ax, ay = WHEELS
    Fn = float(np.linalg.norm(F_applied))
    Fl = -np.asarray(F_applied, float) / Fn if Fn > 1e-9 else None
    best = (math.inf, None)
    edges = {"+x": ((ax, -ay), (1, 0)), "-x": ((-ax, ay), (-1, 0)), "+y": ((ax, ay), (0, 1)), "-y": ((-ax, -ay), (0, -1))}
    cog_margin = min(ax - abs(G[0]), ay - abs(G[1]))
    for nm, (a, u) in edges.items():
        A_ = np.array([a[0], a[1], 0.0])
        u = np.array([u[0], u[1], 0.0])
        e = np.cross((0, 0, 1.0), u)
        keep = Wt * float(-(G - A_) @ u)
        if Fl is None:
            continue
        arm_F = float(np.cross(tcp - A_, Fl) @ e)
        if arm_F > 1e-6:
            t = keep / arm_F
            if t < best[0]:
                best = (t, nm)
    slide = (MU * DRIVE_SHARE * Wt / float(np.hypot(Fl[0], Fl[1]))) if (Fl is not None and np.hypot(Fl[0], Fl[1]) > 1e-6) else math.inf
    tips = best[0]
    factor = min(tips, slide) / Fn if Fn > 1e-9 else cog_margin / 100.0      # no force: margin in units of 100 mm
    return dict(mass_kg=round(m, 1), cog_mm=[round(float(x)) for x in G], cog_margin_mm=round(float(cog_margin), 0),
                force_N=round(Fn, 1), tips_at_N=(round(tips) if tips < math.inf else None), tips_about=best[1],
                slides_at_N=(round(slide) if slide < math.inf else None), factor=round(float(factor), 2))


# ------------------------------------------------------------------------------------------------ the jobs
GT = 515.0            # guard-door travel


def door_T(deg, M):
    """4x4 of the door group at `deg` (rotation about +x through the hinge axis, as lpbf_low.group_location)."""
    hy, hz = M.DOOR_HINGE
    return C.Tm(None, (0, hy, hz)) @ C.Tm(rotx(deg)) @ C.Tm(None, (0, -hy, -hz))


def allow_of(*names, kind="tool"):
    return frozenset((kind, n) for n in names)


def job_guard_door(cell: Cell, arm_x=300.0, yaw=0.0):
    """Slide the laser guard's door 515 mm open by the new bar handle, and back closed (guard lock released by the cell first)."""
    j = Job(cell, "guard_door", arm_x=arm_x)
    h = cell.name("Guard-door handle")
    door = cell.names(group="gdoor")
    al = allow_of(h, *door)
    R = rotz(yaw) @ R_of((0, 1, 0), (1, 0, 0))
    hx, hy, hz = -312.0, -318.5, 105.0
    back = -90.0 * R[:, 2]
    j.goto(T_of(R, np.array((hx, hy, hz)) + back), "to the handle", close=j.arm.close_for_gap(40.0),
           then=[(T_of(R, (hx, hy, hz)), al, None), (T_of(R, (hx + GT, hy, hz)), al, None)])
    j.line(T_of(R, (hx, hy, hz)), "in round the bar", allow=al, fine=False)
    j.grip(12.3, "close on the Ø12 bar", allow=al)
    j.line(T_of(R, (hx + GT, hy, hz)), f"slide the door {GT:.0f} mm open", allow=al, fine=False, step_mm=5.0,
           state_fn=lambda s: ({"gdoor": GT * s}, None), force=(30.0, 0, 0))
    j.grip(40.0, "let go", allow=al)
    j.line(T_of(R, np.array((hx + GT, hy, hz)) + back), "back off", allow=al, fine=False)
    return j


def job_guard_door_close(cell: Cell, arm_x=300.0, yaw=0.0):
    j = Job(cell, "guard_door_close", arm_x=arm_x, state0={"gdoor": GT})
    h = cell.name("Guard-door handle")
    door = cell.names(group="gdoor")
    al = allow_of(h, *door)
    R = rotz(yaw) @ R_of((0, 1, 0), (1, 0, 0))
    hx, hy, hz = -312.0 + GT, -318.5, 105.0
    back = -90.0 * R[:, 2]
    j.goto(T_of(R, np.array((hx, hy, hz)) + back), "to the handle", close=j.arm.close_for_gap(40.0),
           then=[(T_of(R, (hx, hy, hz)), al, None), (T_of(R, (hx - GT, hy, hz)), al, None)])
    j.line(T_of(R, (hx, hy, hz)), "in round the bar", allow=al, fine=False)
    j.grip(12.3, "close on the bar", allow=al)
    j.line(T_of(R, (hx - GT, hy, hz)), "slide it closed", allow=al, fine=False, step_mm=5.0,
           state_fn=lambda s: ({"gdoor": GT * (1 - s)}, None), force=(-30.0, 0, 0))
    j.grip(40.0, "let go", allow=al)
    j.line(T_of(R, np.array((hx - GT, hy, hz)) + back), "back off", allow=al, fine=False)
    return j


DOOR_OPEN = 95.0
# Since 2026-12-05 (decisions.md item 11) two torsion springs balance the door and a friction pack holds it (lpbf_low.DOOR_BALANCE,
# analysis/door/door_hold.py): it stays wherever it is let go, latched or not, air on or off. Moving it takes 6-14 N at the handle
# (1.1 N m of friction, +/-0.25 N m left over from the springs and gravity). Until then gravity opened it from shut and the open job
# let a damper lower it; nothing in a job now waits for the door to fall or to settle.
DOOR_PULL_DEG = 20.0     # how far the robot pulls the door by its handle; the drive takes it the rest of the way


def job_chamber_door_open(cell: Cell, arm_x=0.0, a1=DOOR_PULL_DEG, **kw):
    """Latch cylinders throw the draw latches open; the robot pulls the handle along the door's arc against the friction pack
    (15 N along the path), lets go (the door stays where it is) and backs off up and away; the door drive takes it the rest of the
    way to 95 deg. With a1 = 95 the robot opens it all the way by itself."""
    M = cell.M
    j = Job(cell, "chamber_door_open", arm_x=arm_x, state0={"gdoor": GT})
    hname = cell.name("Door handle")
    door = cell.group_names("door")
    al = allow_of(hname, *door)
    hcen = np.array([0.0, -152.0, 95.0])                 # the handle bar's centre (Ø12 along x)
    R0 = R_of((0, 1, 0), (0, 0, 1))                      # approach +y, fingers close along z on the bar
    j.machine("draw-latch cylinders throw both latches open (the door stays shut: springs and friction hold it)", 1.5)
    j.goto(T_of(R0, hcen + (0, -90, 0)), "to the door handle", close=j.arm.close_for_gap(40.0))
    j.line(T_of(R0, hcen), "in round the bar", allow=al)
    j.grip(12.3, "close on the bar", allow=al)
    Td = door_T(a1, M)
    j.line(Td @ T_of(R0, hcen), f"pull the door to {a1:.0f} deg against its friction pack", allow=al, step_deg=1.0,
           state_fn=lambda s: ({"door": a1 * s}, None), force=tuple(Td[:3, :3] @ np.array([0, -15.0, 0])))
    j.grip(40.0, f"let go: the door stays at {a1:.0f} deg", allow=al)
    Tr = Td @ T_of(R0, hcen)
    Tr1 = C.Tm(Tr[:3, :3], Tr[:3, 3] - 70.0 * Tr[:3, 2])
    j.line(Tr1, "straight off the bar", allow=al, fine=False)
    j.line(C.Tm(Tr[:3, :3], Tr1[:3, 3] + np.array([0, -40.0, 90.0])), "up and away from the door's arc", allow=al, fine=False)
    if a1 < DOOR_OPEN - 0.5:
        j.machine(f"the door drive opens it the rest of the way ({a1:.0f} -> {DOOR_OPEN:.0f} deg; flow controls set a 2 s stroke)",
                  2.0 * (DOOR_OPEN - a1) / DOOR_OPEN, n=15, state_fn=lambda s: ({"door": a1 + (DOOR_OPEN - a1) * s}, None))
    return j


def job_chamber_door_close(cell: Cell, arm_x=0.0, a_end_=8.0, tilt=20.0, **kw):
    """Kept as the record of the robot's own door close (door_close_attempt.json): it failed in all 16 combinations and the lug it
    took was dropped from the model, so it no longer runs. Since 2026-12-05 the door does not settle shut by its weight either (springs
    and friction hold it where it is let go), so a close by the arm would have to carry it all the way to shut. The door drive closes
    it (job_chamber_door_powered).
    Take the door's lift lug from the front (with the door hanging open it sticks out level from the free edge), lift the door on
    it past its balance point to ~8 deg, let go: the door settles onto its seal by its own weight; the latch cylinders pull it home."""
    M = cell.M
    j = Job(cell, "chamber_door_close", arm_x=arm_x, state0={"gdoor": GT, "door": DOOR_OPEN})
    a_end = a_end_
    lug = cell.name("Door lift lug")
    door = cell.group_names("door")
    al = allow_of(lug, *door)
    cy = cell.M.P["cy"]
    pl = np.array([-137.0, -cy - 7.5, 105.0])              # the lug's centre, door shut (x -150..-124, z 96..114, 15 thick)
    T95 = door_T(DOOR_OPEN, M)
    # grasp in the door's frame: at 95 deg the approach is level (+y world), the fingers close across the lug's 4 mm (world z)
    a_w = np.array([0.0, math.cos(math.radians(tilt)), -math.sin(math.radians(tilt))])
    a_loc = T95[:3, :3].T @ a_w
    c_loc = T95[:3, :3].T @ np.cross((1.0, 0.0, 0.0), a_w)
    G_loc = T_of(C.frame(a_loc, c_loc), pl)
    gl = 15.3
    th = [(T95 @ G_loc, al, None), (door_T(50.0, M) @ G_loc, al, j.arm.close_for_gap(gl)), (door_T(a_end, M) @ G_loc, al, j.arm.close_for_gap(gl))]
    j.goto(T95 @ G_loc @ C.Tm(None, (0, 0, -60.0)), "to the lug at the open door's free edge", close=j.arm.close_for_gap(32.0), then=th)
    j.line(T95 @ G_loc, "in round the lug", allow=al)
    j.grip(gl, "close on the lug (15 mm)", allow=al)
    n = int(round((DOOR_OPEN - a_end) / 2.0))
    for k in range(1, n + 1):
        a0 = DOOR_OPEN + (a_end - DOOR_OPEN) * (k - 1) / n
        a1 = DOOR_OPEN + (a_end - DOOR_OPEN) * k / n
        Tk = door_T(a1, M) @ G_loc
        F = door_T(a1, M)[:3, :3] @ np.array([0, 0, 12.0])
        j.line(Tk, "lift the door on its lug", allow=al, step_deg=1.0,
               state_fn=lambda s, a0=a0, a1=a1: ({"door": a0 + (a1 - a0) * s}, None), force=tuple(F))
    j.grip(32.0, "let go short of shut (the door settles by its weight)", allow=al)
    T_end = door_T(a_end, M) @ G_loc
    j.line(T_end @ C.Tm(None, (0, 0, -60.0)), "back off", allow=al, fine=False)
    j.machine("the door settles onto its seal; the latch cylinders pull it home", 2.5, n=8,
              state_fn=lambda s: ({"door": a_end * (1 - s)}, None))
    return j


def job_chamber_door_powered(cell: Cell, arm_x=0.0, **kw):
    """The fix for closing: the door's rotary actuator lifts it from 95 deg to shut in 2 s, against the friction pack (it needs at most
    1.5 N m; 2.2 N m at 0.6 MPa), while the robot waits at its stow pose over the MiR (the movers check sees the door's sweep against
    everything, the parked arm included); then the latch cylinders."""
    j = Job(cell, "chamber_door_powered", arm_x=arm_x, state0={"gdoor": GT, "door": DOOR_OPEN})
    j.machine("the door actuator closes the door (95 -> 0 deg)", 2.0, n=24, state_fn=lambda s: ({"door": DOOR_OPEN * (1 - s)}, None))
    j.machine("latch cylinders throw both latches shut", 1.5)
    return j


def job_drawer(cell: Cell, arm_x=0.0, **kw):
    """Turn both wing heads 90 deg (unlock), pull the drawer out by its tab and on out of the lid (it goes to the MiR's rack: the
    robot swaps the whole drawer with a spare whose cover slide is clean), push it back in, turn the wings back (the cams pull it
    onto its O-ring)."""
    j = Job(cell, "drawer", arm_x=arm_x, state0={"gdoor": GT, "door": DOOR_OPEN})
    dr = cell.group_names("drawer")
    wl, wr = cell.name("wing head, left"), cell.name("wing head, right")
    tab = cell.name("Cover-slide drawer (6061")
    Rw = R_of((0, 1, 0), (0, 0, 1))                       # approach +y, fingers close along z across the 4 mm wing
    zq, yh = 128.0, -141.0                                  # TCP 14.5 mm in front of the wing: the pads' tips stop 3 mm short of the front plate
    turned = {}

    def wings_at(d, lift=0.0):
        """Overrides for the wings already turned, riding with the drawer pulled d (mm, negative out) and lifted."""
        out = {}
        for nm_, (x_, deg_) in turned.items():
            q_ = np.array([x_, yh + d, zq + lift])
            out[nm_] = C.Tm(None, (0, 0, lift)) @ C.Tm(None, q_) @ C.Tm(C.rot((0, 1, 0), deg_)) @ C.Tm(None, -q_) @ C.Tm(None, (0, 0, -lift)) \
                if lift else C.Tm(None, q_) @ C.Tm(C.rot((0, 1, 0), deg_)) @ C.Tm(None, -q_)
        return out
    for nm, x in ((wl, -51.0), (wr, 51.0)):
        alw = allow_of(nm, *dr)
        p = np.array([x, yh, zq])
        Rot_ = C.Tm(None, p) @ C.Tm(C.rot((0, 1, 0), 90.0)) @ C.Tm(None, -p)
        j.goto(T_of(Rw, p + (0, -80, 0)), f"to the {('left' if x < 0 else 'right')} wing", close=j.arm.close_for_gap(16.0),
               then=[(T_of(Rw, p), alw, None), (Rot_ @ T_of(Rw, p), alw, j.arm.close_for_gap(4.3))])
        j.line(T_of(Rw, p), "round the wing", allow=alw)
        j.grip(4.3, "close across the wing", allow=alw)
        Rot = C.Tm(None, p) @ C.Tm(C.rot((0, 1, 0), 90.0)) @ C.Tm(None, -p)

        def stw(s, nm=nm, p=p):
            Tw = C.Tm(None, p) @ C.Tm(C.rot((0, 1, 0), 90.0 * s)) @ C.Tm(None, -p)
            return None, {nm: Tw}
        j.line(Rot @ T_of(Rw, p), "turn it 90 deg (cam off)", allow=alw, step_deg=3.0, state_fn=stw, force=(0, 0, 0))
        turned[nm] = (x, 90.0)
        j.grip(16.0, "let go", allow=alw)
        j.line(Rot @ T_of(Rw, p + (0, -80, 0)), "back off", allow=alw, fine=False)
    # the tab: grip the outer faces of its two side posts (x +/-20)
    Rt = R_of((0, 1, 0), (1, 0, 0))
    pt = np.array([0.0, -143.0, 128.0])                     # the pads' tips stop 3-5 mm short of the drawer's front plate
    alt = allow_of(*dr)
    j.goto(T_of(Rt, pt + (0, -80, 0)), "to the pull tab", close=j.arm.close_for_gap(56.0),
           then=[(T_of(Rt, pt), alt, None), (T_of(Rt, pt + (0, -175, 0)), alt, j.arm.close_for_gap(40.3))])
    j.line(T_of(Rt, pt), "round the tab's posts", allow=alt)
    j.grip(40.3, "close on the posts", allow=alt)
    soft = frozenset(("soft", n) for n in cell.names("Drawer O-ring"))
    j.line(T_of(Rt, pt + (0, -120, 0)), "pull 120 mm (O-ring breakaway ~20 N)", allow=alt | soft, step_mm=4.0,
           state_fn=lambda s: ({"drawer": -120.0 * s}, wings_at(-120.0 * s)), force=(0, -20.0, 0))
    j.line(T_of(Rt, pt + (0, -175, 0)), "on out of the lid", allow=alt | soft, step_mm=4.0,
           state_fn=lambda s: ({"drawer": -120.0 - 55.0 * s}, wings_at(-120.0 - 55.0 * s)), force=(0, -5.0, 0))

    def carry(s):
        d, up = -175.0 - 105.0 * s, 40.0 * s
        ov = {n: C.Tm(None, (0, 0, up)) for n in dr}
        for n_, T_ in wings_at(d).items():
            ov[n_] = C.Tm(None, (0, 0, up)) @ T_
        return {"drawer": d}, ov
    j.line(T_of(Rt, pt + (0, -195, 40)), "lift it clear of the lid (on to the MiR's drawer rack)", allow=alt, fine=False,
           state_fn=lambda s: carry(s * 20.0 / 105.0) if False else ({"drawer": -175.0 - 20.0 * s}, {**{n: C.Tm(None, (0, 0, 40.0 * s)) for n in dr},
                                                                     **{n_: C.Tm(None, (0, 0, 40.0 * s)) @ T_ for n_, T_ in wings_at(-175.0 - 20.0 * s).items()}}))
    # the spare goes in the same way back: the frames above, reversed (same poses, so the same audit), then the wings back
    return j


def job_plate(cell: Cell, mode="drawbar", arm_x=0.0, **kw):
    """Take the build plate out through the open door with the plate fingers and bring it out (the new plate goes in on the same
    path, reversed). mode "drawbar": the machine's release cylinder opens the ball lock and the plate lifts straight off;
    "bayonet": skew -30 deg with open fingers, grip, twist 60 deg, lift."""
    M = cell.M
    rect = M.MP.MODULES[cell.module].get("shape") == "rect"
    # D8 (2026-12-09): B3's 112 x 51 mm plate is taken by its two ends with the B3 plate fingers (eoat.B3_PLATE_FINGERS), across its
    # 112 mm; its pull stud has no lugs, so it lifts straight out of the four detent plungers (no drawbar stand-in, no twist)
    caps = E.plate_finger_spec(E.B3_PLATE_FINGERS) if rect else E.plate_finger_spec()
    j = Job(cell, f"plate_{mode}", arm_x=arm_x, caps=caps, state0={"gdoor": GT, "door": DOOR_OPEN, "piston": M.MP.Z_P_MAX})
    plate = cell.name("Build plate")
    wiper = cell.name("Plate rim wiper")
    block = cell.name("Heater block")
    held = [plate, wiper]
    # with the monitoring hardware (PR 281) the AE waveguide's domed head rests on the plate's spigot on its spring, as the plate rests
    # on the block: a designed contact. Not in the default model (2026-12-05). B3's detent balls ride over the pull stud as it leaves
    fix = [block, cell.name("Build module")] + cell.names("AE waveguide") + cell.names("Plate detent plungers")
    # B3's four detent balls are spring plungers (McMaster 85015A47, 1 mm travel): soft parts the stud pushes 0.55 mm back into their
    # bodies, as the blade cartridge's plungers are for its holder (empty for the round modules)
    al = allow_of(*held, *fix) | allow_of(*fix, kind="held") | frozenset(("soft", n) for n in cell.names("Plate detent plungers"))
    pd = M.MP.MODULES[cell.module]["plate_xy"][0] if rect else M.MP.MODULES[cell.module]["plate_d"]
    zg = 2.5                                             # groove centre at exchange height (+8): z 1..4
    R = R_of((0, 1, 0), (1, 0, 0))
    open_gap = pd + 6.0
    j.goto(T_of(R, (0, -260, zg + 9.5)), "to the door (lips 9.5 mm up, over the 8 mm sill)", close=j.arm.close_for_gap(open_gap),
           then=[(T_of(R, (0, 0, zg + 9.5)), al, None), (T_of(R, (0, 0, zg)), al, None), (T_of(R, (0, -300, zg + 20.0)), al, None)])
    j.line(T_of(R, (0, 0, zg + 9.5)), "in over the sill, the plate between the blades", allow=al, step_mm=3.0)
    j.line(T_of(R, (0, 0, zg)), "down beside the plate to the groove", allow=al, step_mm=1.0)
    if mode == "bayonet":
        # 60 deg in two 30 deg twists with a regrasp: one 60 deg twist (-30 -> +30) swings the blades into the door opening's sides
        for k in range(2):
            j.line(C.Tm(rotz(-15.0)) @ T_of(R, (0, 0, zg)), "skew -15 deg about the plate's axis (fingers open)", allow=al, step_deg=2.0)
            j.grip(pd - 3.0 + 0.1, "close the lips into the rim groove", allow=al)
            j.attach(held, "build plate")
            j.line(j.moved(R=rotz(30.0), about=(0, 0, 0)), f"twist the plate 30 deg ({'half' if k == 0 else 'lugs at their slots'})",
                   allow=al, step_deg=2.0, force=(0, 0, 0))
            if k == 0:
                j.detach()
                j.grip(pd + 6.0, "open", allow=al)
        j.line(j.moved((0, 0, 20.0)), "lift 20 mm off the block", allow=al, step_mm=1.0, force=(0, 0, 5.0))
        j.line(j.moved(R=rotz(-15.0), about=(0, 0, 0)), "turn back square", allow=al, step_deg=2.0)
    elif rect:
        j.grip(pd - 3.0 + 0.1, "close the lips into the rim groove at the plate's two ends", allow=al)
        j.attach(held, "build plate")
        j.line(j.moved((0, 0, 20.0)), "lift 20 mm: the pull stud's neck past the four detent balls (~50-60 N)", allow=al, step_mm=1.0,
               force=(0, 0, 60.0))
    else:
        # the drawbar is not drawn yet (patch request): the drawn plate stands in for it turned 60 deg, its bayonet lugs in their
        # entry slots, so it lifts straight off as a pull stud would
        j.ov.update({n: C.Tm(rotz(60.0)) for n in held})
        j.sc.set_state(j.state, j.ov)
        j.grip(pd - 3.0 + 0.1, "close the lips into the rim groove", allow=al)
        j.machine("release cylinder pushes the drawbar: ball lock open", 1.0)
        j.attach(held, "build plate")
        j.line(j.moved((0, 0, 20.0)), "lift 20 mm: pull stud out of the ball lock", allow=al, step_mm=1.0, force=(0, 0, 5.0))
    j.line(j.moved((0, -300.0, 0)), "out over the sill and the open door", allow=al, step_mm=3.0)
    j.line(j.moved((0, -30.0, 100.0)), "up clear of the machine (to the MiR's plate rack)", allow=al, fine=False)
    return j


def job_reservoir(cell: Cell, arm_x=-90.0, roll=0.0, **kw):
    """Pull the reservoir off the dock (40 N over its three detents) by its handle fin with the plate fingers, and carry it out of
    the optics bridge's slot to the front; the full one goes in the same way back."""
    caps = E.plate_finger_spec(E.RESERVOIR_FINGERS)
    j = Job(cell, "reservoir", arm_x=arm_x, caps=caps, state0={"gdoor": GT})
    res = cell.group_names("cartridge")
    lid = cell.name("lid with robot handle")
    al = allow_of(*res)
    xd = cell.M.P["x_dose"]
    R = R_of((0, 1, 0), (1, 0, 0)) @ C.rot((0, 0, 1), roll)      # roll 180: the caps' step goes up, the camera is underneath
    # lips on the pull tab (2026-11-23: the handle fin carried forward to y -100, z 248..258, 8 mm thick), 50-65 mm in front of the
    # enclosed beam tube (y >= -35.25) instead of under it; the same grip a hand uses (operations.md U1.1)
    p = np.array([xd, -84.0, 252.0 if roll == 0 else 255.0])
    j.goto(T_of(R, p + (0, -230, 0)), "to the reservoir's pull tab, in front of the bridge slot", close=j.arm.close_for_gap(16.0),
           then=[(T_of(R, p), al, None), (T_of(R, p + (0, -330, 0)), al, j.arm.close_for_gap(8.1))])
    j.line(T_of(R, p), "in along the slot, the blades either side of the fin", allow=al, step_mm=3.0)
    j.grip(8.1, "close on the fin", allow=al)
    j.attach(res, "reservoir")
    dock = allow_of(*cell.names("Dovetail rails"), *cell.names("Metering base"), *cell.names("Load cell"), kind="held") | \
        frozenset(("soft", n) for n in cell.names("dock-face O-ring"))
    j.line(j.moved((0, -125.0, 0)), "pull 125 mm off the dock (40 N over the detents)", allow=dock | al, step_mm=3.0, force=(0, -40.0, 0))
    j.line(j.moved((0, -205.0, 0)), "carry it out of the bridge slot and the guard", allow=al, step_mm=4.0)
    j.line(j.moved((0, -30.0, -60.0)), "lower it towards the MiR's rack", allow=al, fine=False)
    return j


def job_blade(cell: Cell, arm_x=0.0, brush=False, **kw):
    """Drive the recoater to the middle, take the blade cartridge (holder + blade) by its fin with the plate fingers, pull it 10 mm
    out of the arm's pocket (two ball plungers, 40 N), lift 12 mm over the sill and out through the door.
    brush=True (2026-12-06, powder-recovery.md): the brush cartridge, on a model built with LPBF_BRUSH=1. Same pocket, dowels,
    plungers and fin; its strips run back to y 78, under the arm, so it is pulled 27 mm before the lift (their back ends then
    stand at y 51, in front of the arm's face at y 53, and their front ends 2 mm short of the front wall), its bristles sliding
    on the floor."""
    caps = E.plate_finger_spec()
    off = 106.0
    has_brush = bool(cell.names("Brush holder"))
    if brush != has_brush:
        raise Fail("the brush cartridge is drawn only with LPBF_BRUSH=1 (and the blade cartridge only without it)")
    j = Job(cell, "brush_cartridge" if brush else "blade_cartridge", arm_x=arm_x, caps=caps,
            state0={"gdoor": GT, "door": DOOR_OPEN, "recoater": off, "piston": -2.0})
    fin = cell.name("Blade-cartridge grip fin")
    if brush:
        holder = cell.name("Brush holder")
        held = [holder, fin] + cell.names("Recoater brush strips") + cell.names("Recoater brush bristles") + cell.names("Brush-strip screws")
        pull = 27.0
    else:
        holder = cell.name("Blade holder")
        blade = cell.name("HSS recoater blade")
        held = [holder, blade, fin] + cell.names("Blade screws")
        pull = 10.0
    al = allow_of(*held, cell.name("Recoater arm"))
    R = R_of((0, 1, 0), (1, 0, 0))
    p = np.array([0.0, -71.0, 22.0])                      # lips on the fin (x -2..2 with the recoater at +106, y -73..-53, z 18..34)
    j.goto(T_of(R, p + (0, -230, 0)), "to the door", close=j.arm.close_for_gap(12.0),
           then=[(T_of(R, p), al, None), (T_of(R, p + (0, -290 - pull, 12)), al, j.arm.close_for_gap(4.1))])
    j.line(T_of(R, p), "in over the sill, blades either side of the fin", allow=al, step_mm=3.0)
    j.grip(4.1, "close on the fin", allow=al)
    j.attach(held, "brush cartridge" if brush else "blade cartridge")
    # 2026-11-23: the cartridge sits on two Ø3 dowels in the pocket's back wall and two M6 ball plungers in its side walls (joints.py
    # blade_cartridge); the holder slides off the dowels along their axis and the balls ride out of their 0.8 mm dimples.
    # 2026-11-25 (round 6): the plungers are soft parts for the held cartridge, as the seals a part slides over are. Each Ø3.5 ball stands
    # 0.8 mm proud into its dimple and has 1 mm of travel (McMaster 85015A47), so it is pushed back into its body as the holder slides;
    # the bodies stop 0.2 mm short of the holder's sides. Drawn rigid, the balls pinch the holder from both sides, and no single
    # translation frees a part pinched from both sides, so the sampled depth read 3.0 mm on three frames of the pull.
    # (2026-12-09: the port insert's top is flush with the floor's inside the port, so the bristles slide over it as over the floor)
    alh = al | allow_of(cell.name("Recoater arm"), cell.name("Recoater carriage block"), *cell.names("Chamber floor plate"),
                        *cell.names("Port insert"), *cell.names("Build module"), *cell.names("Process chamber body"), *cell.names("Blade-cartridge dowels"),
                        *cell.names("Build plate"), kind="held") | frozenset(("soft", n) for n in cell.names("Blade-cartridge ball plungers"))
    what = "the strips' back ends out from under the arm, the bristles sliding on the floor" if brush else "off the dowels"
    j.line(j.moved((0, -pull, 0)), f"pull {pull:.0f} mm out of the arm's pocket (40 N over the plungers, {what})", allow=alh, step_mm=1.0,
           force=(0, -40.0, 0))
    j.line(j.moved((0, 0, 12.0)), "lift 12 mm (the bristles over the sill)" if brush else "lift 12 mm (the blade's edge over the sill)", allow=alh, step_mm=1.0)
    j.line(j.moved((0, -290.0, 0)), "out through the door", allow=al, step_mm=3.0)
    j.line(j.moved((0, -30.0, 88.0)), "up clear (to the MiR's tool rack)", allow=al, fine=False)
    return j


def job_module(cell: Cell, arm_x=0.0, tilt=0.0, roll=0.0, lift=66.0, soft_floor=False, **kw):
    """Release the module (its clamps, see robot-ops.md) and the Z arm, then carry the module by the grip block on its handle along the
    model's own extraction path (MODULE_PATH: down 40, forward under the plenum, up under the hinges, up to +4), lift it `lift` mm clear of
    the chamber floor's front edge, and bring it out over the guard sill. The grip block (MP.MODULE_GRIP, 2026-11-22) is in front of the
    door's hinge knuckles at the same place on S25, M50 and L75: the gripper comes in level from the front and its pads close on the
    block's 40 mm web, between the two flanges that take the pull and the push."""
    M = cell.M
    G = M.MP.MODULE_GRIP
    st0 = {"zstage": M.MP.ZSTAGE_RELEASE, "gdoor": GT}
    j = Job(cell, "module_swap", arm_x=arm_x, state0=st0)
    mod = cell.names(group="module")
    pis = [n for n, (b, p) in cell.sc.machine.items() if "in_module" in p.tags]
    held = sorted(set(mod) | set(pis))
    pg = np.array([0.0, (G["y0"] + G["y1"]) / 2, sum(G["z_web"]) / 2])
    a = np.array([0.0, math.cos(math.radians(tilt)), -math.sin(math.radians(tilt))])
    R = R_of(a, (1, 0, 0)) @ C.rot((0, 0, 1), roll)
    al = allow_of(*held)
    web = G["web_w"]
    # round 6: two SCHUNK NSE-HT mini 88-20 zero-point modules hold the module (no screws). Release air (6 bar) opens both; the Z arm
    # drops off the rod end. The cell's valve does it: the robot only waits
    j.machine("release air opens both zero-point clamps; the Z arm drops 45 mm off the rod end", 2.0)
    path = [np.array(q) for q in M.MOTION["module"]["path"]]       # the module's own path (B3's since D8: MODULE_PATH_B3)
    k_up = max(i for i, q in enumerate(path) if q[2] > 0.0)          # the last waypoint the model's path rises to (y -190, z +4)
    path = path[:k_up + 1] + [path[k_up] + (0, 0, lift), path[-1] + (0, 0, lift)]
    j.goto(T_of(R, pg - a * 90), "to the module's grip block, in front of the door", close=j.arm.close_for_gap(web + 20.0),
           then=[(T_of(R, pg), al, None)] + [(T_of(R, pg + q_), al, j.arm.close_for_gap(web + 0.3)) for q_ in path[1:]])
    j.line(T_of(R, pg), "in level round the grip block's web", allow=al)
    j.grip(web + 0.3, "close on the 40 mm web, between the flanges", allow=al)
    j.attach(held, "build module")
    # the module's own fixtures for the first 40 mm: the floor plate's port (since the frame + floor-plate split the port is in the
    # floor plate, not the body), the screw inserts, the module-present sensor 0.3 mm beside the flange tab; the spigot O-ring and the
    # dowel and diamond pin (a slip fit drawn line on line, so the meshes coincide) are soft, as the seals a part slides over. The floor
    # plate was soft too in rounds 4-5 (soft_floor=True restores that); since round 6 it is a fixture under the 1.5 mm rule, as the spigot
    # leaves its port (0.1 mm radial fit) straight down. The floor plate is tessellated at 0.05 mm (it was 0.4 mm, which put the Ø96
    # port's chords 0.3 mm into the spigot's 0.1 mm fit). Round 6: the zero-point clamping modules are the module's fixtures for the drop
    # too (their pins leave the bores straight down, 0.2 mm radial clearance); the round-5 model's captive M6 and their floor inserts are
    # gone (the names match nothing now). 2026-12-09 (tensile-bars.md §10.3): the Ø96 H7 bore and its 2-238 seat moved from the floor
    # plate into the port insert, which fills the floor's 119 x 100 port for every round module, so the insert is a fixture of the drop
    # too (tessellated at 0.05 mm, as the floor plate); without it the spigot's 0.1 mm fit read as 6 frames of contact
    fixtures = allow_of(*cell.names("Process chamber body"), *cell.names("Chamber floor plate"), *cell.names("Port insert"),
                        *cell.names("helical inserts"),
                        *cell.names("Helical inserts for the module"), *cell.names("Module-present sensor"),
                        *cell.names("Zero-point clamping modules"), kind="held") | \
        frozenset(("soft", n) for n in cell.names("Spigot O-ring") + cell.names("Locating dowel") + cell.names("Helical inserts for the module") +
                  (cell.names("Chamber floor plate") if soft_floor else []))
    # round 6 (2026-11-25): the path runs from where the pads' centre is once they have closed. Closing from 60 to 40.3 mm moves it
    # 3.6 mm along the approach, so the old absolute waypoints (from the open-gripper grasp point) dragged the module 3.6 mm sideways
    # during the 40 mm drop, with its spigot and zero-point pins still in their bores; the soft floor plate hid it until the pins came
    p0 = j.tcp()[:3, 3].copy()
    for k, (pa, pb) in enumerate(zip(path[:-1], path[1:])):
        F = (0, 0, -158.0) if k == 0 else (0, 0, 0)       # the first 40 mm: the 2-238 O-ring's 132 N plus the module's weight
        lab = "lift clear of the floor's front edge" if k == len(path) - 3 else "out over the guard sill" if k == len(path) - 2 else "module path"
        j.line(T_of(R, p0 + pb), f"{lab} {tuple(int(v) for v in pa)} -> {tuple(int(v) for v in pb)}",
               allow=(al | fixtures) if k == 0 else al, step_mm=3.0, force=F)
    j.line(T_of(R, p0 + path[-1] + (0, -60, 60)), "up and out (to the MiR's module rack)", allow=al, fine=False)
    return j


def grip_block(cell: Cell, name, depth=30.0):
    """The I-section grip block at the front end of a grip fin (the module's MODULE_GRIP pattern): from the part's own mesh, the web's
    x span (sectioned at the block's mid-height), the block's z span and front face. Returns (grasp point, web width, (z0, z1))."""
    import trimesh
    b, p = cell.sc.machine[name]
    v = (np.c_[b.v, np.ones(len(b.v))] @ b.M.T)[:, :3]
    yf = float(v[:, 1].min())
    blk = v[v[:, 1] <= yf + depth + 0.5]
    z0, z1 = float(blk[:, 2].min()), float(blk[:, 2].max())
    zc = (z0 + z1) / 2
    sec = trimesh.Trimesh(v, b.f, process=False).section(plane_origin=(0, 0, zc), plane_normal=(0, 0, 1))
    pts = np.asarray(sec.vertices)
    pts = pts[pts[:, 1] <= yf + depth + 0.5]
    x0, x1 = float(pts[:, 0].min()), float(pts[:, 0].max())
    return np.array([(x0 + x1) / 2, yf + depth / 2, zc]), x1 - x0, (z0, z1)


def job_overflow(cell: Cell, arm_x=-200.0, lift=60.0, roll=0.0, tilt=0.0, yaw=0.0, **kw):
    """The overflow bin (2026-12-06, lpbf_low.BIN; the jar and its toggle clamp until then). The bin hangs under the floor on two
    cam shafts, each with a crank and a revolving grip on its front end. The robot takes a grip between the tips of its pads,
    pads one above the other, and carries it round the half circle (arm pointing in, down, out) without turning its wrist: the
    right crank first, because while it points in it is beside the left one, where the fingertips have to be. (Two L-handles
    turned with the wrist on the shaft's axis were drawn first. On the right the fingers reach 66 mm either side of the tool's
    axis and the guard's opening edge and the front-right optics post are 58 mm from the shaft; on the left every posture of
    the arm met the guard door's handle, the VLM's tray or its skin from the cart position the bin is carried out from.) The
    lobes drop and the bin settles 3 mm. The robot then takes the bin's grip block (under the chamber's front edge,
    y -104..-74) level from the front, slides the bin straight out over the shafts until its back end is 10 mm in front of the
    door's hinge knuckles, lifts it `lift` mm, carries it out over the guard sill and up to the MiR's rack. The chamber door is
    shut for all of it (state0; if it was left open, chamber_door_powered shuts it first). A clean bin goes in the same way
    back; to clamp it the left crank is turned first and the right one last. The cart stands left of the opening (arm_x < 0):
    from the right the forearm's wrist end is where the open guard door's handle is (x 197..209, y -324..-272, z 40..170) once
    the gripper is as deep as the left crank or the grip block. `yaw` brings the tool to the left crank from the front-left
    (the pads stay level, so the grip still lies between them); from the left of the opening it is not needed."""
    M = cell.M
    B = M.BIN
    fin = cell.name("Overflow bin grip fin")
    held = cell.group_names("bin")
    shafts, lobes = cell.names("Overflow bin cam shafts"), cell.names("Overflow bin cam lobes")
    j = Job(cell, "overflow_bin", arm_x=arm_x, state0={"gdoor": GT, "door": 0.0})
    # each crank: the grip between the pads' tips, pads one above the other (28 mm wide in x), the fingertips' front ends 0.5 mm
    # in front of the crank's arm; round the half circle in 15 degree chords, the wrist's orientation fixed
    K = B["crank"]
    zs = B["shaft_z"]
    F_CRANK = 70.0        # N at the grip, along the crank's path: 1.05 N m on a 15 mm arm, the highest case in analysis/out/mech/overflow_bin.md
    cranks = []
    for side, xs_, ye_, sg_, grp_ in (("right", B["shaft_x"][1], B["shaft_y_right"], -1.0, "bincrank"), ("left", B["shaft_x"][0], B["shaft_y"][0], 1.0, "bincrankl")):
        crank, kgrip = cell.name(f"Overflow bin cam crank, {side}"), cell.name(f"Overflow bin crank grip, {side}")
        cranks += [crank, kgrip]
        alk = allow_of(crank, kgrip, *shafts)
        yt = ye_ - 0.5 - 19.1
        psi = math.radians(yaw if side == "left" else 0.0)
        av = np.array([math.sin(psi), math.cos(psi), 0.0])    # the tool's approach direction
        Rz = R_of(tuple(av), (0, 0, 1))

        def pk(deg, xs_=xs_, yt=yt, sg_=sg_):             # the grip's center with the crank deg from "in", going down first
            return np.array([xs_ + sg_ * K["r"] * math.cos(math.radians(deg)), yt, zs - K["r"] * math.sin(math.radians(deg))])
        where = "in front of the door balance" if side == "right" else "under the floor's front edge, the right crank pointing out"
        j.goto(T_of(Rz, pk(0.0) - 60.0 * av), f"to the {side} shaft's crank, {where}", close=j.arm.close_for_gap(K["grip_d"] + 10.0),
               then=[(T_of(Rz, pk(0.0)), alk, None)])     # the lookahead cannot turn the crank, so it stops at the grip
        j.line(T_of(Rz, pk(0.0)), f"round the {side} crank's grip", allow=alk)
        j.grip(K["grip_d"] + 0.2, "close on the grip", allow=alk)
        for k in range(1, 13):
            a0_, a1_ = 15.0 * (k - 1), 15.0 * k
            j.line(T_of(Rz, pk(a1_)), f"carry the {side} crank half a turn, in - down - out (70 N at the grip, the highest case in overflow_bin.md)" if k == 1 else f"{side} crank: half a turn",
                   allow=alk, step_mm=1.0,
                   state_fn=lambda s, a0_=a0_, a1_=a1_, grp_=grp_, sg_=sg_: ({grp_: sg_ * (a0_ + (a1_ - a0_) * s)}, None),
                   force=(-sg_ * F_CRANK * math.sin(math.radians(a1_)), 0.0, -F_CRANK * math.cos(math.radians(a1_))))
        j.grip(K["grip_d"] + 10.0, "let go", allow=alk)
        j.line(T_of(Rz, pk(180.0) - 60.0 * av), "back off", allow=alk, fine=False)
    # the lobes are down: the bin settles 3 mm off its O-ring onto the lobes' low sides (each turn really lowers its own side; drawn as one move)
    j.machine("the bin settles 3 mm off its O-ring onto the lobes' low sides", 1.0,
              state_fn=lambda s: ({"bincam": -B["lift"] * s, "bin": B["lift"] * s}, None), n=3, allow=frozenset())
    j.sc.set_state(j.state, j.ov)
    pg, web, (zb0, zb1) = grip_block(cell, fin)
    a = np.array([0.0, math.cos(math.radians(tilt)), -math.sin(math.radians(tilt))])
    R = R_of(a, (1, 0, 0)) @ C.rot((0, 0, 1), roll)
    al = allow_of(*held)
    j.note = f"grip block web {web:.1f} mm at ({pg[0]:.1f}, {pg[1]:.1f}, {pg[2]:.1f}), z {zb0:.0f}..{zb1:.0f}"
    # open only 6 mm wider than the web: the right fingertip passes 4 mm inside the front-right leg
    j.goto(T_of(R, pg - a * 110), "to the bin's grip block, under the chamber's front edge", close=j.arm.close_for_gap(web + 6.0),
           then=[(T_of(R, pg), al, None)])
    j.line(T_of(R, pg), "in level round the block's web, under the two cranks", allow=al)
    j.grip(web + 0.3, f"close on the {web:.0f} mm web, between the flanges", allow=al)
    j.attach(held, "overflow bin + grip fin")
    # the bin's own fixtures while it slides: the shafts and lobes its rails lie on, the turned-out cranks the rails pass over
    fixtures = allow_of(*shafts, *lobes, *cranks, *cell.names("Overflow bin shaft retaining"),
                        *cell.names("Overflow-bin present"), kind="held")
    bb = np.array([cell.sc.machine[n][0].box() for n in held])
    y_back = float(bb[:, 1, 1].max())
    kn = cell.sc.machine[cell.name("Door hinge knuckles")][0].box()
    L = float(y_back - kn[0][1] + 10.0)
    j.line(j.moved((0, -L, 0)), f"straight out {L:.0f} mm over the two shafts, under the floor's front edge and the hinge knuckles", allow=al | fixtures,
           step_mm=3.0, force=(0, -3.0, 0))
    j.line(j.moved((0, 0, lift)), f"lift {lift:.0f} mm, the bin in front of the hinge knuckles", allow=al, step_mm=3.0)
    out = float(y_back - L - (-265.0)) + 30.0             # until the bin's back end is 30 mm in front of the guard's front face
    j.line(j.moved((0, -out, 0)), f"out {out:.0f} mm over the guard sill", allow=al, step_mm=3.0)
    j.line(j.moved((0, -60.0, 60.0)), "up and out (to the MiR's bin rack)", allow=al, fine=False)
    return j


def job_vacuum(cell: Cell, arm_x=0.0, **kw):
    """Chamber cleaning with the ATEX vacuum's wand: in through the open door, the crevice tool 3 mm over the floor in four lanes
    across the chamber, out again (byu-vcl PR 318's atom_vacuum: the arm stays outside, only the wand goes in). Since 2026-12-06
    the first lane is the band along the front wall (y -80), which the recoater's brush cartridge does not sweep (its strips end
    at y -66; powder-recovery.md); the other three are the lanes the job had, for the plate-exchange spill and a floor with no
    brush pass."""
    M = cell.M
    j = Job(cell, "vacuum_clean", arm_x=arm_x, wand=False, state0={"gdoor": GT, "door": DOOR_OPEN, "piston": 0.0})
    (v, f), tip = E.wand_mesh()
    j.wand = C.Body("wand (ATEX vacuum wand, collar, crevice tool)", v, f, kind="held", color="#30343a")
    j.wand_tip = tip
    # the wand lies in its cradle on the MiR's cabinet top, along y, fin up: TCP over the fin, pointing down, fingers across it
    top = C.FLOOR_Z + C.MIR["H"] + C.MIR["cab_h"]
    wx = j.arm_x - 260.0
    # the wand lies in its cradle pointing at the VLM (+y), its axis 39 mm over the cabinet top, the fin up; the gripper takes the fin
    # level from behind, as it will hold it in the chamber (tool z +y, tool y down, fingers across the fin)
    Rc = R_of((0, 1, 0), (1, 0, 0))
    p_fin = np.array([wx, C.MIR_Y, top + 75.0 + E.WAND["axis_y"]])
    Tcr = T_of(Rc, p_fin)
    j.sc.world.add(j.wand)
    j.wand.place(Tcr)
    j.wand_T0 = Tcr
    j.goto(Tcr @ C.Tm(None, (0, 0, -70.0)), "to the wand in its cradle", close=j.arm.close_for_gap(40.0),
           allow=allow_of(j.wand.name), then=[(Tcr, allow_of(j.wand.name), None)])
    j.line(Tcr, "in round the wand's fin", fine=False, allow=allow_of(j.wand.name))
    j.grip(30.3, "close on the fin (30 mm)", allow=allow_of(j.wand.name))
    j.sc.world.remove(j.wand.name)
    # the wand's mesh is in the TCP frame of the grip, so it simply rides on the TCP from here on
    j.wand_held_from = len(j.frames)
    j.arm.held = (j.wand, np.eye(4))
    j.tool_kg += E.WAND["mass_kg"]
    j.line(C.Tm(Tcr[:3, :3], Tcr[:3, 3] + np.array([0, 0, 80.0])), "lift it out of the cradle", fine=False,
           allow=allow_of(*[n for n in j.sc.world.bodies if n.startswith("MiR250 wand cradle")], kind="held"))
    tip = j.wand_tip                                     # in the TCP frame
    beta = 0.0                                           # the wand level, 30 mm over the floor
    a = np.array([0.0, math.cos(math.radians(beta)), -math.sin(math.radians(beta))])
    R = R_of(a, (1, 0, 0))

    def T_for(tip_world, yaw=0.0):
        Rw = rotz(yaw) @ R
        return C.Tm(Rw, np.asarray(tip_world, float) - Rw @ tip)
    # x >= -60: the dose chute hangs 37 mm over the floor at x -96..-84 (|y| <= 50), so the strip under it (the recoater's park and
    # dose zone) is out of the level wand's reach
    # y <= 50: the recoater's ball screw is at y 72, z 40. The front band: x +/-85 (the Ø38 wand in the 220 mm door opening). The
    # liners' pull tabs hang at x +/-93.4..95.4, y -88..-58, z 70..98: raised 30 mm the wand's tube (z 54..92) meets them beyond
    # |x| 74, at the floor (z 24..62) it passes 8 mm under them. So the front lane goes down and comes up at |x| 70 and runs out
    # to +/-85 at the floor (first run of the lane, 2026-12-06: straight in at x 85 it hit the right tab)
    lanes = [(-80.0, (85.0, -85.0)), (-55.0, (-60.0, 70.0)), (0.0, (70.0, -60.0)), (50.0, (-60.0, 70.0))]
    x_tab = 70.0
    z = 3.0                                              # the nozzle's mouth 3 mm over the floor
    j.goto(T_for((max(-x_tab, min(x_tab, lanes[0][1][0])), -260.0, z + 40)), "to the door with the wand", close=j.arm.close_for_gap(30.3))
    for ly, (x0, x1) in lanes:
        yaw0 = yaw1 = 0.0
        xa, xb = (max(-x_tab, min(x_tab, x_)) for x_ in (x0, x1))      # where the raised wand may stand
        j.line(T_for((xa, ly, z + 30), yaw0), f"in to the lane y = {ly:.0f}", fine=False, step_mm=5.0)
        j.line(T_for((xa, ly, z), yaw0), "down to 3 mm over the floor", step_mm=2.0)
        if xa != x0:
            j.line(T_for((x0, ly, z), yaw0), "out to the lane's end, under the liner's pull tab", step_mm=3.0)
        j.line(T_for((x1, ly, z), yaw1), f"sweep the lane y = {ly:.0f}", step_mm=4.0)
        if xb != x1:
            j.line(T_for((xb, ly, z), yaw1), "back from under the liner's pull tab", step_mm=3.0)
        j.line(T_for((xb, ly, z + 30), yaw1), "up", step_mm=3.0)
    x_last = max(-x_tab, min(x_tab, lanes[-1][1][1]))
    j.line(T_for((x_last, -200.0, z + 30)), "straight back out through the door", fine=False, step_mm=5.0)
    j.line(T_for((0.0, -300.0, 60.0)), "clear of the machine", fine=False, step_mm=5.0)
    return j


def _purge_lever_out():
    """The LW purge lever's pose with the tube pulled out, as a transform from its drawn (home) pose: a turn about its pin's vertical
    axis (monitoring_parts.PURGE["lever"], 2026-12-06). None if the model has no lever."""
    try:
        import monitoring_parts as MPM
        import frame_features as FF
    except ImportError:
        return None
    pg = MPM.PURGE
    lv = pg.get("lever")
    if not lv:
        return None
    py = FF.lw_features(None)[1]["purge_port"]["yz"][0]
    x_r = pg["slot_end_x"] - pg["sleeve_od"] / 2 - 0.05                 # the riser at home, as monitoring_parts._lw
    xp, yp = x_r - pg["stroke"] / 2, py - lv["a"]
    d = math.atan2(x_r - pg["stroke"] - xp, py - yp) - math.atan2(x_r - xp, py - yp)
    c_, s_ = math.cos(-d), math.sin(-d)
    Rz = np.array([[c_, -s_, 0.0], [s_, c_, 0.0], [0.0, 0.0, 1.0]])
    return C.Tm(Rz, tuple(np.array([xp, yp, 0.0]) - Rz @ np.array([xp, yp, 0.0])))


def job_liner(cell: Cell, arm_x=0.0, side="right", yaw=0.0, **kw):
    """A side liner (2026-11-23: its own part, the ball-screw hole slotted open to the back edge, 15 mm shorter at the front, 88 mm tall)
    with the recoater at the other end of its stroke: lips on the liner's pull tab, 4 mm in off the wall, slide 21 mm forward (the screw
    leaves the slot), in to x +/-105, down 6 mm under the door opening's top, out through the door (operations.md M3, the same path).
    Round 6 (2026-11-25): the round-5 tab sat 15 mm outboard of the door opening's side, and no approach reached it (the blades cut
    3 mm into the opening's side). The tab is now a hanger whose grip plate stands 44 mm in from the liner, inside the opening's width
    (cad/automation.py add_liner_tabs, LINER_TAB): the plate fingers come straight in along +y, open to 10 mm, and close their lips on
    the grip plate at y -76, z 76."""
    import automation as A
    s = 1.0 if side == "right" else -1.0
    caps = E.plate_finger_spec()
    j = Job(cell, f"liner_{side}", arm_x=arm_x, caps=caps,
            state0={"gdoor": GT, "door": DOOR_OPEN, "recoater": 0.0 if side == "right" else cell.M.MOTION["recoater"]["hi"]})
    tab = cell.name(f"Liner pull tab, {side}")
    liner = cell.name(f"Lift-out wall liner, {side}")
    # with the monitoring hardware (PR 281) the left liner carries the LW cover slide in a clip folded onto it: they leave with it.
    # Neither name is in the default model (2026-12-05)
    riders = cell.names("LW cover slide") + cell.names("LW cover-slide clip") + cell.names("LW purge channel") if side == "left" else []
    # decisions.md item 16 (2026-12-05): the LW purge tube runs straight through the left liner's Ø5 hole. A person pulls it 10 mm
    # out by its lever first (operations.md M3.6-M3.7), so this job starts with the tube and its valve in that pose
    if side == "left":
        for nm in cell.names("LW purge tube") + cell.names("LW purge needle valve"):
            j.ov[nm] = C.Tm(None, (-10.0, 0.0, 0.0))
        # and the lever that pulled it (2026-12-06) turned on its pin to match: its knob 29 mm to the right
        lever_out = _purge_lever_out() if cell.names("LW purge lever") else None
        if lever_out is not None:
            for nm in cell.names("LW purge lever"):
                j.ov[nm] = lever_out
        j.sc.set_state(j.state, j.ov)
    held = [tab, liner] + riders
    al = allow_of(*held, cell.name("Process chamber body"))
    T = A.LINER_TAB
    xc = s * (T["x_in"] + T["t"] / 2)                    # the grip plate's mid-plane
    R = R_of((0, 1, 0), (1, 0, 0))
    p = np.array([xc, T["grasp"][0], T["grasp"][1]])
    Rr = rotz(yaw) @ R
    g_open = T["t"] + 8.0                                # 4 mm each side: the outer blade stays 2.6 mm inside the opening's side
    j.goto(C.Tm(Rr, p + rotz(yaw) @ np.array([0, -230.0, 0])), "to the door", close=j.arm.close_for_gap(g_open),
           then=[(C.Tm(Rr, p), al, None)])
    j.line(C.Tm(Rr, p), "in to the liner's tab, the blades either side of its grip plate", allow=al, step_mm=3.0)
    j.grip(T["t"] + 0.1, "close on the grip plate", allow=al)
    j.attach(held, f"{side} side liner + its tab")
    alw = al | allow_of(cell.name("Process chamber body"), kind="held")
    j.line(j.moved((-s * 4.0, 0, 0)), "4 mm in off the wall (the clips let go)", allow=alw, step_mm=1.0, force=(-s * 15.0, 0, 0))
    j.line(j.moved((0, -21.0, 0)), "slide 21 mm forward along the wall: the ball screw leaves the slot", allow=alw, step_mm=1.0, force=(0, -20.0, 0))
    j.line(j.moved((-s * 31.0, 0, 0)), "in to x +/-105, inside the door opening", allow=al, step_mm=2.0)
    j.line(j.moved((0, 0, -6.0)), "down 6 mm, under the door opening's top", allow=al, step_mm=1.0)
    j.line(j.moved((0, -300.0, 0)), "out through the door", allow=al, step_mm=3.0)
    j.line(j.moved((0, -30.0, 60.0)), "up clear (to the MiR's rack)", allow=al, fine=False)
    return j


_SIDES = [dict(arm_x=-450.0), dict(arm_x=450.0), dict(arm_x=-300.0), dict(arm_x=300.0), dict(arm_x=-600.0), dict(arm_x=600.0), dict(arm_x=0.0)]
VARIANTS = {
    "guard_door": [dict(arm_x=450.0), dict(arm_x=300.0), dict(arm_x=300.0, yaw=-30.0), dict(arm_x=-450.0), dict(arm_x=150.0, yaw=-40.0)],
    "guard_door_close": [dict(arm_x=450.0), dict(arm_x=300.0), dict(arm_x=300.0, yaw=-30.0), dict(arm_x=-450.0), dict(arm_x=150.0, yaw=-40.0)],
}
for _k in ("chamber_door_open", "drawer", "plate_drawbar", "plate_bayonet", "reservoir", "blade_cartridge", "brush_cartridge",
           "module_swap", "overflow_bin", "vacuum_clean", "liner_right", "liner_left"):
    VARIANTS[_k] = [dict(v) for v in _SIDES]
VARIANTS["reservoir"] = [dict(arm_x=x, roll=0.0) for x in (-390.0, 210.0, -540.0, 360.0, -240.0, -90.0)]
VARIANTS["module_swap"] = [dict(arm_x=x, roll=r) for r in (0.0, 180.0) for x in (300.0, -300.0, 450.0, -450.0, 150.0, -150.0)]
VARIANTS["chamber_door_close"] = [dict(arm_x=x, tilt=t) for t in (-45.0, -30.0, -60.0, 20.0) for x in (-450.0, -300.0, 0.0, 300.0)]
# the arm waits at its stow pose while the door's actuator closes it. Since the 140 mm rise (2026-12-09) the machine stands 140 mm
# higher over the MiR, and with the cart at x 0 the closing door's latch cylinders sweep into the stowed gripper's camera: the
# cart waits beside the opening instead
VARIANTS["chamber_door_powered"] = [dict(arm_x=x) for x in (0.0, 450.0, -450.0, 300.0, -300.0)]
VARIANTS["plate_bayonet"] = [dict(arm_x=x) for x in (450.0, -450.0, 300.0, -300.0, 600.0)]
VARIANTS["plate_drawbar"] = [dict(arm_x=x) for x in (450.0, -450.0, 300.0, -300.0, 600.0)]
# the bin's grip block is 96 mm right of the module's and 52 mm further back; the handles are at x 81 and 122
# the cart left of the opening: from the right (arm_x 300 to 450) the forearm's wrist end is where the open guard door's handle is
# while the gripper is on the bin's grip block (2026-12-06)
VARIANTS["overflow_bin"] = [dict(arm_x=x, roll=r) for r in (0.0, 180.0) for x in (-200.0, -300.0, -150.0, -250.0, -400.0, 400.0, 300.0)]

JOBS = {
    "guard_door": job_guard_door,
    "guard_door_close": job_guard_door_close,
    "chamber_door_open": job_chamber_door_open,
    "chamber_door_close": job_chamber_door_close,
    "chamber_door_powered": job_chamber_door_powered,
    "plate_drawbar": lambda c, **kw: job_plate(c, "drawbar", **kw),
    "plate_bayonet": lambda c, **kw: job_plate(c, "bayonet", **kw),
    "drawer": job_drawer,
    "reservoir": job_reservoir,
    "blade_cartridge": job_blade,
    "brush_cartridge": lambda c, **kw: job_blade(c, brush=True, **kw),
    "module_swap": job_module,
    "overflow_bin": job_overflow,
    "vacuum_clean": job_vacuum,
    "liner_right": lambda c, **kw: job_liner(c, side="right", **kw),
    "liner_left": lambda c, **kw: job_liner(c, side="left", **kw),
}


# ------------------------------------------------------------------------------------------------ rendering
def render(job: Job, gif_path, png_path=None, size=(480, 360), max_frames=60, still_frame=None, cam=None):
    """GIF of the job (<= max_frames, evenly spaced) and a still of one frame, offscreen with pyvista."""
    import imageio.v2 as imageio
    import pyvista as pv
    pv.OFF_SCREEN = True
    sc, arm = job.sc, job.arm
    job.restore()
    pl = pv.Plotter(off_screen=True, window_size=list(size))
    pl.set_background("#f4f5f6")
    actors = {}
    lo = np.array([-470.0, -620.0, -260.0])
    hi = np.array([420.0, 260.0, 420.0])

    def add(b, color, opacity=1.0):
        m = pv.PolyData(b.v, np.c_[np.full(len(b.f), 3), b.f].ravel())
        a = pl.add_mesh(m, color=color, opacity=opacity, smooth_shading=False, show_edges=False)
        actors[b.name] = (a, b)
    for nm, b in sc.world.bodies.items():
        blo, bhi = b.box()
        if np.any(bhi < lo) or np.any(blo > hi):
            continue
        if nm.startswith("VLM") and "table" not in nm and "post" not in nm:
            continue
        op = 0.25 if ("guard panels" in nm or "Rack side" in nm or "window" in nm.lower() or "Sliding guard door" in nm) else 1.0
        add(b, b.color if b.color.startswith("#") else "#b9c0c7", op)
    for b in arm.bodies():
        add(b, b.color if b.kind != "arm" else "#8f9aa5")
    for h in job.holds:
        add(h["body"], "#c8a040")
    if job.wand is not None and job.wand.name not in actors:
        add(job.wand, "#30343a")
    pl.camera_position = cam or [(-1150.0, -1500.0, 900.0), (0.0, -200.0, 40.0), (0, 0, 1)]
    pl.camera.view_angle = 30.0
    n = len(job.frames)
    idx = sorted(set(np.linspace(0, n - 1, min(max_frames, n)).astype(int).tolist()))
    frames_png = []

    def pose(k):
        f = job.frames[k]
        hold = f["hold"]
        for i, h in enumerate(job.holds):
            a, b = actors[h["body"].name]
            a.SetVisibility(i == hold)
            for nm in h["names"]:
                if nm in actors:
                    actors[nm][0].SetVisibility(i != hold)
        if hold >= 0:
            arm.held = (job.holds[hold]["body"], np.eye(4))
        else:
            arm.held = None
            job.set_wand(f.get("wand", False))
        sc.set_state(f["state"], f["ov"])
        arm.place(f["q"], f["close"])
        for nm, (a, b) in actors.items():
            a.user_matrix = b.M
    for k in idx:
        pose(k)
        pl.render()
        frames_png.append(pl.screenshot(return_img=True))
    imageio.mimsave(gif_path, frames_png, duration=0.12, loop=0)
    if png_path is not None and still_frame is not None:
        pose(still_frame)
        pl.window_size = [960, 720]
        pl.render()
        pl.screenshot(png_path)
    pl.close()
    job.restore()


# ------------------------------------------------------------------------------------------------ main
FOR_MODULES = {"plate_drawbar", "plate_bayonet", "module_swap", "overflow_bin"}     # the bin: the module's arms and pins differ per module


def run_job(cell, name, render_dir=None, every=False):
    """Try the job's variants (MiR position along the opening, approach) in order; keep the first that passes, else the best.
    every=True (D8, --every) runs all of them and records each, so a table can show every MiR position."""
    best = None
    tries = []
    for v in VARIANTS.get(name, [{}]):
        r = run_variant(cell, name, v, None)
        tries.append(dict(variant=v, ok=r.get("ok"), failed_step=r.get("failed_step"),
                          bad_frames=(r.get("audit") or {}).get("frames_in_collision"),
                          bad_movers=(r.get("audit") or {}).get("frames_movers"),
                          min_clearance_mm=(r.get("audit") or {}).get("min_clearance_mm")))
        if best is None or score(r) > score(best):
            best = r
        if r.get("ok") and not every:
            break
    if render_dir is not None:
        best = run_variant(cell, name, best.get("variant", {}), render_dir)
    best["variants_tried"] = tries
    return best


def score(r):
    if r.get("ok"):
        return 1e9
    a = r.get("audit") or {}
    return (1e6 if r.get("planned_to_end") else 0) - 10 * (a.get("frames_in_collision", 1e5) + a.get("frames_movers", 0))


def run_variant(cell, name, variant, render_dir=None):
    t0 = time.time()
    job = None
    try:
        job = JOBS[name](cell, **variant)
        built = True
    except Fail as e:
        built = False
        print(f"  {name}: FAIL while planning: {e}", flush=True)
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        return dict(job=name, module=cell.module, variant=variant, ok=False, error=repr(e))
    if job is None:
        return dict(job=name, module=cell.module, variant=variant, ok=False, error="job not built")
    t1 = time.time()
    a = audit(job)
    secs = round(sum(f["dt"] for f in job.frames), 1)
    forces = [float(np.linalg.norm(f["force"])) for f in job.frames]
    ok = built and a["frames_in_collision"] == 0 and a["frames_movers"] == 0
    res = dict(job=name, module=cell.module, variant=variant, ok=ok, planned_to_end=built, failed_step=job.failed, steps=job.steps,
               arm_x=job.arm_x, n_frames=len(job.frames), robot_time_s=secs, max_force_N=round(max(forces), 1) if forces else 0.0,
               force_mode_N=FORCE_MODE_N, payload_kg=round(max((f["payload"] for f in job.frames), default=0.0), 3),
               tool_kg=round(job.tool_kg, 2), audit=a, plan_s=round(t1 - t0, 1), audit_s=round(time.time() - t1, 1), note=job.note)
    print(f"  {name} [{cell.module}]: {'PASS' if ok else 'FAIL'}; {len(job.frames)} frames, {a['frames_in_collision']} arm / "
          f"{a['frames_movers']} movers frames bad; clearance {a['min_clearance_mm']} mm {a['min_clearance_pair']}; torque "
          f"{a['peak_torque_pct']} % ({a['peak_torque_joint']}); {secs} s; plan {res['plan_s']} s, audit {res['audit_s']} s", flush=True)
    if not ok and a["first_bad"]:
        for b in a["first_bad"][:3]:
            print("     ", b, flush=True)
    if render_dir is not None:
        try:
            still = a["bad_frames"][0] if a["bad_frames"] else (a["min_clearance_frame"] or 0)
            stem = f"ops_{name}_{cell.module}"
            render(job, render_dir / f"{stem}.gif", render_dir / f"{stem}_tightest.png", still_frame=still)
            res["gif"] = f"{stem}.gif"
            res["still"] = f"{stem}_tightest.png"
            res["still_frame"] = still
        except Exception as e:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            res["render_error"] = repr(e)
    return res


LABEL = {"guard_door": "Guard door open (515 mm)", "guard_door_close": "Guard door close", "chamber_door_open": "Chamber door open",
         "chamber_door_close": "Chamber door close by the robot", "chamber_door_powered": "Chamber door close by its actuator", "plate_drawbar": "Plate out, drawbar", "plate_bayonet": "Plate out, bayonet",
         "drawer": "Cover-slide drawer out (whole drawer)", "reservoir": "Reservoir off the dock and out", "blade_cartridge": "Blade cartridge out",
         "brush_cartridge": "Brush cartridge out (27 mm pull)",
         "module_swap": "Build module out", "overflow_bin": "Overflow bin out (the right crank and the left crank half a turn each, slide out over the shafts)",
         "vacuum_clean": "Chamber vacuum (front band + 3 lanes)",
         "liner_right": "Right side liner (slotted, own part)", "liner_left": "Left side liner (slotted, own part)"}


def write_md(results, path):
    L = ["# Robot jobs: planner and audit results", "",
         "Generated by `analysis/robot/ops.py` (byu-vcl PR 318's method: IK branches + lookahead, RRT-Connect, 1.5 mm audit, movers). "
         "Clearance is the FCL distance from the robot, its tools and what it holds to everything it may not touch; torque is the peak "
         "static joint torque against the UR12e's limits; the tip factor is the MiR250's tip-or-slide force over the job's force "
         "(or the centre of gravity's margin in 100 mm when no force acts).", "",
         "| Job | Module | MiR arm x (mm) | Result | Failing step / first collision | Frames bad (arm / movers) | Min clearance (mm), pair | "
         "Peak torque | Max force (N) | Payload (kg) | Tip factor | Robot time (s) |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        a = r.get("audit") or {}
        fb = ""
        if r.get("failed_step"):
            fb = f"{r['failed_step']['step']}: {r['failed_step']['why'][:140]}"
        elif a.get("first_bad"):
            b = a["first_bad"][0]
            hit = (b["arm"] or b["movers"])[0] if (b["arm"] or b["movers"]) else ""
            fb = f"{b['label']}: {hit}"
        tip = a.get("tip") or {}
        pair = " / ".join(str(x)[:38] for x in (a.get("min_clearance_pair") or []) if x)
        L.append(f"| {LABEL.get(r['job'], r['job'])} | {r['module']} | {r.get('arm_x', '')} | {'**pass**' if r.get('ok') else 'fail'} | {fb} | "
                 f"{a.get('frames_in_collision', '')} / {a.get('frames_movers', '')} | {a.get('min_clearance_mm', '')}, {pair} | "
                 f"{a.get('peak_torque_pct', '')} % {a.get('peak_torque_joint', '') or ''} | {r.get('max_force_N', '')} | {r.get('payload_kg', '')} | "
                 f"{tip.get('factor', '')} | {r.get('robot_time_s', '')} |")
    pathlib.Path(path).write_text("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    # the brush cartridge is drawn in place of the blade cartridge with LPBF_BRUSH=1, so each model has one of the two jobs
    _skip = ("chamber_door_close", "blade_cartridge" if os.environ.get("LPBF_BRUSH", "") not in ("", "0") else "brush_cartridge")
    ap.add_argument("--jobs", default=",".join(j for j in JOBS if j not in _skip))
    ap.add_argument("--modules", default="M50,S25,L75")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--tag", default="")
    ap.add_argument("--every", action="store_true", help="run every MiR position of each job, not just up to the first pass")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [j for j in args.jobs.split(",") if j]
    results = []
    t0 = time.time()
    for module in args.modules.split(","):
        todo = [j for j in jobs if module == "M50" or j in FOR_MODULES]
        if C._MP.MODULES[module].get("shape") == "rect":
            # B3 (2026-12-09) had no zero-point arms and four M4 screws from below held it, and its plate was past the plate fingers'
            # reach, so both went by hand. D8 (2026-12-09): the clamps hang 44 mm lower and B3 has arms (the module swap), and the B3
            # plate fingers take its plate by its ends (plate_drawbar: it lifts straight out of its detent). A plate in a
            # rectangular bore can't take the bayonet's twist, and B3's has no lugs, so plate_bayonet is not one of its jobs
            todo = [j for j in todo if j not in ("plate_bayonet",)]
        if not todo:
            continue
        cell = Cell(module)
        for name in todo:
            results.append(run_job(cell, name, OUT if args.render else None, every=args.every))
            (OUT / f"ops{args.tag}.json").write_text(json.dumps(dict(results=results, runtime_s=round(time.time() - t0, 1)),
                                                                   indent=1, default=str))
            write_md(results, OUT / f"ops{args.tag}.md")
        del cell
    print(f"done in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
