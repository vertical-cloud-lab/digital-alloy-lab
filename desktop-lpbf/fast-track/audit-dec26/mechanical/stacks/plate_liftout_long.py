"""The long-rod case of plate_liftout.py again, without asking for a straight lift: the search starts with the rod's
end just clear of the gland (level with the floor's inside, still inside the deck's 20 mm hole and the block's bore)
and may tilt as it rises. Finer grid (2 mm, 1.5 degrees), 0.5 mm clearance.

Run: python plate_liftout_long.py  ->  plate_liftout_long.json
"""
import json
from collections import deque
import numpy as np
from shapely.ops import unary_union
from shapely import prepared
from plate_liftout import tub, bed, lid, obj, ZP, T

def search(lid_deg, rod, holder, clear=0.5, du=2.0, dz=2.0, da=1.5):
    obs = unary_union([tub(), bed(), lid(lid_deg, holder)]).buffer(clear)
    pobs = prepared.prep(obs)
    us = np.arange(-340.0, 60.0 + 1e-6, du) - 1.0            # the grid passes through u -45, the rod's axis
    zs = np.arange(T + rod + 2.0, 520.0, dz)
    angs = np.arange(-180.0, 180.0, da)
    free = {}
    def ok(i, j, k):
        if (i, j, k) not in free:
            free[(i, j, k)] = not pobs.intersects(obj(us[i], zs[j], angs[k], rod))
        return free[(i, j, k)]
    s = (int(np.argmin(abs(us + 45.0))), 0, int(np.argmin(abs(angs))))
    if not ok(*s):
        return dict(start_free=False)
    seen, q, goal = {s: None}, deque([s]), None
    top = 0.0
    while q:
        cur = q.popleft(); i, j, k = cur
        if us[i] <= -300.0:
            goal = cur; break
        for di, dj, dk in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            n = (i + di, j + dj, (k + dk) % len(angs))
            if not (0 <= n[0] < len(us) and 0 <= n[1] < len(zs)) or n in seen or not ok(*n):
                continue
            seen[n] = cur; q.append(n)
    out = dict(start_free=True, out=goal is not None, states=len(seen),
               highest_reference_mm=float(max(zs[j] for _, j, _ in seen)))
    if goal is not None:
        path, c = [], goal
        while c is not None:
            path.append(c); c = seen[c]
        out["max_tilt_deg"] = float(max(abs(angs[k]) for _, _, k in path)); out["steps"] = len(path)
    return out

if __name__ == "__main__":
    res = {}
    for rod in (152.0, 120.0, 100.0):
        for lid_deg, holder in ((23.5, True),):
            key = f"rod {rod} below the plate, lid {lid_deg} deg, cover-slide holder {'on' if holder else 'off'}"
            res[key] = search(lid_deg, rod, holder); print(key, res[key], flush=True)
    json.dump(res, open(__file__.replace(".py", ".json"), "w"), indent=1)
