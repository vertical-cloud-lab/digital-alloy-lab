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

Run:  python seat_statics.py    (numpy and scipy)  ->  ../out/seat_statics.md
"""
from __future__ import annotations

import math
import pathlib
import sys

import numpy as np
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
          "- **The crash limit (20 N) holds with room to spare.** The risk runs the other way: the seat must hold "
          f"while spreading, with {worst:.1f} N of margin against 0.4 N of drag, and against the vibration motor.",
          f"- **Tipping forward** takes {on['dn_on']:.1f} N pulled down at the blade (onset), and lifting it "
          f"{on['up_on']:.1f} N pushed up. The powder pushes up 0.2-0.8 N along the cord (bed-recoater FE note).",
          f"- **A larger seat** (14 mm radius, the foot grown to keep the balls on it) gives {big[46.0]:.1f}-"
          f"{big15[46.0]:.1f} N at 46 N of pull and {big[108.0]:.1f}-{big15[108.0]:.1f} N at 108 N. The magnets' "
          "position matters less: moving them forward unloads the back ball.",
          "- T1b measures the release along x, the tip, the hold under vibration and the re-seat, and sets the "
          "shims."]
    (OUT / "seat_statics.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
