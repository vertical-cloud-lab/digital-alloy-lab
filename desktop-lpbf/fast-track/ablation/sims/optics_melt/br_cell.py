#!/usr/bin/env python3
"""One cell of the back-reflection factorial (issue 558, ablations O1-O5): a geometry (head tilt, cover slide present,
window wedge) x one plate surface (polished, blasted, pool, powder), at 400 W, FT-1T3. It uses the issue 451 tracer
(desktop-lpbf/analysis/optics/back-reflection/sim) unchanged and writes the worst watts at every scan point; the
return-ring and keep-out factors are applied afterwards (br_aggregate.py), because the ring only removes rays after
they are traced and the keep-out only chooses which points count.

  python br_cell.py --tilt 1 --slide 1 --wedge 0 --surface pool [--quick] --out cell.json

Per point, k in (0.58, 0.86), worst over surface realizations (pool: 40 shapes x 8 scan directions, with and without
ftctl's hatch rule), for: core W, cladding W, collimator-housing W, each with the ring absent and with a bore-r ring
(r = 6 mm, a O12, as the back-reflection README rank 17). The ring takes the rays that cross the port face outside r.
Slide absent: zero-thickness slide, no reflection, focus shift and lens height recomputed from the window alone.
Head tilt +: the right way (chief ray leans outward); wedge +: thick edge +y (acts like a head tilt the right way).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import sys
import time

import numpy as np

SIM = os.environ.get("BR_SIM") or str(pathlib.Path(__file__).resolve().parents[4] /
                                      "analysis/optics/back-reflection/sim")
sys.path.insert(0, SIM)
import beamline as B  # noqa: E402
import returns as RT  # noqa: E402
import run_cladding as RC  # noqa: E402
import run_pool as RP  # noqa: E402
import surfaces as S  # noqa: E402

KS = (0.58, 0.86)
RING_R = 6.0
HOUSING = B.BINS.index("port and collimator housing")
FIBER = B.BINS.index("fiber end: core + cladding")
METRICS = ("core", "cladding", "cladding_ring", "housing", "housing_ring", "mirrors")


def remove_slide():
    """Take the 1 mm cover slide out of the tracer: the window alone sets the focus shift and the lens height."""
    B.SLIDE_Z = (130.0, 130.0)
    B.SHIFT = (B.WIN_Z[1] - B.WIN_Z[0]) * (1 - 1 / B.N_FS)
    B.LENS_BOT = 296.2 + B.SHIFT
    B.FLANGE_A = 344.8 + B.SHIFT
    B.Z_FIRST = B.FLANGE_A + 16.0
    B.Z_MIR = B.FLANGE_A + 34.6
    orig = B.stack_apertures

    def stack_apertures(cfg):
        return [(130.0 if z0 == 131.0 else z0, z1, c, r, b) for z0, z1, c, r, b in orig(cfg)]
    B.stack_apertures = stack_apertures


def points():
    """T3 blanks (run_cladding.points) + the strip between the plate edge and the blanks (r 13-16 mm) + the O40 bed
    (centered (0,0): r 10 mm from the axis). Returns xy and a dict of membership masks."""
    base = RC.points()                                     # blanks within 34 mm of the axis, plus far corners
    strip = [(x, y) for y in (-17.0, -16.0, -15.0) for x in np.arange(-52.0, 52.1, 2.0 if abs(y) > 0 else 4.0)]
    bed = []
    for y in np.arange(-20.0, 20.1, 2.0):
        for x in np.arange(-20.0, 20.1, 2.0):
            if math.hypot(x, y) <= 20.0:
                bed.append((x, y))
    xy = np.vstack([base, np.array(strip), np.array(bed)])
    ax = np.array(B.AXIS)
    r = np.hypot(*(xy - ax).T)
    n0, n1 = len(base), len(base) + len(strip)
    idx = np.arange(len(xy))
    t3_on = idx < n0
    t3_off = idx < n1
    bedm = idx >= n1
    return xy, dict(r=r, t3_on=t3_on, t3_off=t3_off, bed=bedm)


def trace(cfg, surf, xy, n_rays, seed, chunk=60):
    """core, cladding, housing (with and without the ring) and the watts on the Y mirror per point for one surface realization."""
    rng = np.random.default_rng(seed)
    out = {m: np.zeros(len(xy)) for m in METRICS}
    T = RT.stack_T(cfg)
    P_refl = RT.P_LASER * RT.T_LENS * T * surf.R
    for i0 in range(0, len(xy), chunk):
        sl = slice(i0, min(i0 + chunk, len(xy)))
        m = sl.stop - sl.start
        core, geo = RT.core_watts(cfg, surf, xy[sl])
        if surf.diffuse:
            d = S.powder_dirs(m * n_rays, rng)
            ok = np.ones(m * n_rays, bool)
        else:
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
        rp = np.hypot(res["port_h"][:, 0], res["port_h"][:, 1])
        hous = res["bin"] == HOUSING
        fib = res["bin"] == FIBER

        def tot(sel):
            return np.bincount(idx[sel], w[sel], minlength=m)
        f_all, f_ring = tot(fib), tot(fib & (rp <= RING_R))
        h_all, h_ring = tot(hous), tot(hous & (rp <= RING_R))
        out["core"][sl] = core
        out["cladding"][sl] = np.maximum(f_all - core, 0.0)
        out["cladding_ring"][sl] = np.maximum(f_ring - core, 0.0)
        out["housing"][sl] = h_all
        out["housing_ring"][sl] = h_ring
        out["mirrors"][sl] = tot(res["on_Y"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tilt", type=float, default=0.0, help="head tilt, deg, + = the right way")
    ap.add_argument("--slide", type=int, default=1)
    ap.add_argument("--wedge", type=float, default=0.0, help="window wedge, deg, + = thick edge +y")
    ap.add_argument("--surface", required=True, choices=("polished", "blasted", "pool", "powder"))
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--vcoat", action="store_true", help="V-coated slide (0.25 % a face) instead of the BOM's uncoated")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    t0 = time.time()
    if not a.slide:
        remove_slide()
    slide_R = 0.0 if not a.slide else (0.0025 if a.vcoat else B.Config().slide_R)
    kw = dict(head_tilt=(0.0, math.radians(a.tilt)), win_wedge=math.radians(a.wedge), slide_R=slide_R)
    xy, mask = points()
    n_rays = 150 if a.quick else (600 if a.surface == "pool" else 1500)
    worst = {t: {m: np.zeros(len(xy)) for m in METRICS} for t in ("any", "rule")}
    rel = xy - np.array(B.AXIS)
    out_dir = np.degrees(np.arctan2(rel[:, 1], rel[:, 0]))

    def upd(res, rule):
        for m in METRICS:
            worst["any"][m] = np.maximum(worst["any"][m], res[m])
            worst["rule"][m] = np.maximum(worst["rule"][m], np.where(rule, res[m], 0.0))
    allp = np.ones(len(xy), bool)
    if a.surface == "pool":
        g = S.Grid(1024, 0.5)
        shapes = [(d, w, L) for d in (1.0, 2.0, 5.0, 10.0, 20.0) for w in (40.0, 60.0) for L in (0.0, 10.0, 20.0, 40.0)]
        if a.quick:
            shapes = shapes[::7]
        for d, w, L in shapes:
            for sd in range(0, 360, 45):
                ps = RC.PoolSurf(g, S.pool_surface(g, d, w, L, sd), RP.R_LIQ)
                rule = np.abs((sd - out_dir + 180) % 360 - 180) >= 90.0
                for k in KS:
                    upd(trace(B.Config(k2=k, **kw), ps, xy, n_rays, int(d * 10 + w + L + sd)), rule)
            print(f"pool d {d} w {w} L {L}: core any {worst['any']['core'].max():.2f} rule "
                  f"{worst['rule']['core'].max():.2f} [{time.time() - t0:.0f} s]", flush=True)
    else:
        fam = RT.families(n_real=4 if a.quick else 32)
        for k in KS:
            upd(trace(B.Config(k2=k, **kw), fam[a.surface], xy, n_rays, 1), allp)
    res = dict(args=vars(a), slide_R=slide_R, n_rays=n_rays, xy=xy.tolist(), r_axis=mask["r"].tolist(),
               t3_on=mask["t3_on"].tolist(), t3_off=mask["t3_off"].tolist(), bed=mask["bed"].tolist(),
               ring_bore_r_mm=RING_R, shift_mm=B.SHIFT, stack_T=RT.stack_T(B.Config(**kw)),
               worst={t: {m: v.tolist() for m, v in d.items()} for t, d in worst.items()},
               seconds=time.time() - t0)
    pathlib.Path(a.out).write_text(json.dumps(res))
    print(f"done {time.time() - t0:.0f} s; max core {worst['any']['core'].max():.3f} W, cladding "
          f"{worst['any']['cladding'].max():.3f}", flush=True)


if __name__ == "__main__":
    main()
