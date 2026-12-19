#!/usr/bin/env python
"""The breakaway seat's statics: when does the arm let go, and what holds it while spreading? (model)

The T3 arm (MK-46) sits on three 440C balls, each in a radial groove of two Ø4 pins (`cad/byu_recoater.py`: KIN_R,
KIN_YC, PIN_GAP), and two pot magnets pull its foot down (MAG_X, MAG_Y). A force at the blade is 91.5 mm in front of
the seat's center, so an x force there mostly twists the arm about z, and the seat resists that twist only through its
11 mm radius. Two bounds on the force that lets the arm go:

- **onset (no friction):** the six contacts are a kinematic coupling, so their forces follow from statics alone. The
  arm starts to move when the first one reaches zero. A lower bound.
- **friction (mu 0.10-0.15, PFPE on hardened steel, estimate):** a linear program finds the largest load any set of
  contact forces inside their friction cones (8-sided pyramids) can hold. An upper bound: friction may not all be
  mobilized the helpful way.

Loads: the hopper with powder and the arm, 0.52 kg at y 28.8, z 55 (estimate, from requirements.py's mass and the CAD);
the magnets' pull at the strikers (46 N at the 0.5 mm gap, estimate; 108 N is K&J's rating for the two at contact);
spreading adds the powder's drag at the blade (0.4 N, DEM) and the arm's inertia at 1 m/s² (config.py).

The hopper's vibration motor: its rotating unbalance (the base's analysis/powder/deposit/motor_mujoco.py) against the
same onset and friction bounds, at the motor and for any direction it turns through; then the arm and hopper as one
rigid body on the six contacts' Hertz stiffness (from fe/arm_fe.py), for its lowest modes and the contact forces it
swings at the motor's speed (linear, so it holds only until a contact opens); and the contacts' Hertz pressure on the
pins.

Run:  python seat_statics.py    (numpy and scipy)  ->  ../out/seat_statics.md
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np
from scipy.linalg import eigh
from scipy.optimize import linprog

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out"
sys.path.insert(0, str(HERE.parent / "cad"))
import byu_recoater as B  # noqa: E402

G = 9.81
MASS, Y_CG, Z_CG = 0.52, 28.8, 55.0        # kg, mm (global y, z): hopper with 164 g of powder + the arm (estimate)
PULLS = (30.0, 46.0, 80.0, 108.0)          # N, the two magnets together
PULL_DRAWN = 46.0                          # N at the drawn 0.5 mm gap (estimate)
DRAG, ACC = 0.4, 1.0                       # N at the blade (DEM), m/s² (config.py)
BLADE = dict(center=(0.0, 8.5, 3.0), back_end=(0.0, 37.0, 3.0), front_end=(0.0, -20.0, 3.0))   # global, T3 blade line

# the hopper's vibration motor, LJ Device QFF-130DHVZ-12290 (base: analysis/powder/deposit/motor_mujoco.py, from its
# datasheet): 7.2 g at 3.82 mm, turning about an axis along y on the T3 arm's top face (base ft_model: y hy + hw/2 + 4
# to + 26, z arm_z0 + 13), so its force turns in the x-z plane
MOTOR = (0.0, 52.0, 100.0)                  # global mm
UNBALANCE = 7.2e-3 * 3.82e-3                # kg m (27.5 g mm)
RPMS = (8000.0, 9625.0, 11000.0)            # rated load; the base MuJoCo model's full hopper; no load
ZETA = 0.03                                 # modal damping, as the base MuJoCo model
# the arm and hopper as rigid boxes (mass kg, center mm global, extents mm x/y/z, shell factor on the inertia):
# hopper shell, clamp and cord (base motor model: 135 g with the arm's tip share); powder, full (175 g); the motor;
# MK-46's bar, riser, gusset and foot in 6061 (cad/byu_recoater.py); the two 416 strikers
RHO_AL = 2.70e-6                            # kg/mm3
BODY = [(0.129, (0.0, 8.5, 45.0), (30.0, 57.0, 95.0), 1.4), (0.175, (0.0, 8.5, 45.0), (28.0, 55.0, 80.0), 1.0),
        (0.029, MOTOR, (20.0, 22.0, 20.0), 1.0),
        (16 * 56 * 8 * RHO_AL, (0.0, 65.0, 91.0), (16.0, 56.0, 8.0), 1.0),
        (40 * 8 * 60 * RHO_AL, (0.0, 89.0, 65.0), (40.0, 8.0, 60.0), 1.0),
        (8 * 22 * 22 * RHO_AL, (0.0, 74.0, 76.0), (8.0, 22.0, 22.0), 1.0),
        (50 * 32 * 8 * RHO_AL, (0.0, 101.0, 31.0), (50.0, 32.0, 8.0), 1.0),
        (0.006, (-16.5, 108.0, 26.5), (16.0, 16.0, 3.0), 1.0), (0.006, (16.5, 108.0, 26.5), (16.0, 16.0, 3.0), 1.0)]
MINDLIN = 2 * (1 - 0.30) / (2 - 0.30)       # tangential over normal stiffness of a stuck Hertz contact (steel)
E_STAR = 200e9 / (2 * (1 - 0.30 ** 2))      # Pa, 440C ball on a steel pin
PIN_YIELD = {"416, Rockwell C36 (first drawn)": (0.90e9, 1.00e9), "52100, Rockwell C52 min": (1.70e9, 2.00e9)}  # Pa (estimate)


def contacts(kin_r=B.KIN_R, kin_yc=B.KIN_YC):
    zb = B.MOUNT_Z[1] + math.sqrt((B.BALL_D / 2 + B.PIN_D / 2) ** 2 - (B.PIN_GAP / 2) ** 2)
    P, N = [], []
    for a in (90.0, 210.0, 330.0):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        ctr = np.array([kin_r * c, kin_yc + kin_r * s, zb])
        t = np.array([-s, c, 0.0])
        h = math.sqrt((B.BALL_D / 2 + B.PIN_D / 2) ** 2 - (B.PIN_GAP / 2) ** 2)
        for side in (1.0, -1.0):
            n = (side * B.PIN_GAP / 2 * t + np.array([0.0, 0.0, h])) / (B.BALL_D / 2 + B.PIN_D / 2)
            P.append(ctr - B.BALL_D / 2 * n)
            N.append(n)
    return np.array(P), np.array(N)


def wrench(loads):
    F = sum(np.asarray(f, float) for _p, f in loads)
    M = sum(np.cross(np.asarray(p, float), np.asarray(f, float)) for p, f in loads)
    return np.concatenate([F, M])


def base_loads(pull, acc_x=0.0, mag_y=B.MAG_Y):
    zm = B.FOOT_Z0 - B.STRIKER_T
    return [((0.0, Y_CG, Z_CG), (-MASS * acc_x, 0.0, -MASS * G)),
            ((-B.MAG_X, mag_y, zm), (0.0, 0.0, -pull / 2)), ((B.MAG_X, mag_y, zm), (0.0, 0.0, -pull / 2))]


def onset(base, point, direction, P, N):
    """Frictionless: the load at `point` along `direction` at which the first contact force reaches zero."""
    A = np.zeros((6, 6))
    for i in range(6):
        A[:3, i], A[3:, i] = N[i], np.cross(P[i], N[i])
    f0 = np.linalg.solve(A, -wrench(base))
    if f0.min() < 0:
        return 0.0, f0
    g1 = np.linalg.solve(A, -wrench([(point, direction)]))
    lam = [-f0[i] / g1[i] for i in range(6) if g1[i] < -1e-12]
    return (min(lam) if lam else math.inf), f0


def friction_hold(base, point, direction, P, N, mu, sides=8):
    """The largest load along `direction` at `point` that contact forces inside 8-sided friction pyramids can hold."""
    cols = []
    for p, n in zip(P, N):
        a = np.cross(n, [1.0, 0.0, 0.0])
        if np.linalg.norm(a) < 1e-6:
            a = np.cross(n, [0.0, 1.0, 0.0])
        a /= np.linalg.norm(a)
        b = np.cross(n, a)
        for k in range(sides):
            th = 2 * math.pi * k / sides
            d = n + mu * (math.cos(th) * a + math.sin(th) * b)
            cols.append(np.concatenate([d, np.cross(p, d)]))
    A = np.array(cols).T                                    # 6 x (6 * sides), each column a unit-ish edge force
    w0 = wrench(base)
    w1 = wrench([(point, direction)])
    # variables: edge weights c >= 0 and the load lam; A c + w0 + lam w1 = 0; maximize lam
    Aeq = np.hstack([A, w1.reshape(6, 1)])
    res = linprog(np.r_[np.zeros(A.shape[1]), -1.0], A_eq=Aeq, b_eq=-w0,
                  bounds=[(0, None)] * A.shape[1] + [(0, 1000.0)], method="highs")
    return res.x[-1] if res.status == 0 else 0.0



def rotating(base, point, P, N, plane="xz", mu=None, step=5):
    """The smallest force, over every direction in the plane it turns through, that opens the seat (mu None: the
    frictionless onset) or that friction can't hold (mu)."""
    out = math.inf
    for th in range(0, 360, step):
        c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
        d = (c, 0.0, s) if plane == "xz" else (0.0, c, s)
        out = min(out, onset(base, point, d, P, N)[0] if mu is None else friction_hold(base, point, d, P, N, mu))
    return out


