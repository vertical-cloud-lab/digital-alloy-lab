#!/usr/bin/env python3
"""Power into the fiber's cladding, onto the collimator housing and inside the head, for the mechanisms that are left
once the changes are made (issue 451, second pass): a glass-bead-blasted plate, powder, the melt pool and the
keyhole, next to the as-machined and polished plates. run_returns.py gives these bins at two points only; here they
cover the front of the T3 plate, where the returns are largest.

"Fiber end" is the first study's conservative bin: every ray that passes the collimator's clear aperture lands on the
fiber end; the core takes its Wigner share (beamline.core_score) and the cladding the rest.

  plate surfaces: returns.Surface families through returns.bins_watts (Monte Carlo through the whole path);
  melt pool:      the Kirchhoff far field of each dimple (surfaces.far_field), every shape and 8 scan directions,
                  worst at each point over all directions and over those that pass ftctl's direction rule;
  keyhole:        the rays that escape the cavity (surfaces.keyhole_rays), turned to the incoming chief ray, the
                  same 8 scan directions; its core share is scored once from every escaping ray (run_pool.keyhole's
                  way), since a cavity retroreflects about the chief ray wherever it is.
  The melt pool again with the head tilted 3 deg the right way.

-> out/cladding.json.  Run: /path/to/python desktop-lpbf/analysis/optics/back-reflection/sim/run_cladding.py [--quick]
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
import run_pool as RP  # noqa: E402
import surfaces as S  # noqa: E402

OUT = HERE.parent / "out"
QUICK = "--quick" in sys.argv
KS = (0.58, 0.86)
KEYS = ("core", "cladding", "coll_housing", "head", "on_Y")


class PoolSurf:
    """A melt-pool dimple as a returns.Surface: the core map and the far field of one height map."""

    def __init__(self, g, h, R):
        self.R, self.diffuse, self.name = R, False, "pool"
        self.alpha_axis, self.eta = S.core_map(g, h)
        self.beta_axis, self.I = S.far_field(g, h)

    def core_share(self, alpha, p99=False):
        return S.eta_at(self.alpha_axis, self.eta, alpha[:, 0], alpha[:, 1])

    def sample(self, n, rng):
        return S.sample_dirs(self.beta_axis, self.I, n, rng)


def summarize(b):
    return dict(core=b["core"], cladding=b["cladding"], coll_housing=b["coll_housing"],
                head=b["head_missY"] + b["head_missX"], on_Y=b["on_Y"])


def points():
    """The T3 blanks on a 4 mm grid within 34 mm of the lens axis (front blank and part of the middle one), plus the
    blanks' far corners; the returns of a curved or rough surface fall off with the distance from the axis."""
    _, _, xy = RT.plate_grid(4.0 if not QUICK else 8.0, rect=(-52.0, 52.0, -14.0, 31.0))
    xy = xy[RT.in_blanks(xy)]
    r = np.hypot(*(xy - np.array(B.Config().axis)).T)
    near = xy[r <= 34.0]
    far = np.array([[-52.0, 31.0], [52.0, 31.0], [0.0, 31.0], [-52.0, -14.0], [52.0, -14.0]])
    return np.vstack([near, far])


def plates(xy, n_rays):
    fam = RT.families(n_real=32 if not QUICK else 4)
    out = {}
    for key in ("polished", "milled_x", "milled_y", "ground_x", "blasted", "powder"):
        for k in KS:
            b = summarize(RT.bins_watts(B.Config(k2=k), fam[key], xy, n_rays=n_rays))
            out[f"{key} k {k}"] = {m: dict(max_W=float(v.max()), mean_W=float(v.mean()),
                                           at=xy[int(np.argmax(v))].tolist()) for m, v in b.items()}
            print(key, k, {m: round(float(v.max()), 3) for m, v in b.items()}, flush=True)
    return out


