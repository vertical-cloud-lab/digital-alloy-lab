#!/usr/bin/env python3
"""How much the worst case left depends on the melt pool being mirror-smooth (issue 451, second pass).

run_pool.py's melt pool is a smooth Gaussian dimple: a perfect liquid mirror at the scale of the 76 um beam. A real
pool's surface moves (recoil pressure, Marangoni flow, spatter impacts), and Edison found no measurement of its
roughness at the 10-60 um scale that matters here (edison/sim-brdf §3). This adds a Gaussian random ripple of RMS height Rq and
correlation length lc to every dimple and recomputes the worst power into the fiber core over the T3 blanks, with
the hatch run toward the lens axis (ftctl's default) and in any direction.

  shapes:   depth 1-20 um, 1/e half-width 40 or 60 um, lag 0, 20 or 40 um, 8 scan directions (one for lag 0: a pool
            centered on the beam is round, so the scan direction doesn't matter and the hatch rule can't help it);
  ripples:  Rq 0, 0.05, 0.1, 0.2, 0.4 um at lc 15 um (short capillary waves), and Rq 0.5, 1, 2 um at lc 60 um (long
            waves, as large as the pool; these act as random tilts of the pool's surface). Both are estimates: the
            point is how fast the answer falls, not which ripple is real;
  coupling: the mean over ripple realizations at each bed point (the expected return; the pool moves): 6 for the
            short waves, whose cells the beam averages over, and 48 for the long waves, where each realization is
            about one random tilt at the beam and a single one can put several watts into the core at the bed
            point it happens to match. The worst point's standard error is recorded: the worst over ~1,100
            points of a noisy mean sits a few standard errors high;
            k 0.58-0.86, R liquid 0.88;
  cladding: the same pools' far fields (mean over the first 12 realizations) traced through the beam path by returns.bins_watts at
            run_cladding.py's 60 points over the plate's front, k 0.58 and 0.86: the cladding, the collimator housing
            and the head's interior, as run_cladding.pool does for the smooth pool;
  head:     level, and tilted 3 deg the right way (the chief ray leaning further outward: run_design.py's proposed
            fallback), which puts the retro direction further from any facet a ripple can tilt.

A smooth reflector's coherent share falls as exp(-(4 pi Rq / lambda)^2), with surfaces.LAM_EFF_UM's 1.177 um: 0.32
at Rq 0.1 um, 0.01 at 0.2 um.
-> out/pool_ripple.json.  Run: /path/to/python desktop-lpbf/analysis/optics/back-reflection/sim/run_pool_ripple.py
(numpy; about 25 min on two processes (--jobs 2, the default), < 4 GB; --quick for a coarse check; --tilt1 for the
head tilted 1 deg the right way instead of level and 3 deg, to out/pool_ripple_tilt1.json)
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

KS = (0.58, 0.72, 0.86)
RIPPLES = [(0.0, 15.0), (0.05, 15.0), (0.1, 15.0), (0.2, 15.0), (0.4, 15.0), (0.5, 60.0), (1.0, 60.0), (2.0, 60.0)]
N_REAL = 6            # realizations for the short waves: the beam spans about 25 correlation cells
N_REAL_LONG = 48      # for the long waves (lc 60 um): the beam sees one random tilt per realization
N_FAR = 12            # realizations for the far field (cladding, housing, head), whose bins average over more angle
BINS = ("cladding", "coll_housing", "head")
BANDS = ((16.0, 20.0), (20.0, 25.0), (25.0, 30.0), (30.0, 40.0), (40.0, 90.0))   # mm from the lens axis
CONFIGS = {"level": {}, "head tilted 3 deg the right way": dict(head_tilt=(0.0, math.radians(3.0)))}
# --tilt1: the same rows with the head tilted 1 deg the right way instead (run_wedge.py's proposal), to
# out/pool_ripple_tilt1.json
TILT1 = {"head tilted 1 deg the right way": dict(head_tilt=(0.0, math.radians(1.0)))}


def eta_at_many(alpha_axis, eta, alphas):
    """surfaces.eta_at for several sets of angles at once (the same log-linear bilinear lookup)."""
    a = alpha_axis
    da = a[1] - a[0]
    out = {}
    for key, al in alphas.items():
        fx = (al[:, 0] - a[0]) / da
        fy = (al[:, 1] - a[0]) / da
        i0 = np.clip(np.floor(fx).astype(int), 0, len(a) - 2)
        j0 = np.clip(np.floor(fy).astype(int), 0, len(a) - 2)
        tx = np.clip(fx - i0, 0, 1)
        ty = np.clip(fy - j0, 0, 1)
        lg = [np.log(np.maximum(eta[jj, ii], 1e-300)) for jj, ii in ((j0, i0), (j0, i0 + 1), (j0 + 1, i0), (j0 + 1, i0 + 1))]
        v = np.exp(lg[0] * (1 - tx) * (1 - ty) + lg[1] * tx * (1 - ty) + lg[2] * (1 - tx) * ty + lg[3] * tx * ty)
        out[key] = np.where((fx < 0) | (fy < 0) | (fx > len(a) - 1) | (fy > len(a) - 1), 0.0, v)
    return out


class RipplePool:
    """A rippled melt pool as a returns.Surface: the ensemble-mean core map and far field."""

    def __init__(self, alpha_axis, eta, beta_axis, I, R):
        self.alpha_axis, self.eta, self.beta_axis, self.I, self.R = alpha_axis, eta, beta_axis, I, R
        self.diffuse, self.name = False, "rippled pool"

    def core_share(self, alpha, p99=False):
        return S.eta_at(self.alpha_axis, self.eta, alpha[:, 0], alpha[:, 1])

    def sample(self, n, rng):
        return S.sample_dirs(self.beta_axis, self.I, n, rng)


_SETUP: dict = {}


def setup(quick):
    """The bed points, angles and shapes, once per process."""
    if _SETUP.get("quick") is quick:
        return _SETUP
    g = S.Grid(1024, 0.5)
    axis = np.array(B.Config().axis)
    Ts = RT.stack_T(B.Config())
    _, _, xy = RT.plate_grid(2.0, rect=(-52.0, 52.0, -14.0, 31.0))   # starts on the blanks' front edge, r 16 mm
    xy = xy[RT.in_blanks(xy)]
    rel = xy - axis
    r_mm = np.hypot(rel[:, 0], rel[:, 1])
    xf = RC.points()                                         # run_cladding's points over the plate's front
    rf = xf - axis
    shapes = [(d, w, L) for d in (1.0, 2.0, 5.0, 10.0, 20.0) for w in (40.0, 60.0) for L in (0.0, 20.0, 40.0)]
    _SETUP.update(quick=quick, g=g, xy=xy, xf=xf, shapes=shapes[::5] if quick else shapes,
                  scale=RT.P_LASER * RT.T_LENS * Ts * RP.R_LIQ * Ts * RT.T_LENS,
                  out_dir=np.degrees(np.arctan2(rel[:, 1], rel[:, 0])),
                  in_band=[(lo, hi, (r_mm >= lo) & (r_mm < hi)) for lo, hi in BANDS],
                  geos={(c, k): RT.geometry(B.Config(k2=k, **kw), xy)["alpha"] for c, kw in CONFIGS.items()
                        for k in KS},
                  out_f=np.degrees(np.arctan2(rf[:, 1], rf[:, 0])), n_rays=80 if quick else 400)
    return _SETUP


def run_row(job):
    """One ripple: the worst core over the blanks and the worst front bins, per head configuration."""
    i_row, rq, lc, quick = job
    st = setup(quick)
    g, xy, xf, scale, out_dir, in_band, geos, out_f = (st[k] for k in ("g", "xy", "xf", "scale", "out_dir", "in_band",
                                                                     "geos", "out_f"))
    t0 = time.time()
    rng = np.random.default_rng(5 + 1000 * i_row)           # each row its own stream, so rows can run in parallel
    n_real = (N_REAL if lc < 30.0 else N_REAL_LONG) if not quick else 3
    ripples = [S.gaussian_surface(g, rq, lc, lc, rng) for _ in range(n_real)] if rq > 0 else [0.0]
    worst_any = {c: 0.0 for c in CONFIGS}
    worst_rule = {c: 0.0 for c in CONFIGS}
    se_rule = {c: 0.0 for c in CONFIGS}
    at_rule = {c: None for c in CONFIGS}
    band_rule = {c: [0.0] * len(BANDS) for c in CONFIGS}
    bins_any = {c: {m: 0.0 for m in BINS} for c in CONFIGS}
    bins_rule = {c: {m: 0.0 for m in BINS} for c in CONFIGS}
    for d, w, L in st["shapes"]:
        for sd in (range(0, 360, 45) if L > 0 else (0,)):   # lag 0: round, so one direction covers all
            base = S.pool_surface(g, d, w, L, sd)
            eta, I, n_far = None, None, 0
            Wsum = {ck: 0.0 for ck in geos}
            Wsq = {ck: 0.0 for ck in geos}
            for i_h, h in enumerate(ripples):
                a, e = S.core_map(g, base + h)
                eta = e if eta is None else eta + e
                for ck, Wi in eta_at_many(a, e, geos).items():
                    Wsum[ck] = Wsum[ck] + scale * Wi
                    Wsq[ck] = Wsq[ck] + (scale * Wi) ** 2
                if i_h < N_FAR:                              # the far field (cladding etc.) averages faster
                    b_ax, ff = S.far_field(g, base + h)
                    I = ff if I is None else I + ff
                    n_far += 1
            n = len(ripples)
            eta, I = eta / n, I / n_far
            rule = (np.abs((sd - out_dir + 180) % 360 - 180) >= 90.0) | (L == 0)
            for (c, k) in geos:
                W = Wsum[(c, k)] / n                         # the mean over realizations, point by point
                se = np.sqrt(np.maximum(Wsq[(c, k)] / n - W ** 2, 0.0) / max(n - 1, 1))
                worst_any[c] = max(worst_any[c], float(W.max()))
                Wr = np.where(rule, W, 0.0)
                for j, (lo, hi, m_) in enumerate(in_band):
                    if m_.any():
                        band_rule[c][j] = max(band_rule[c][j], float(Wr[m_].max()))
                if Wr.max() > worst_rule[c]:
                    i = int(np.argmax(Wr))
                    worst_rule[c], se_rule[c] = float(Wr[i]), float(se[i])
                    at_rule[c] = dict(xy=xy[i].tolist(), k=k, depth_um=d, width_um=w, lag_um=L, scan_deg=sd)
            surf = RipplePool(a, eta, b_ax, I, RP.R_LIQ)
            rule_f = (np.abs((sd - out_f + 180) % 360 - 180) >= 90.0) | (L == 0)
            for c, kw in CONFIGS.items():
                for k in (0.58, 0.86):
                    bw = RC.summarize(RT.bins_watts(B.Config(k2=k, **kw), surf, xf, n_rays=st["n_rays"],
                                                    seed=int(d * 10 + w + L + sd)))
                    for m in BINS:
                        bins_any[c][m] = max(bins_any[c][m], float(bw[m].max()))
                        bins_rule[c][m] = max(bins_rule[c][m], float(np.where(rule_f, bw[m], 0.0).max()))
    slope = float(np.sqrt(2) * rq / lc)
    row = dict(Rq_um=rq, lc_um=lc, rms_slope_per_axis_rad=slope, n_real=len(ripples),
               coherent_share=float(np.exp(-(4 * np.pi * rq / S.LAM_EFF_UM) ** 2)))
    lines = [f"Rq {rq} um, lc {lc} um (slope {slope:.4f} rad a axis, {len(ripples)} realizations)  "
             f"[{time.time() - t0:.0f} s]"]
    for c in CONFIGS:
        row[c] = dict(worst_core_W_any_direction=worst_any[c], worst_core_W_direction_rule=worst_rule[c],
                      worst_core_W_direction_rule_standard_error=se_rule[c],
                      worst_core_W_direction_rule_by_radius={f"{lo:g}-{hi:g} mm": v for (lo, hi), v in
                                                             zip(BANDS, band_rule[c])},
                      worst_direction_rule_at=at_rule[c], worst_front_W_any_direction=bins_any[c],
                      worst_front_W_direction_rule=bins_rule[c])
        lines.append(f"  {c}: core {worst_any[c]:.2f} W any direction, {worst_rule[c]:.2f} +- {se_rule[c]:.2f} W "
                     f"with the rule; cladding {bins_any[c]['cladding']:.2f} / {bins_rule[c]['cladding']:.2f} W, "
                     f"housing {bins_any[c]['coll_housing']:.1f} / {bins_rule[c]['coll_housing']:.1f} W, head "
                     f"{bins_any[c]['head']:.0f} / {bins_rule[c]['head']:.0f} W; core with the rule by radius "
                     f"{' / '.join(f'{v:.2f}' for v in band_rule[c])} W")
    print("\n".join(lines), flush=True)
    return i_row, row


def main():
    global CONFIGS
    quick = "--quick" in sys.argv
    out_name = "pool_ripple.json"
    if "--tilt1" in sys.argv:
        CONFIGS, out_name = TILT1, "pool_ripple_tilt1.json"
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 2
    t0 = time.time()
    tasks = [(i, rq, lc, quick) for i, (rq, lc) in enumerate(RIPPLES)]
    tasks.sort(key=lambda t: -t[2])                         # the long waves (48 realizations) first
    if jobs > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(jobs) as pool:
            done = pool.map(run_row, tasks, chunksize=1)
    else:
        done = [run_row(t) for t in tasks]
    res = [row for _, row in sorted(done, key=lambda x: x[0])]
    out = dict(note="worst W at 400 W over the T3 blanks, uncoated slide (a V-coated one adds 13.5 %); the mean over "
                    "ripple realizations at each bed point (6 for lc 15 um, 48 for lc 60 um; the far-field bins from "
                    "the first 12); shapes depth 1-20 um, width 40-60 um, lag 0-40 um, 8 directions; k 0.58-0.86; "
                    "R liquid 0.88. Per head configuration (level, and tilted 3 deg the right way): the core over "
                    "the blanks on a 2 mm grid from their front edge, with the worst point's standard error and the "
                    "worst by radius, and worst_front_W_*: the cladding, collimator housing and head interior at "
                    "run_cladding.py's points (k 0.58 and 0.86), as its pool()",
               lam_eff_um=S.LAM_EFF_UM, configs=list(CONFIGS), rows=res)
    if CONFIGS is TILT1:
        out["note"] = out["note"].replace("(level, and tilted 3 deg the right way)", "(" + ", ".join(CONFIGS) + ")")
    (HERE.parent / "out" / out_name).write_text(json.dumps(out, indent=1) + "\n")
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
