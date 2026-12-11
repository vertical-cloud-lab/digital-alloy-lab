"""v2.1 (#363 item 2): the vibration motor's cable at several hopper positions, for chapter 4's recoater strokes.

The cable leaves the motor on the hopper and runs in a rolling loop to a fixed clamp, so it does not move rigidly with
the hopper: its moving end goes with the carriage, its fixed end stays, and the loop's U rolls at half the carriage's
speed (`mp_model.motor_loop`). Version 2 moved it with the hopper as one rigid body, through the box wall (24.2 mm in
the frame audit). Here `ft_model.build(state, bed=bed, hx=x)` is run at N hopper positions from the left park to the
right park, and the cable's mesh at each is kept; story3 blends between the two nearest (the same vertices in the same
order at every position: the cable is the same sweep) as the hopper moves.

    python motor_cable.py [FT-1]      # -> $FT_VIDEO/cache/v2-motorcable-<key>-<model hash>.pkl
"""
from __future__ import annotations

import pickle
import sys
import time

import numpy as np

import story3 as ST

NAME = "Vibration motor cable"
N = 9


def path(key):
    return ST.S.CACHE / f"v2-motorcable-{key}-{ST.model_sig()}.pkl"


def build(key="FT-1"):
    state, bed = ST.VARIANTS[key]
    left, right = ST._parks(key)
    out = []
    for x in np.linspace(left, right, N):
        t0 = time.time()
        ps = [p for p in ST.M.build(state, bed=bed, hx=float(x)) if p.name.startswith(NAME)]
        if len(ps) != 1:
            raise SystemExit(f"{key} hx {x:.1f}: {len(ps)} parts named {NAME}")
        V, F = ST.S.tess(ps[0].shape)
        out.append(dict(hx=float(x), V=np.asarray(V, np.float32), F=np.asarray(F, np.int32), name=ps[0].name))
        print(f"{key} hx {x:7.2f}: {len(V)} vertices, {len(F)} triangles ({time.time() - t0:.0f} s)", flush=True)
    # the same vertices in the same order at every position (each moves at most as far as the carriage); the
    # tessellator splits some quads along the other diagonal, so the triangles are not identical, and story3 draws
    # every position with the drawn part's own triangles
    same = all(len(o["V"]) == len(out[0]["V"]) for o in out)
    mv = [float(np.abs(o["V"] - out[0]["V"]).max()) for o in out]
    same = same and all(m <= abs(o["hx"] - out[0]["hx"]) + 1.0 for m, o in zip(mv, out))
    print("same vertices in the same order at every position:", same, flush=True)
    path(key).write_bytes(pickle.dumps(dict(frames=out, same=same, left=left, right=right), protocol=4))
    return out


def load(key="FT-1"):
    p = path(key)
    if not p.exists():
        return None
    return pickle.loads(p.read_bytes())


if __name__ == "__main__":
    for k in sys.argv[1:] or ["FT-1"]:
        build(k)
