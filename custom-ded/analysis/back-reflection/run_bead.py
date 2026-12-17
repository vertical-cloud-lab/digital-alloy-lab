#!/usr/bin/env python3
"""Realistic DED pools: a blown-powder track's pool under the tilted head, in every scan direction (issue 514).

The LPBF study's main correction was that a pool's front wall, not its apex, decides the return, and that the scan
direction relative to the tilt can cancel the tilt (desktop-lpbf back-reflection README section 10.4). Here the pool
is surfaces.Bead: its surface rises from the plate at the pool's front edge (xf ahead of the beam axis) to the bead
height h over Lr, with a parabolic cross-section of width w. Three modes: a single track on a plate, the top of a
thin wall, and a track beside the previous one on a pad (hatch 1.2 mm). Three bead shapes (estimates around
CuDED-1's 1.5 mm spot and 0.5 mm layers; custom-ded/sim/meltpool's IR source uses 1 mm tracks and 0.5 mm layers):

    low      w 2.5  h 0.3  Lr 2.5  xf 1.0   wide and flat: the most mirror-like
    nominal  w 2.0  h 0.5  Lr 2.0  xf 0.9
    tall     w 1.8  h 0.8  Lr 1.5  xf 0.8

Scan directions: 12, every 30 degrees, measured from the axis the head tilts about (0: the head leans across the
track; 90 and 270: it leans along the track, pushing or dragging). Tilts 0, 3, 6, 10, 15 degrees; focus 19 mm above
(+) or below (-) the surface; the head's real lenses (biconvex on Heads B and C, plano-convex on A). Pool: liquid Cu
at the melt-pool model's low absorptance (R 0.90, the worst case); the bead behind the pool is hot solid Cu, the plate
oxidized Cu. NAB and CuNi 90/10 pools are re-run at the worst points of each mode and tilt.

    python run_bead.py            # about 15-25 min on two processes
    python run_bead.py --quick    # coarse check
Writes out/bead.json.
"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import head as H  # noqa: E402
import materials as M  # noqa: E402
import surfaces as S  # noqa: E402

QUICK = "--quick" in sys.argv
WHICH = H.head_arg()
N = 12_000 if QUICK else 40_000
TILTS = [0, 3, 6, 10, 15]
DEFOCUS = [19.0, -19.0]
AZIMS = list(range(0, 360, 30)) if not QUICK else [0, 90, 180, 270]
SHAPES = {"low": dict(w=2.5, h=0.3, Lr=2.5, xf=1.0), "nominal": dict(w=2.0, h=0.5, Lr=2.0, xf=0.9),
          "tall": dict(w=1.8, h=0.8, Lr=1.5, xf=0.8)}
MODES = ["plate", "wall", "pad"]
KEYS = ["core", "cladding", "fiber_unguided", "ferrule", "qbh_face", "collimator_housing", "collimator_mount",
        "upper_tube", "focus_mount", "lower_tube", "window_mount", "window_abs", "drawer", "bore", "tip_face",
        "outer_cone", "chamber", "work_abs", "reflected", "on_work", "through_window", "mon_tap"]

_HEADS = {}


def head(dz):
    if dz not in _HEADS:
        _HEADS[dz] = H.trim_focus(H.make(WHICH, defocus=dz))
    return _HEADS[dz]


def one(args):
    alloy, mode, shape, dz, tilt, az, n, seed = args
    st = M.states(alloy)
    sub = M.states("Cu")["oxidized"] if alloy == "Cu" else st["oxidized"]
    work = S.Bead(mat_pool=st["liquid_hi"], mat_solid=st["hot"], mat_sub=sub, mode=mode, hatch=1.2,
                  tilt_deg=tilt, azim_deg=az, **SHAPES[shape])
    tal, _ = H.run(head(dz), work, n=n, seed=seed)
    return dict(alloy=alloy, mode=mode, shape=shape, defocus=dz, tilt=tilt, azim=az,
                **{k: round(tal.get(k, 0.0), 4) for k in KEYS})


def main():
    t0 = time.time()
    jobs, seed = [], 7000
    for mode in MODES:
        for shape in SHAPES:
            for dz in DEFOCUS:
                for tilt in TILTS:
                    for az in (AZIMS if tilt else [0]):
                        seed += 1
                        jobs.append(("Cu", mode, shape, dz, tilt, az, N, seed))
    with ProcessPoolExecutor(max_workers=2) as ex:
        rows = list(ex.map(one, jobs, chunksize=4))
    # worst case per mode and tilt (over shapes, defocus signs, scan directions): re-run with 4x rays, all alloys
    worst = {}
    for r in rows:
        k = (r["mode"], r["tilt"])
        if k not in worst or r["core"] + r["cladding"] > worst[k]["core"] + worst[k]["cladding"]:
            worst[k] = r
    jobs2 = []
    for (mode, tilt), r in worst.items():
        for alloy in ("Cu", "NAB", "CuNi90"):
            seed += 1
            jobs2.append((alloy, mode, r["shape"], r["defocus"], tilt, r["azim"], 4 * N, seed))
    with ProcessPoolExecutor(max_workers=2) as ex:
        rows2 = list(ex.map(one, jobs2))
    env = []
    for mode in MODES:
        for tilt in TILTS:
            sub = [r for r in rows if r["mode"] == mode and r["tilt"] == tilt]
            env.append(dict(mode=mode, tilt=tilt, core_max=max(r["core"] for r in sub),
                            clad_max=max(r["cladding"] for r in sub),
                            ferrule_qbh_max=max(r["ferrule"] + r["qbh_face"] for r in sub),
                            head_walls_max=max(r["collimator_housing"] + r["collimator_mount"] + r["upper_tube"] +
                                               r["focus_mount"] + r["lower_tube"] + r["window_mount"] + r["drawer"]
                                               for r in sub),
                            nozzle_max=max(r["bore"] + r["tip_face"] + r["outer_cone"] for r in sub),
                            through_window_max=max(r["through_window"] for r in sub),
                            tap_max=max(r["mon_tap"] for r in sub),
                            worst=max(sub, key=lambda r: r["core"] + r["cladding"])))
    out = dict(note=__doc__.split("\n\n")[0], n_rays=N, shapes=SHAPES, azims=AZIMS, rows=rows, worst_rerun=rows2,
               envelope=env, seconds=round(time.time() - t0, 1))
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / H.out_name("bead", WHICH, QUICK)).write_text(json.dumps(out, indent=1))
    for e in env:
        w = e["worst"]
        print(f"{e['mode']:5s} tilt {e['tilt']:2d}: core max {e['core_max']:7.2f} clad max {e['clad_max']:7.2f} "
              f"ferrule+qbh {e['ferrule_qbh_max']:6.1f} head walls {e['head_walls_max']:6.1f} nozzle "
              f"{e['nozzle_max']:6.1f} | worst {w['shape']} {w['defocus']:+.0f} az {w['azim']}")
    for r in rows2:
        print("rerun", {k: r[k] for k in ("alloy", "mode", "shape", "defocus", "tilt", "azim", "core", "cladding",
                                          "ferrule", "lower_tube", "bore")})
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