def pool(xy, n_rays, **cfg_kw):
    g = S.Grid(1024, 0.5)
    axis = np.array(B.Config().axis)
    rel = xy - axis
    out_dir = np.degrees(np.arctan2(rel[:, 1], rel[:, 0]))
    shapes = [(d, w, L) for d in (1.0, 2.0, 5.0, 10.0, 20.0) for w in (40.0, 60.0) for L in (0.0, 10.0, 20.0, 40.0)]
    if QUICK:
        shapes = shapes[::7]
    worst_any = {m: np.zeros(len(xy)) for m in KEYS}
    worst_rule = {m: np.zeros(len(xy)) for m in KEYS}
    for d, w, L in shapes:
        for sd in range(0, 360, 45):
            ps = PoolSurf(g, S.pool_surface(g, d, w, L, sd), RP.R_LIQ)
            rule = np.abs((sd - out_dir + 180) % 360 - 180) >= 90.0
            for k in KS:
                b = summarize(RT.bins_watts(B.Config(k2=k, **cfg_kw), ps, xy, n_rays=n_rays,
                                            seed=int(d * 10 + w + L + sd)))
                for m in KEYS:
                    worst_any[m] = np.maximum(worst_any[m], b[m])
                    worst_rule[m] = np.maximum(worst_rule[m], np.where(rule, b[m], 0.0))
        print(f"pool depth {d} width {w} lag {L}: cladding so far {worst_any['cladding'].max():.2f} W "
              f"(rule {worst_rule['cladding'].max():.2f})", flush=True)
    res = {}
    for lab, W in (("any direction", worst_any), ("direction rule", worst_rule)):
        res[lab] = {m: dict(max_W=float(v.max()), at=xy[int(np.argmax(v))].tolist(),
                            mean_of_worst_W=float(v.mean())) for m, v in W.items()}
    return res