def unbalance_force(rpm):
    return UNBALANCE * (rpm * 2 * math.pi / 60) ** 2


def k_contact():
    """One contact's Hertz stiffness at the drawn preload, from fe/arm_fe.py's output (N/m)."""
    f = OUT / "arm_fe_t3.json"
    if f.exists():
        return json.loads(f.read_text())["seat"]["k_contact_N_per_um"] * 1e6
    return 11.06e6                                          # the value it gave (2026-12-19)


def rigid_body(ref):
    """6 x 6 mass matrix of BODY about ref (m), with its total mass and center of mass (mm)."""
    M, mt, cg = np.zeros((6, 6)), 0.0, np.zeros(3)
    for m, c, e, shell in BODY:
        r = np.array(c) * 1e-3 - ref
        a, b, h = np.array(e) * 1e-3
        Ic = np.diag([b * b + h * h, a * a + h * h, a * a + b * b]) * m / 12 * shell
        R = np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])
        M[:3, :3] += m * np.eye(3)
        M[:3, 3:] -= m * R
        M[3:, :3] += m * R
        M[3:, 3:] += Ic + m * (r @ r * np.eye(3) - np.outer(r, r))
        mt += m
        cg += m * np.array(c)
    return M, mt, cg / mt


def contact_jacobians(P, ref):
    out = []
    for p in P * 1e-3:
        r = p - ref
        R = np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])
        out.append(np.hstack([np.eye(3), -R]))               # contact displacement from (translation, rotation)
    return out


