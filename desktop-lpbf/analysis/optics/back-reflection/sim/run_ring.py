#!/usr/bin/env python3
"""A return ring under the collimator (issue 451, README §10.8 rank 17): how much of the melt pool's return it takes
off the collimator, and how much of the forward beam it clips.

beamline.trace_return calls a returning ray "port and collimator housing" when it reaches the port face (a Ø40 bore,
49.8 mm above the input axis) and then misses either the port's bore or the collimator's clear aperture 20 mm above it
(Ø10, an estimate). The first kind lands on the port block, a lab part; the second on the collimator's face, IPG's
part, whose rating isn't published. A ring on the port face with a smaller bore (radius r_b) stops every ray that
crosses the port face more than r_b from the bore's center. That takes:
  - the collimator-face light that crosses the port face outside r_b;
  - the wide rays that would pass the collimator's aperture but land on the fiber end far outside the core. The first
    study's conservative "cladding" bin counts all of these, so the ring lowers that number too; the core's share
    (by reciprocity, near the axis) is untouched for any bore the forward beam passes.
Rays inside the bore go on as before, and some of them still reach the collimator's face.

Here: run_cladding.py's melt pools with the hatch rule (40 shapes, 8 scan directions, k 0.58 and 0.86, its 60 points
over the plate's front, 600 rays a point, its seeds), head level and tilted 1 and 3 deg the right way, for bores of
radius 5, 6, 7.5 and 10 mm. Each number is the worst at one point over shapes and points (as run_cladding.py), with
the mean over points of each point's worst. The housing totals repeat out/cladding.json's (level, 3 deg) and
out/wedge.json's design_basis (1 deg) "coll_housing", which checks the accounting. Then the forward beam's clip: a
Gaussian of 1/e2 radius 2.5 mm (beamline.D_BEAM) through the bore, centered and 0.5-1.5 mm off center.

-> out/ring.json.  Run: /path/to/python desktop-lpbf/analysis/optics/back-reflection/sim/run_ring.py [--quick]
(numpy; about 6 min on one process)
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import beamline as B  # noqa: E402
import returns as RT  # noqa: E402
import run_cladding as RC  # noqa: E402
import run_pool as RP  # noqa: E402
import surfaces as S  # noqa: E402

OUT = HERE.parent / "out"
QUICK = "--quick" in sys.argv
RADII = (5.0, 6.0, 7.5, 10.0)          # ring bore radius, mm
N_RAYS = 120 if QUICK else 600
CONFIGS = {"level": {},
           "head tilted 1 deg the right way": dict(head_tilt=(0.0, math.radians(1.0))),
           "head tilted 3 deg the right way": dict(head_tilt=(0.0, math.radians(3.0)))}
HOUSING = B.BINS.index("port and collimator housing")
FIBER = B.BINS.index("fiber end: core + cladding")


def ring_watts(cfg, surf, xy, n_rays, seed):
    """As returns.bins_watts (same rays for the same seed), but split by where each ray crosses the port face."""
    rng = np.random.default_rng(seed)
    m = len(xy)
    T = RT.stack_T(cfg)
    P_refl = RT.P_LASER * RT.T_LENS * T * surf.R
    _, geo = RT.core_watts(cfg, surf, xy)
    off = surf.sample(m * n_rays, rng)
    base = np.repeat(geo["dr_h"], n_rays, 0)
    bx, by = base[:, 0] + off[:, 0], base[:, 1] + off[:, 1]
    ok = bx ** 2 + by ** 2 < 1
    d = B.unit(np.c_[bx, by, np.sqrt(np.clip(1 - bx ** 2 - by ** 2, 1e-9, 1))])
    pp = np.repeat(geo["p_h"], n_rays, 0)
    pp[:, 2] = 1e-3
    res = B.trace_return(cfg.with_(plate_tilt=(0.0, 0.0), head_tilt=(0.0, 0.0)), pp, d,
                         np.repeat(geo["phi1"], n_rays), np.repeat(geo["phi2"], n_rays))
    idx = np.repeat(np.arange(m), n_rays)
    n_ok = np.bincount(idx, ok.astype(float), minlength=m)
    w = np.where(ok, P_refl / np.maximum(n_ok[idx], 1.0), 0.0)
    w = np.where(res["bin"] >= 2, w * res["T"], w)
    w = np.where(res["bin"] >= 3, w * RT.T_LENS, w)
    r_port = np.hypot(res["port_h"][:, 0], res["port_h"][:, 1])
    hous = res["bin"] == HOUSING
    fib = res["bin"] == FIBER

    def tot(sel):
        return np.bincount(idx[sel], w[sel], minlength=m)
    out = dict(housing=tot(hous), port_face=tot(hous & (r_port > cfg.r_port)),
               coll_face=tot(hous & (r_port <= cfg.r_port)), fiber=tot(fib))
    for rb in RADII:
        out[f"ring_takes_coll_face {rb:g}"] = tot(hous & (r_port > rb) & (r_port <= cfg.r_port))
        out[f"coll_face_past_ring {rb:g}"] = tot(hous & (r_port <= rb))
        out[f"ring_takes_fiber_end {rb:g}"] = tot(fib & (r_port > rb))
    return out


def pool_ring(xy, **cfg_kw):
    g = S.Grid(1024, 0.5)
    rel = xy - np.array(B.Config().axis)
    out_dir = np.degrees(np.arctan2(rel[:, 1], rel[:, 0]))
    shapes = [(d, w, L) for d in (1.0, 2.0, 5.0, 10.0, 20.0) for w in (40.0, 60.0) for L in (0.0, 10.0, 20.0, 40.0)]
    if QUICK:
        shapes = shapes[::7]
    worst = {}
    for d, w, L in shapes:
        for sd in range(0, 360, 45):
            ps = RC.PoolSurf(g, S.pool_surface(g, d, w, L, sd), RP.R_LIQ)
            rule = np.abs((sd - out_dir + 180) % 360 - 180) >= 90.0
            for k in RC.KS:
                b = ring_watts(B.Config(k2=k, **cfg_kw), ps, xy, N_RAYS, int(d * 10 + w + L + sd))
                for key, v in b.items():
                    worst[key] = np.maximum(worst.get(key, np.zeros(len(xy))), np.where(rule, v, 0.0))
    return {key: dict(max_W=float(v.max()), at=xy[int(np.argmax(v))].tolist(), mean_of_worst_W=float(v.mean()))
            for key, v in worst.items()}


def clip(rb, decenter, w=B.D_BEAM / 2, n=1201):
    """Share of a Gaussian beam (1/e2 radius w) outside a bore of radius rb, the bore's center off by decenter (mm)."""
    x = np.linspace(-4 * w - decenter, 4 * w + decenter, n)
    X, Y = np.meshgrid(x, x)
    intensity = np.exp(-2 * (X ** 2 + Y ** 2) / w ** 2)
    return float(intensity[np.hypot(X - decenter, Y) > rb].sum() / intensity.sum())