def keyhole(xy, n_rays):
    """Escaping keyhole rays, turned so that the cavity's axis follows the incoming chief ray, at each bed point."""
    cfg0 = B.Config()
    axis = np.array(cfg0.axis)
    rel = xy - axis
    out_dir = np.degrees(np.arctan2(rel[:, 1], rel[:, 0]))
    Ts = RT.stack_T(cfg0)
    res = {}
    cases = (("parked, ideal cavity (35 um deep)", 35.0, 0.0, 0.0),
             ("parked, rippled wall (0.03 rad, 35 um)", 35.0, 0.0, 0.03),
             ("moving, front wall leaning 5 deg (35 um)", 35.0, 5.0, 0.0),
             ("moving, 5 deg (140 um)", 140.0, 5.0, 0.0),
             ("moving, 10 deg (70 um)", 70.0, 10.0, 0.0),
             ("moving, 20 deg (140 um)", 140.0, 20.0, 0.0))
    rng = np.random.default_rng(7)
    for lab, depth, lean, srms in cases:
        n0 = 300000 if not QUICK else 20000
        kr = S.keyhole_rays(n0, rng, depth, 35.0, lean, wall_slope_rms=srms)
        e = kr["escaped"]
        D, Wt, P, F = kr["d"][e], kr["w"][e], kr["p"][e], kr["flat"][e]
        offs0 = D[:, :2] / D[:, 2:3]                      # direction tangents about the cavity's axis (up)
        sgn = np.where(F, 1.0, -1.0)                      # the flat top round the rim is a level mirror: specular
        R_esc = float(Wt.sum() / n0)
        # the core, as run_pool.keyhole: the plate-space Wigner score of every escaping ray about the incoming beam. A
        # cavity retroreflects about the chief ray wherever it is on the bed, so this holds at every point; scoring
        # sub-samples through the tracer and taking the worst point would only pick up Monte Carlo noise
        sc = 4 * np.exp(-2 * np.sum(P[:, :2] ** 2, 1) / S.W0_UM ** 2 - 2 * np.sum(offs0 ** 2, 1) / B.TH0 ** 2) \
            if len(P) else np.zeros(0)
        sc = np.where(F, 0.0, sc)        # the flat top's share reaches the core only near the lens axis (pool.json)
        core_W = RT.P_LASER * RT.T_LENS * Ts * float(np.sum(Wt * sc) / n0) * Ts * RT.T_LENS
        n_eff = float(np.sum(Wt * sc) ** 2 / np.sum((Wt * sc) ** 2)) if np.any(sc > 0) else 0.0
        p = Wt / Wt.sum()
        worst_any = {m: np.zeros(len(xy)) for m in KEYS}
        worst_rule = {m: np.zeros(len(xy)) for m in KEYS}
        for sd in range(0, 360, 45):
            c, s_ = math.cos(math.radians(sd)), math.sin(math.radians(sd))
            offs = np.c_[c * offs0[:, 0] - s_ * offs0[:, 1], s_ * offs0[:, 0] + c * offs0[:, 1]]
            # exit points on the rim plane (um -> mm), turned the same way: the core needs them (w0 38 um)
            pos = 1e-3 * np.c_[c * P[:, 0] - s_ * P[:, 1], s_ * P[:, 0] + c * P[:, 1]]
            rule = np.abs((sd - out_dir + 180) % 360 - 180) >= 90.0
            for k in KS:
                cfg = B.Config(k2=k)
                geo = RT.geometry(cfg, xy)
                acc = {m: np.zeros(len(xy)) for m in KEYS}
                idx = rng.choice(len(p), size=(len(xy), n_rays), p=p)
                for i in range(len(xy)):
                    u = geo["u"][i]
                    o = offs[idx[i]]
                    sg = sgn[idx[i]]
                    # the cavity: retro about the chief ray, direction = -u + its offset (small angles); the flat top:
                    # specular, +u + its offset
                    dvec = B.unit(np.c_[sg * u[0] + o[:, 0], sg * u[1] + o[:, 1], np.ones(n_rays)])
                    pp = np.repeat(geo["p_h"][i:i + 1], n_rays, 0)
                    pp[:, :2] += pos[idx[i]]
                    pp[:, 2] = 1e-3
                    r_ = B.trace_return(cfg.with_(plate_tilt=(0.0, 0.0), head_tilt=(0.0, 0.0)), pp, dvec,
                                        np.full(n_rays, geo["phi1"][i]), np.full(n_rays, geo["phi2"][i]))
                    P0 = RT.P_LASER * RT.T_LENS * Ts * R_esc
                    w = np.full(n_rays, P0 / n_rays)
                    w = np.where(r_["bin"] >= 2, w * r_["T"], w)
                    w = np.where(r_["bin"] >= 3, w * RT.T_LENS, w)
                    fib = r_["bin"] == len(B.BINS) - 1
                    acc["core"][i] = core_W
                    acc["cladding"][i] = max(float(w[fib].sum()) - core_W, 0.0)
                    acc["coll_housing"][i] = float(w[r_["bin"] == 9].sum())
                    acc["head"][i] = float(w[(r_["bin"] == 4) | (r_["bin"] == 5)].sum())
                    acc["on_Y"][i] = float(w[r_["on_Y"]].sum())
                for m in KEYS:
                    worst_any[m] = np.maximum(worst_any[m], acc[m])
                    worst_rule[m] = np.maximum(worst_rule[m], np.where(rule, acc[m], 0.0))
        res[lab] = dict(depth_um=depth, lean_deg=lean, wall_slope_rms=srms, escaping_share=R_esc, core_W=core_W,
                        core_n_eff=n_eff,
                        **{t: {m: dict(max_W=float(v.max()), at=xy[int(np.argmax(v))].tolist()) for m, v in W.items()}
                           for t, W in (("any direction", worst_any), ("direction rule", worst_rule))})
        print(lab, {m: round(float(v.max()), 3) for m, v in worst_any.items()}, flush=True)
    return res


def main():
    t0 = time.time()
    xy = points()
    print(f"{len(xy)} bed points", flush=True)
    res = dict(points=xy.tolist(), note=__doc__.split("\n\n")[1].replace("\n", " "))
    res["plates"] = plates(xy, 1500 if not QUICK else 200)
    print(f"plates done {time.time() - t0:.0f} s", flush=True)
    res["keyhole"] = keyhole(xy, 1500 if not QUICK else 200)
    print(f"keyhole done {time.time() - t0:.0f} s", flush=True)
    res["pool"] = pool(xy, 600 if not QUICK else 100)
    print(f"pool done {time.time() - t0:.0f} s", flush=True)
    # the fallback head tilt, 3 deg the right way (the chief ray leans further outward), as run_design.py
    res["pool, head tilted 3 deg the right way"] = pool(xy, 600 if not QUICK else 100,
                                                        head_tilt=(0.0, math.radians(3.0)))
    print(f"pool with the head tilt done {time.time() - t0:.0f} s", flush=True)
    if not QUICK:
        (OUT / "cladding.json").write_text(json.dumps(res, indent=1) + "\n")
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