def vibration(P, N, pull=PULL_DRAWN):
    """The arm and hopper as one rigid body on the six contacts: modes, and each contact's force swing over its
    preload under the motor's rotating force (linear, modal damping ZETA). Two bounds on the contacts' stiffness:
    normal only (they slide) and normal plus Mindlin's tangential (they stick)."""
    ref = np.array([0.0, B.KIN_YC, ball_center()]) * 1e-3
    M, mt, cg = rigid_body(ref)
    J = contact_jacobians(P, ref)
    kn = k_contact()
    f0 = onset(base_loads(pull), BLADE["center"], (1, 0, 0), P, N)[1]          # the preloads at rest
    pm = np.array(MOTOR) * 1e-3 - ref
    gen = lambda d: np.r_[d, np.cross(pm, d)]
    res = {}
    for name, kt in (("slide", 0.0), ("stick", MINDLIN)):
        K = sum(Ji.T @ (kn * np.outer(n, n) + kt * kn * (np.eye(3) - np.outer(n, n))) @ Ji for Ji, n in zip(J, N))
        w2, V = eigh(K, M)
        w = np.sqrt(np.maximum(w2, 0.0))
        swing = []
        for rpm in RPMS:
            om = rpm * 2 * math.pi / 60
            H = lambda F: V @ ((V.T @ F) / (w2 - om * om + 2j * ZETA * w * om))
            U = (H(gen(np.array([1.0, 0, 0]))) - 1j * H(gen(np.array([0, 0, 1.0])))) * unbalance_force(rpm)
            swing.append(max(abs(kn * n @ (Ji @ U)) / f for Ji, n, f in zip(J, N, f0)))
        res[name] = dict(modes_hz=w / 2 / math.pi, swing_over_preload=swing)
    return res, mt, cg, f0, kn


