"""Can the T3 plate come out with its rod and bars (README section 3.3: "each build's bars come out with the plate and
rod") under the Wiegmann lid held at its 23.5 degree limit, with the scan head in place?

2D search in the box's cross-section through the bed (u = model y - 45, front at -152.4, hinge side +; z up from the
outside of the box's back), the same frame and tub as deck_entry.py. The object is the plate stack (51 wide, 30 tall,
with 11 mm bars on top) with the rod under it (12.7 wide, 8.5 mm in front of the plate's center). It starts lifted
until the rod's end is level with the well block's top, and has to reach a pose outside the front wall.
Rod lengths below the plate: 76.6 mm (MK-06a as drawn, 84.6 with 8.0 in the socket) and 152 mm (a 160 mm rod, the
length PR 562's drive layout needs).

Run: python plate_liftout.py  ->  plate_liftout.json
"""
import json
from collections import deque

import numpy as np
from shapely.geometry import box
from shapely.ops import unary_union
from shapely import affinity, prepared

T = 1.88
HINGE = (152.4 - 6.85, 208.28)
ZP = 64.58                      # powder plane above the outside of the back: 1.88 wall + 10 deck + 12.7 + 40


def tub():
    return unary_union([box(-152.4, 0, 152.4, T), box(-152.4, 0, -152.4 + T, 203.2), box(152.4 - T, 0, 152.4, 203.2),
                        box(-152.4, 201.32, -117.48, 203.2), box(117.48, 201.32, 152.4, 203.2),
                        box(-117.48 - T, 201.32, -117.48, 223.55), box(117.48, 201.32, 117.48 + T, 223.55),
                        box(-123.83, 221.67, -117.48, 223.55), box(117.48, 221.67, 123.83, 223.55)])


def bed():
    return unary_union([box(-122.5, T, -55.0, T + 10), box(-35.0, T, 122.5, T + 10),          # deck, rod hole 20
                        box(-82.0, ZP - 40, -62.1, ZP), box(-10.9, ZP - 40, 9.0, ZP),          # well block's walls
                        box(-105.0, ZP, -69.0, ZP + 14.0), box(-4.0, ZP, 16.0, ZP + 15.0),     # nozzle, collector
                        box(20.0, T + 10, 110.0, T + 10 + 45.0)])                              # recoater stage and shield (bbox)


def lid(deg, holder=True):
    parts = [box(-131.85, 227.57, 131.85, 229.45), box(-131.85, 207.23, -131.85 + T, 229.45),
             box(131.85 - T, 207.23, 131.85, 229.45), box(-127.0, 221.22, -114.3, 227.57),
             box(114.3, 221.22, 127.0, 227.57), box(-51.5 - 60, 221.57, -51.5 + 60, 227.57)]
    if holder:
        parts.append(box(-51.5 - 60, 227.57 - 35.7, -51.5 + 60, 227.57))
    return affinity.rotate(unary_union(parts), -deg, origin=HINGE)


def obj(u, z, deg, rod):
    """reference point: the rod's axis at the heater plate's underside"""
    g = unary_union([box(-17.0, 0.0, 34.0, 41.0), box(-6.35, -rod, 6.35, 0.0)])
    return affinity.translate(affinity.rotate(g, deg, origin=(0, 0)), u, z)


def search(lid_deg, rod, holder=True, clear=1.0, du=4.0, dz=4.0, da=3.0):
    obs = unary_union([tub(), bed(), lid(lid_deg, holder)]).buffer(clear)
    pobs = prepared.prep(obs)
    u0, z0 = -45.0, ZP + rod + clear + 1.0                      # lifted: the rod's end just over the block's top
    lift = z0 - (ZP - 30.0)
    start_ok = not pobs.intersects(obj(u0, z0, 0.0, rod))
    # the straight lift itself: the plate's sweep above the bore, against the lid and what hangs from it
    sweep = box(u0 - 17.0, ZP, u0 + 34.0, z0 + 41.0)
    lift_gap = lid(lid_deg, holder).distance(sweep)
    if not start_ok:
        return dict(lift_mm=round(lift, 1), straight_lift_clear=False, gap_above_mm=round(lift_gap, 1), out=False)
    us = np.arange(-340.0, 60.0 + 1e-6, du)
    zs = np.arange(60.0, 480.0, dz)
    angs = np.arange(-180.0, 180.0, da)
    free = {}

    def ok(i, j, k):
        if (i, j, k) not in free:
            free[(i, j, k)] = not pobs.intersects(obj(us[i], zs[j], angs[k], rod))
        return free[(i, j, k)]

    s = (int(np.argmin(abs(us - u0))), int(np.argmin(abs(zs - z0))), int(np.argmin(abs(angs))))
    if not ok(*s):
        s = (s[0], s[1] + 1, s[2])
        if not ok(*s):
            return dict(lift_mm=round(lift, 1), straight_lift_clear=True, gap_above_mm=round(lift_gap, 1), out=False, note="start cell blocked")
    seen, q, goal = {s: None}, deque([s]), None
    while q:
        cur = q.popleft()
        i, j, k = cur
        if us[i] <= -300.0:
            goal = cur
            break
        for di, dj, dk in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            n = (i + di, j + dj, (k + dk) % len(angs))
            if not (0 <= n[0] < len(us) and 0 <= n[1] < len(zs)) or n in seen or not ok(*n):
                continue
            seen[n] = cur
            q.append(n)
    out = dict(lift_mm=round(lift, 1), straight_lift_clear=True, gap_above_mm=round(lift_gap, 1), out=goal is not None)
    if goal is not None:
        path, c = [], goal
        while c is not None:
            path.append(c)
            c = seen[c]
        out["max_tilt_deg"] = float(max(abs(angs[k]) for _, _, k in path))
        out["steps"] = len(path)
    return out


if __name__ == "__main__":
    res = {}
    for rod in (76.6, 152.0):
        for lid_deg in (23.5, 20.0):
            for holder in (True, False):
                key = f"rod {rod} below the plate, lid {lid_deg} deg, cover-slide holder {'on' if holder else 'off'}"
                res[key] = search(lid_deg, rod, holder)
                print(key, res[key], flush=True)
    json.dump(res, open(__file__.replace(".py", ".json"), "w"), indent=1)