def main():
    t0 = time.time()
    xy = RC.points()
    res = {}
    for c, kw in CONFIGS.items():
        res[c] = pool_ring(xy, **kw)
        r = res[c]
        print(f"{c}: housing {r['housing']['max_W']:.1f} W (collimator face {r['coll_face']['max_W']:.1f}, port face "
              f"{r['port_face']['max_W']:.1f}); " + "; ".join(
                  f"bore r {rb:g}: ring takes {r[f'ring_takes_coll_face {rb:g}']['max_W']:.1f} W, "
                  f"{r[f'coll_face_past_ring {rb:g}']['max_W']:.2f} W still on the collimator, "
                  f"{r[f'ring_takes_fiber_end {rb:g}']['max_W']:.2f} W of fiber-end light stopped" for rb in RADII)
              + f"  [{time.time() - t0:.0f} s]", flush=True)
    # the check: the housing totals repeat cladding.json (level, 3 deg) and wedge.json's design basis (1 deg)
    clad = json.loads((OUT / "cladding.json").read_text())
    wedge = json.loads((OUT / "wedge.json").read_text())["design_basis"]["front"]
    ref = {"level": clad["pool"]["direction rule"]["coll_housing"]["max_W"],
           "head tilted 3 deg the right way":
               clad["pool, head tilted 3 deg the right way"]["direction rule"]["coll_housing"]["max_W"],
           "head tilted 1 deg the right way": wedge["head tilted 1 deg the right way"]["direction rule"]["coll_housing"]["max_W"]}
    check = {c: dict(this_W=res[c]["housing"]["max_W"], reference_W=ref[c]) for c in CONFIGS}
    print("check against cladding.json / wedge.json:", json.dumps(check))
    forward = {f"bore r {rb:g} mm": {f"{dc:g} mm off center": dict(share=clip(rb, dc), W_at_400=400 * clip(rb, dc))
                                     for dc in (0.0, 0.5, 1.0, 1.5)} for rb in RADII}
    out = dict(note="worst W at one point over shapes and run_cladding.py's 60 points (and the mean over points of "
                    "each point's worst), melt pool with the hatch rule, 400 W, uncoated slide (a V-coated one adds "
                    "13.5 %). housing: beamline's 'port and collimator housing' bin; port_face: the rays that miss "
                    "the port's Ø40 bore (a lab part); coll_face: those that reach the collimator's face (IPG's). "
                    "ring_takes_coll_face r: the collimator-face light that crosses the port face outside a bore of "
                    "radius r; coll_face_past_ring r: what still reaches the collimator's face through the bore; "
                    "ring_takes_fiber_end r: light through the collimator's aperture (counted as 'cladding' by the "
                    "conservative bin) that the ring stops. forward_clip: the forward beam's share outside the bore.",
               n_rays=N_RAYS, radii_mm=list(RADII), configs=res, check=check, forward_clip=forward,
               quick=QUICK)
    (OUT / ("ring_quick.json" if QUICK else "ring.json")).write_text(json.dumps(out, indent=1) + "\n")
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
