#!/usr/bin/env python3
"""Worst-case melt pool: a smooth liquid cap of any curvature, anywhere under the beam (issue 514).

The flat plate is not a cat's eye for CuDED-1, because the head runs about 19 mm out of focus. A curved pool can be:
a mirror whose radius matches the beam's wavefront at the work (a dome of radius |defocus| when the focus sits below
the surface, a dish when it sits above) sends the light straight back along every ray, so the fiber is re-imaged
onto itself. This script scans cap curvature (concave and convex), the cap's offset from the beam axis along the tilt
plane, head tilt and the sign of the defocus, and records the core and cladding watts. The envelope over the caps is
the worst a smooth pool can do; run_bead.py then asks which caps a real DED pool resembles.

Cap: spherical, base width 2.5 mm (estimate: CuDED-1's 1.5 mm spot with a pool a little wider), liquid Cu at the
melt-pool model's low absorptance (R 0.90, the worst case; other alloys scale with their R, within a few %), on a
polished Cu plate. Ideal lenses (the worst case for re-imaging; the head's real lenses are run at the worst points).

    python run_pool_scan.py            # about 10 min on two processes
    python run_pool_scan.py --quick    # coarse check, about 1 min
Writes out/pool_scan.json.
"""
from __future__ import annotations

import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import head as H  # noqa: E402
import materials as M  # noqa: E402
import surfaces as S  # noqa: E402

QUICK = "--quick" in sys.argv
WHICH = H.head_arg()
N = 40_000 if QUICK else 100_000
TILTS = [0, 3, 6, 10, 15]
DEFOCUS = [19.0, -19.0]
RADII = [5, 10, 15, 17, 18, 18.5, 19, 19.5, 20, 21, 23, 26, 35, 60, 150]
OFFSETS = [-2.5, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5]
W_POOLS = [2.5, 4.0]     # pool base width, mm (estimate: 2.5 for a track, 4 for a wide pool on a pad)
if QUICK:
    RADII = [10, 17, 19, 21, 35, 150]
    OFFSETS = [-1.0, 0.0, 1.0]
    W_POOLS = [2.5]

_HEADS = {}


def head(lens, dz):
    key = (lens, dz)
    if key not in _HEADS:
        _HEADS[key] = H.trim_focus(H.make(WHICH, lens=lens, defocus=dz))
    return _HEADS[key]


def one(args):
    lens, dz, tilt, Rc, y0, wp, n, seed = args
    cu = M.states("Cu")
    h = head(lens, dz)
    work = S.Cap(Rc, wp, cu["liquid_hi"], cu["polished"], y0=y0, tilt_deg=tilt, azim_deg=0.0)
    tal, _ = H.run(h, work, n=n, seed=seed)
    keys = ["core", "cladding", "ferrule", "qbh_face", "tip_face", "bore", "chamber", "reflected"]
    return dict(lens=lens, defocus=dz, tilt=tilt, Rc=Rc, y0=y0, w=wp,
                **{k: round(tal.get(k, 0.0), 4) for k in keys})


def main():
    t0 = time.time()
    jobs = []
    seed = 100
    for wp in W_POOLS:
        for dz in DEFOCUS:
            for tilt in TILTS:
                for R in RADII:
                    for sgn in (+1, -1):
                        for y0 in OFFSETS:
                            if abs(y0) >= wp / 2:          # the beam axis must land on the pool
                                continue
                            seed += 1
                            jobs.append(("ideal", dz, tilt, sgn * R, y0, wp, N, seed))
                seed += 1
                jobs.append(("ideal", dz, tilt, math.inf, 0.0, wp, N, seed))     # flat pool
    with ProcessPoolExecutor(max_workers=2) as ex:
        rows = list(ex.map(one, jobs, chunksize=8))
    # worst points re-run with the head's real lenses and more rays
    worst = {}
    for r in rows:
        k = (r["w"], r["defocus"], r["tilt"])
        if k not in worst or r["core"] > worst[k]["core"]:
            worst[k] = r
    jobs2 = []
    for (wp, dz, tilt), r in worst.items():
        seed += 1
        jobs2.append(("ideal", dz, tilt, r["Rc"], r["y0"], wp, 4 * N, seed))
        jobs2.append((H.REAL_LENS[WHICH], dz, tilt, r["Rc"], r["y0"], wp, 4 * N, seed))
    with ProcessPoolExecutor(max_workers=2) as ex:
        rows2 = list(ex.map(one, jobs2))
    env = []
    for wp in W_POOLS:
        for dz in DEFOCUS:
            for tilt in TILTS:
                sub = [r for r in rows if r["defocus"] == dz and r["tilt"] == tilt and r["w"] == wp]
                plaus = [r for r in sub if abs(r["y0"]) <= 1.25]
                env.append(dict(w=wp, defocus=dz, tilt=tilt,
                                core_max=max(r["core"] for r in sub), clad_max=max(r["cladding"] for r in sub),
                                core_max_plausible=max(r["core"] for r in plaus),
                                clad_max_plausible=max(r["cladding"] for r in plaus),
                                worst=max(sub, key=lambda r: r["core"]),
                                flat=[r for r in sub if not math.isfinite(r["Rc"])][0]))
    out = dict(note=__doc__.split("\n\n")[0], n_rays=N, w_pools=W_POOLS, radii=RADII, offsets=OFFSETS,
               rows=rows, worst_rerun=rows2, envelope=env, seconds=round(time.time() - t0, 1))
    (HERE / "out").mkdir(exist_ok=True)
    name = H.out_name("pool_scan", WHICH, QUICK)
    (HERE / "out" / name).write_text(json.dumps(out, indent=1, default=lambda x: None if x != x else x))
    for e in env:
        w = e["worst"]
        print(f"w {e['w']} defocus {e['defocus']:+5.1f} tilt {e['tilt']:2d}: core max {e['core_max']:7.2f} W "
              f"(|offset|<=1.25: {e['core_max_plausible']:7.2f}) clad max {e['clad_max']:7.2f}  worst Rc {w['Rc']} y0 {w['y0']}; "
              f"flat pool core {e['flat']['core']:.2f} clad {e['flat']['cladding']:.2f}")
    for r in rows2:
        print("rerun", r)
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
