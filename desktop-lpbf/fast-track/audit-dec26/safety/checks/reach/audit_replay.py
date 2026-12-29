"""Replay of the audit's fullfield.py logic (re-typed, not imported), to attribute differences. Two switches:
dz = 0 (the audit's lid-mounted heights, lid underside 148.12) or 15.70 (the CAD's levels(): lid underside 163.82);
head = (0.26, 0.40) as the audit, or (0.35, 0.35), or None.
    python audit_replay.py
"""
import math
import numpy as np

F = 254.4
AXIS = np.array([0.0, -30.0])
N_FS = 1.4496
DECK = (-181.0, 125.0, -77.5, 167.5)
T = 0.075 * 25.4
BOX = (-28 - (16 * 25.4 - 2 * T) / 2, -28 + (16 * 25.4 - 2 * T) / 2, 45 - (12 * 25.4 - 2 * T) / 2, 45 + (12 * 25.4 - 2 * T) / 2)
BED = (-68.0, 68.0, -52.0, 54.0)


def openings(dz):
    return [("holder", 125.5, 130.0, -3.0, 92.0, "holder"), ("holder", 131.0, 142.12 + dz, -3.0, 92.0, "holder"),
            ("clamp ring", 142.12 + dz, 148.12 + dz, -6.5, 90.0, "ring"), ("door bore", 148.12 + dz, 150.03 + dz, -6.5, 94.0, "door"),
            ("window ring", 150.03 + dz, 152.03 + dz, -6.5, 90.0, "door"), ("window CA", 152.03 + dz, 157.03 + dz, -6.5, 90.0, "door"),
            ("flange", 157.53 + dz, 163.53 + dz, -10.0, 88.0, "tube"), ("spigot", 163.53 + dz, 166.53 + dz, -10.0, 88.0, "tube"),
            ("tube", 166.53 + dz, 285.06, -10.0, 88.0, "tube"), ("collar", 285.06, 294.06, -10.0, 80.0, "tube")]


def run(case, k, dz, head, step=0.5):
    groups, glass, holder = case
    zlid = 148.12 + dz
    hx, hy = (F * head[0], F * head[1]) if head else (200.0, 200.0)
    X, Y = np.meshgrid(np.arange(-hx, hx + 1e-6, step), np.arange(-30 - hy, -30 + hy + 1e-6, step))
    P = np.stack([X.ravel(), Y.ravel()], 1)
    at = lambda h: AXIS + (P - AXIS) * (1 - k * h / F)
    ok = np.ones(len(P), bool)
    for nm, z0, z1, cy, d, g in openings(dz):
        if g not in groups:
            continue
        for z in (z0, z1):
            h = z
            if glass:
                h = z - (1.0 * (1 - 1 / N_FS) if z >= 131.0 else 0) - (5.0 * (1 - 1 / N_FS) if z >= 157.03 + dz else 0)
            c = at(h)
            ok &= np.hypot(c[:, 0], c[:, 1] - cy) <= d / 2
    P = P[ok]
    at = lambda h: AXIS + (P - AXIS) * (1 - k * h / F)
    onbed = (P[:, 0] >= BED[0]) & (P[:, 0] <= BED[1]) & (P[:, 1] >= BED[2]) & (P[:, 1] <= BED[3])
    q = at(-52.7)
    ondeck = ~onbed & (q[:, 0] >= DECK[0]) & (q[:, 0] <= DECK[1]) & (q[:, 1] >= DECK[2]) & (q[:, 1] <= DECK[3])
    off = ~onbed & ~ondeck
    lid = at(2 * -52.7 - zlid)[ondeck]
    lip = at(2 * -52.7 - 125.5)[ondeck]
    if holder:
        back = np.hypot(lip[:, 0], lip[:, 1] + 3) <= 46
        under = ~back & (np.hypot(lip[:, 0], lip[:, 1] + 3) <= 60)
    else:
        back = np.hypot(lid[:, 0], lid[:, 1] + 6.5) <= 45
        under = np.zeros(len(lid), bool)
    onlid = ~back & ~under
    far = np.hypot(lid[onlid, 0], lid[onlid, 1] + 6.5).max() if onlid.any() else float("nan")
    qd = q[~onbed]
    return dict(front_bed=P[:, 1].min(), front_deck=q[:, 1].min(), margin_front=q[:, 1].min() + 77.5, x_deck=np.abs(q[:, 0]).max(),
                back_deck=q[:, 1].max(), n_floor=int(off.sum()) * step * step, lid_far=far,
                far_axis=np.hypot(q[:, 0], q[:, 1] + 30).max())


CASES = {"A holder+window": (("holder", "ring", "door", "tube"), True, True), "B holder off": (("ring", "door", "tube"), True, False),
         "C holder, clamp ring, glass out": (("door", "tube"), False, False)}
for cn, case in CASES.items():
    for k in (0.58, 0.645, 0.86):
        for dz, head, lab in ((0.0, (0.26, 0.40), "audit heights, audit head"), (15.70, (0.26, 0.40), "CAD heights, audit head"),
                              (15.70, (0.35, 0.35), "CAD heights, +-0.35"), (15.70, None, "CAD heights, unlimited")):
            r = run(case, k, dz, head)
            print(f"{cn:32s} k {k:5.3f} {lab:28s} front@bed {r['front_bed']:7.1f} front@deck {r['front_deck']:7.2f} margin {r['margin_front']:6.2f} "
                  f"back@deck {r['back_deck']:7.2f} |x|@deck {r['x_deck']:7.2f} far-from-axis@deck {r['far_axis']:7.2f} floor mm2 {r['n_floor']:6.1f} lid far {r['lid_far']:6.1f}")
