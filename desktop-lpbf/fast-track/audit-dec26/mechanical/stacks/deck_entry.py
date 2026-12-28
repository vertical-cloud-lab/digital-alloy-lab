"""Can the deck plate (306 x 245 x 10) go into the Wiegmann box through the front slot with the lid held open
under the lens (about 24.7 degrees), or must it go in before the head is hung?

A 2D search in the box's cross-section (u across the 12 in. width, front at -152.4, hinge at +152.4; z up from
the outside of the back). The plate is a 245 x 10 rectangle (its 306 length runs along the hinge and clears the
336.6 mm opening by 30.6 mm). Obstacles: tub walls, floor, rim flange, lip, the lid's skin, skirts and gasket,
the window stack's inner ring and cover-slide holder hanging under the lid, and the front studs. Breadth-first
search over (u, z, tilt) on a grid from a start pose outside the front to the seated pose.

Run: python deck_entry.py  ->  deck_entry.json, deck_entry.png
"""
import json
import math
import sys
from collections import deque

import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely import affinity, prepared

T = 1.88
HINGE = (152.4 - 6.85, 208.28)


def tub(studs=True):
    parts = [box(-152.4, 0, 152.4, T),                                   # back (the floor)
             box(-152.4, 0, -152.4 + T, 203.2), box(152.4 - T, 0, 152.4, 203.2),          # walls
             box(-152.4, 201.32, -117.48, 203.2), box(117.48, 201.32, 152.4, 203.2),      # rim flange
             box(-117.48 - T, 201.32, -117.48, 223.55), box(117.48, 201.32, 117.48 + T, 223.55),   # lip
             box(-123.83, 221.67, -117.48, 223.55), box(117.48, 221.67, 123.83, 223.55)]           # lip's land
    if studs:
        parts.append(box(-92.075 - 4.2, T, -92.075 + 4.2, T + 41.3))     # a front stud (the back two are cut off)
    return unary_union(parts)


def lid(deg, holder=True):
    parts = [box(-131.85, 227.57, 131.85, 229.45),                       # skin
             box(-131.85, 207.23, -131.85 + T, 229.45), box(131.85 - T, 207.23, 131.85, 229.45),   # skirts
             box(-127.0, 221.22, -114.3, 227.57), box(114.3, 221.22, 127.0, 227.57),               # gasket bead
             box(-51.5 - 60, 221.57, -51.5 + 60, 227.57)]                # inner clamp ring, diameter 120
    if holder:
        parts.append(box(-51.5 - 60, 227.57 - 35.7, -51.5 + 60, 227.57)) # cover-slide holder under the ring
    g = unary_union(parts)
    return affinity.rotate(g, -deg, origin=HINGE)                        # front edge lifts


def plate(u, z, deg, w=245.0, t=10.0):
    p = box(-w / 2, -t / 2, w / 2, t / 2)
    p = affinity.rotate(p, deg, origin=(0, 0))
    return affinity.translate(p, u, z)


def search(lid_deg, holder=True, studs=True, clear=1.0, du=4.0, dz=4.0, da=2.0):
    obs = unary_union([tub(studs), lid(lid_deg, holder)]).buffer(clear)
    pobs = prepared.prep(obs)
    us = np.arange(-420.0, 60.0 + 1e-6, du)
    zs = np.arange(1.88 + 5.0 + clear, 420.0, dz)
    angs = np.arange(-60.0, 60.0 + 1e-6, da)
    free = {}

    def ok(i, j, k):
        key = (i, j, k)
        if key not in free:
            free[key] = not pobs.intersects(plate(us[i], zs[j], angs[k]))
        return free[key]

    # goal: flat, centered on the deck's place (deck spans u -122.5..122.5), just above the studs' tops or on the floor
    k0 = int(np.argmin(abs(angs)))
    zg = (T + 41.3 + 5.0 + clear + 2.0) if studs else (T + 5.0 + clear)
    gi, gj = int(np.argmin(abs(us - 0.0))), int(np.argmin(abs(zs - zg)))
    # start: outside the front, level with the slot
    si, sj = 0, int(np.argmin(abs(zs - 300.0)))
    if not ok(si, sj, k0):
        return None
    seen = {(si, sj, k0): None}
    q = deque([(si, sj, k0)])
    goal = None
    while q:
        cur = q.popleft()
        i, j, k = cur
        if abs(i - gi) <= 1 and abs(j - gj) <= 1 and k == k0:
            goal = cur
            break
        for di, dj, dk in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            n = (i + di, j + dj, k + dk)
            if not (0 <= n[0] < len(us) and 0 <= n[1] < len(zs) and 0 <= n[2] < len(angs)):
                continue
            if n in seen or not ok(*n):
                continue
            seen[n] = cur
            q.append(n)
    if goal is None:
        return None
    path = []
    c = goal
    while c is not None:
        path.append((float(us[c[0]]), float(zs[c[1]]), float(angs[c[2]])))
        c = seen[c]
    return path[::-1]


if __name__ == "__main__":
    res = {}
    for lid_deg in (24.7, 23.9, 20.0, 16.0, 12.0):
        for holder in (True, False):
            p = search(lid_deg, holder)
            res[f"lid {lid_deg} deg, cover-slide holder {'on' if holder else 'off'}"] = (
                None if p is None else {"steps": len(p), "max_tilt_deg": max(abs(a) for _, _, a in p)})
            print(lid_deg, holder, None if p is None else len(p), flush=True)
            if lid_deg == 24.7 and holder and p is not None:
                keep = p
    json.dump(res, open(__file__.replace(".py", ".json"), "w"), indent=1)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(9, 6.5))
        for g, c in ((tub(), "#444444"), (lid(24.7), "#1f77b4")):
            for poly in (g.geoms if hasattr(g, "geoms") else [g]):
                x, y = poly.exterior.xy
                ax.fill(x, y, color=c, alpha=0.8)
        for n, (u, z, a) in enumerate(keep):
            if n % 9 == 0 or n == len(keep) - 1:
                x, y = plate(u, z, a).exterior.xy
                ax.plot(x, y, color="#d62728", lw=0.8, alpha=0.3 + 0.7 * n / len(keep))
        ax.set_aspect("equal")
        ax.set_xlabel("across the box, mm (front at -152.4, hinge at +152.4)")
        ax.set_ylabel("above the outside of the back, mm")
        ax.set_title("Deck plate (245 x 10 section) entering under the lid open 24.7 deg (Wiegmann, studs 41 mm)")
        ax.grid(alpha=0.3)
        fig.tight_layout()
        fig.savefig(__file__.replace(".py", ".png"), dpi=110)
    except Exception as e:      # the picture is optional
        print("no picture:", e, file=sys.stderr)