def ball_center():
    return B.MOUNT_Z[1] + math.sqrt((B.BALL_D / 2 + B.PIN_D / 2) ** 2 - (B.PIN_GAP / 2) ** 2)


def stat_pre(pull):
    """The largest contact preload at rest at this pull (N)."""
    P, N = contacts()
    return float(onset(base_loads(pull), BLADE["center"], (1, 0, 0), P, N)[1].max())


def hertz_p0(fn):
    """Peak pressure of a Ø6 ball on a Ø4 pin (equivalent radius as fe/arm_fe.py's seat_compliance), Pa."""
    rx, ry = B.BALL_D / 2, 1.0 / (2.0 / B.BALL_D + 2.0 / B.PIN_D)
    re_ = math.sqrt(rx * ry) * 1e-3
    return (6 * fn * E_STAR ** 2 / (math.pi ** 3 * re_ ** 2)) ** (1 / 3)


def main():
    P, N = contacts()
    L = ["# The breakaway seat's statics (model)", "",
         "Written by [`../fe/seat_statics.py`](../fe/seat_statics.py). The T3 arm on the seat as drawn: three Ø6 balls "
         f"on a {B.KIN_R:g} mm radius, each on two Ø4 pins {B.PIN_GAP:g} mm apart (contact normals 30° from vertical), "
         f"two pot magnets at x ±{B.MAG_X:g}, y {B.MAG_Y:g}. The blade line's middle is {B.KIN_YC - BLADE['center'][1]:.1f} mm "
         "in front of the seat's center. Loads at the blade, in N. **Onset** is frictionless: the first contact "
         "unloads (a lower bound). **Friction** is the most that contact forces inside friction cones of mu 0.10 or "
         "0.15 can hold (an upper bound).", "",
         "| magnets' pull (N) | preload per contact at rest (N) | along x, middle: onset / mu 0.10 / mu 0.15 | "
         "along x, worst end: onset / mu 0.15 | down at the blade: onset / mu 0.15 | up at the blade: onset |",
         "|---:|---|---|---|---|---|"]
    rows = {}
    for pull in PULLS:
        base = base_loads(pull)
        x_on = min(onset(base, BLADE["center"], d, P, N)[0] for d in ((1, 0, 0), (-1, 0, 0)))
        f0 = onset(base, BLADE["center"], (1, 0, 0), P, N)[1]
        x10 = min(friction_hold(base, BLADE["center"], d, P, N, 0.10) for d in ((1, 0, 0), (-1, 0, 0)))
        x15 = min(friction_hold(base, BLADE["center"], d, P, N, 0.15) for d in ((1, 0, 0), (-1, 0, 0)))
        xe_on = min(onset(base, BLADE[e], d, P, N)[0] for e in ("back_end", "front_end") for d in ((1, 0, 0), (-1, 0, 0)))
        xe15 = min(friction_hold(base, BLADE[e], d, P, N, 0.15) for e in ("back_end", "front_end")
                   for d in ((1, 0, 0), (-1, 0, 0)))
        dn_on = onset(base, BLADE["center"], (0, 0, -1), P, N)[0]
        dn15 = friction_hold(base, BLADE["center"], (0, 0, -1), P, N, 0.15)
        up_on = onset(base, BLADE["center"], (0, 0, 1), P, N)[0]
        rows[pull] = dict(x_on=x_on, x15=x15, xe_on=xe_on, dn_on=dn_on, up_on=up_on)
        mark = " (drawn gap, estimate)" if pull == PULL_DRAWN else (" (K&J's rating, at contact)" if pull == 108 else "")
        L.append(f"| {pull:.0f}{mark} | {f0.min():.1f}-{f0.max():.1f} | {x_on:.1f} / {x10:.1f} / {x15:.1f} | "
                 f"{xe_on:.1f} / {xe15:.1f} | {dn_on:.1f} / {dn15:.1f} | {up_on:.1f} |")
    # spreading: the arm's inertia at 1 m/s2 in either direction, then the drag capacity left at the blade
    L += ["", f"**While spreading** ({PULL_DRAWN:.0f} N of pull; the arm's inertia at {ACC:g} m/s² at its center of "
          "mass, both ways): the x force the blade can still take before the first contact unloads, against the "
          f"powder's {DRAG:g} N of drag (DEM):", ""]
    worst = math.inf
    for acc in (ACC, -ACC):
        base = base_loads(PULL_DRAWN, acc_x=acc)
        for d in ((1, 0, 0), (-1, 0, 0)):
            for e in ("center", "back_end", "front_end"):
                worst = min(worst, onset(base, BLADE[e], d, P, N)[0])
    L += [f"- {worst:.1f} N, so {worst / DRAG:.0f} times the drag, frictionless. The hopper's vibration motor is the "
          "other load: T1b's vibration check measures it.", ""]
    # a larger seat (design option)
    P2, N2 = contacts(kin_r=14.0, kin_yc=101.0)
    big = {pull: min(onset(base_loads(pull), BLADE["center"], d, P2, N2)[0] for d in ((1, 0, 0), (-1, 0, 0)))
           for pull in (46.0, 108.0)}
    big15 = {pull: min(friction_hold(base_loads(pull), BLADE["center"], d, P2, N2, 0.15) for d in ((1, 0, 0), (-1, 0, 0)))
             for pull in (46.0, 108.0)}
    on = rows[PULL_DRAWN]
    L += ["## What it means", "",
          f"- **The arm lets go along x at about {on['x_on']:.1f}-{on['x15']:.1f} N at the blade**, not the 8-10 N first "
          f"estimated: {on['x_on']:.1f} N at the onset and at most {on['x15']:.1f} N with friction (mu 0.15), at "
          f"{PULL_DRAWN:.0f} N of pull. The twist about z sets it, so more pull barely helps: "
          f"{rows[108.0]['x_on']:.1f}-{min(friction_hold(base_loads(108.0), BLADE['center'], d, P, N, 0.15) for d in ((1, 0, 0), (-1, 0, 0))):.1f} N "
          "even at the magnets' full rating.",
          "- **The crash limit (20 N) holds, with the return at 40 mm/s** (a hard hit peaks at 8-15 N, `out/requirements.md` "
          "§3, model). The risk runs the other way: the seat must hold "
          f"while spreading, with {worst:.1f} N of margin against 0.4 N of drag, and against the vibration motor.",
          f"- **Tipping forward** takes {on['dn_on']:.1f} N pulled down at the blade (onset), and lifting it "
          f"{on['up_on']:.1f} N pushed up. The powder pushes up 0.2-0.8 N along the cord (bed-recoater FE note).",
          f"- **A larger seat** (14 mm radius, the foot grown to keep the balls on it) gives {big[46.0]:.1f}-"
          f"{big15[46.0]:.1f} N at 46 N of pull and {big[108.0]:.1f}-{big15[108.0]:.1f} N at 108 N. The magnets' "
          "position matters less: moving them forward unloads the back ball.",
          "- T1b measures the release along x, the tip, the hold under vibration and the re-seat, and sets the "
          "shims."]
    # the hopper's vibration motor
    F = [unbalance_force(r) for r in RPMS]
    dyn, mt, cg, f0, kn = vibration(P, N)
    yc, zc = B.KIN_YC, ball_center()
    L += ["", "## The hopper's vibration motor (model)", "",
          f"The QFF-130 on the T3 arm's top face turns {UNBALANCE * 1e6:.1f} g·mm of unbalance (7.2 g at 3.82 mm: the "
          "base's `analysis/powder/deposit/motor_mujoco.py`, from LJ Device's datasheet) about an axis along y, "
          f"{yc - MOTOR[1]:.0f} mm in front of the seat's center and {MOTOR[2] - zc:.0f} mm above its balls. Its force "
          f"turns in the x-z plane: {F[0]:.1f} N at {RPMS[0]:,.0f} rpm (rated load), {F[1]:.1f} N at {RPMS[1]:,.0f} rpm "
          f"(the base's MuJoCo model, full hopper) and {F[2]:.1f} N at {RPMS[2]:,.0f} rpm (no load), "
          f"{RPMS[0] / 60:.0f}-{RPMS[2] / 60:.0f} Hz.", "",
          "**Statics: the force the seat holds at the motor, in the worst direction the force turns through** (N):", "",
          "| magnets' pull (N) | onset | mu 0.15 | the motor's force over the mu 0.15 hold | motor turned 90° (force in y-z): onset / mu 0.15 |",
          "|---:|---:|---:|---|---|"]
    stat = {}
    for pull in (46.0, 108.0, 300.0):
        b = base_loads(pull)
        on, fr = rotating(b, MOTOR, P, N), rotating(b, MOTOR, P, N, mu=0.15)
        on2, fr2 = rotating(b, MOTOR, P, N, "yz"), rotating(b, MOTOR, P, N, "yz", mu=0.15)
        stat[pull] = (on, fr)
        mark = " (drawn)" if pull == PULL_DRAWN else (" (K&J's rating)" if pull == 108 else " (beyond two MM-C-16s)")
        L.append(f"| {pull:.0f}{mark} | {on:.1f} | {fr:.1f} | {F[0] / fr:.0f}-{F[2] / fr:.0f} times | "
                 f"{on2:.1f} / {fr2:.1f} |")
    sl, st = dyn["slide"], dyn["stick"]
    lo = min(min(sl["modes_hz"]), min(st["modes_hz"]))
    # isolation: a single-mode estimate of the highest first mode that would cut the force below the drawn onset
    on46 = stat[PULL_DRAWN][0]
    f_iso = min(r / 60 / math.sqrt(1 + f / on46) for r, f in zip(RPMS, F))
    passed = [f / abs((r / 60 / f1) ** 2 - 1) for r, f in zip(RPMS, F) for f1 in (60.0, 100.0)]   # one mode, undamped
    big_m = {pull: (rotating(base_loads(pull), MOTOR, P2, N2), rotating(base_loads(pull), MOTOR, P2, N2, mu=0.15))
             for pull in (46.0, 108.0)}                                       # the 14 mm seat, at the motor
    L += ["", f"**Dynamics:** the arm and hopper as one rigid body ({mt:.2f} kg, center of mass at y {cg[1]:.0f}, "
          f"z {cg[2]:.0f}) on the six contacts' Hertz stiffness ({kn * 1e-6:.0f} N/µm each at the drawn preload, "
          f"`out/arm_fe_t3.json`). Lowest modes, contacts sliding: {', '.join(f'{v:.0f}' for v in sl['modes_hz'][:3])} Hz; "
          f"contacts stuck: {', '.join(f'{v:.0f}' for v in st['modes_hz'][:3])} Hz. Each contact's force swing over its "
          f"{f0.min():.0f} N preload at {', '.join(f'{r:,.0f}' for r in RPMS)} rpm: "
          f"{', '.join(f'{v:.0f}' for v in sl['swing_over_preload'])} (sliding) and "
          f"{', '.join(f'{v:.0f}' for v in st['swing_over_preload'])} (stuck), with {ZETA:g} damping. A linear model "
          "stops applying once a contact opens; it shows only that nothing between the motor and the seat isolates it.",
          "", "**The pins:** each contact carries " + f"{f0.min():.1f}-{f0.max():.1f} N at the drawn pull, a peak "
          f"Hertz pressure of {hertz_p0(f0.max()) / 1e9:.1f} GPa ({hertz_p0(stat_pre(108.0)) / 1e9:.1f} GPa at 108 N). "
          "Contact yield starts near 1.6 times the softer part's yield strength (Johnson, *Contact Mechanics*, 1985, "
          "ch. 6):"]
    for name, (y0, y1) in PIN_YIELD.items():
        L.append(f"- {name}: yield about {y0 / 1e9:.1f}-{y1 / 1e9:.1f} GPa (estimate), so first yield at "
                 f"{1.6 * y0 / 1e9:.1f}-{1.6 * y1 / 1e9:.1f} GPa.")
    L += ["", "## What the vibration means", "",
          f"- **The seat will open during every dose** (model). Statically it holds {on46:.1f}-{stat[PULL_DRAWN][1]:.1f} N "
          f"at the motor and the motor turns {F[0]:.0f}-{F[2]:.0f} N. The rigid body's lowest modes, "
          f"{lo:.0f} Hz and up, sit in the motor's {RPMS[0] / 60:.0f}-{RPMS[2] / 60:.0f} Hz, so the arm passes the force "
          f"on, and near resonance raises it. The arm's own bending, about 3 times the seat's compliance at the "
          "blade (`out/arm_fe.md`), lowers the real modes, perhaps to 60-100 Hz (estimate). With one mode there, "
          f"about {min(passed):.0f}-{max(passed):.0f} N still reaches the seat. To cut it below the onset the arm and "
          "hopper would need every mode "
          f"under about {f_iso:.0f} Hz: an arm 10-30 times softer than the blade's height needs.",
          f"- **More pull or a bigger seat doesn't fix it.** 300 N, nearly three times the two magnets' rating, holds "
          f"{stat[300.0][0]:.1f}-{stat[300.0][1]:.1f} N. The 14 mm seat holds {big_m[46.0][0]:.1f}-{big_m[46.0][1]:.1f} N "
          f"at 46 N of pull and {big_m[108.0][0]:.1f}-{big_m[108.0][1]:.1f} N at 108 N. Turning the motor 90° helps less "
          "than a factor of 2. The twist about z through the seat's small radius sets it, as for the crash release.",
          "- **It matters only through the re-seat.** The vibrator runs at the left park and is braked before the cord "
          "reaches the plate (config.py), so the seat has the move out to settle. Each stroke then carries the "
          "re-seat's scatter, and every dose hammers the contacts. T1b's dosing run (T1 at point C with a dose "
          "before each stroke) and its early bench check measure the first; the bench check repeated after 3,000 "
          "doses measures the second (T2 can't: with AlSi10Mg in air the brushed vibrator stays off).",
          f"- **The 416 pins are at their limit before any chatter:** {hertz_p0(f0.max()) / 1e9:.1f} GPa against first "
          f"yield at about {1.6 * PIN_YIELD['416, Rockwell C36 (first drawn)'][0] / 1e9:.1f}-"
          f"{1.6 * PIN_YIELD['416, Rockwell C36 (first drawn)'][1] / 1e9:.1f} GPa, so the balls dent them, and the "
          "dents grow under chatter. Hardened 52100 pins (same size) stay elastic up to about "
          f"{(1.6 * PIN_YIELD['52100, Rockwell C52 min'][0] / hertz_p0(f0.max())) ** 3:.0f} times the drawn preload.",
          "- **If T1b's dosing run fails:** run the vibrator slower (its force falls with the speed squared, if the "
          "hopper still doses), or bolt the arm to the carriage and give up the breakaway. A hard hit then peaks at "
          "39-71 N at 40 mm/s on the T3 and Ø40 arms, against the X-LSM150A's 28-101 N at 26 mm/s (`out/requirements.md` "
          "§3, upper bounds), and the motor pushes on, up to "
          "about 200 N at stall, until the CL42T's position-error alarm trips: that limit would have to be set tight "
          "and tested."]
    (OUT / "seat_statics.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
