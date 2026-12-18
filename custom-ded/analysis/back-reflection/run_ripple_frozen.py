#!/usr/bin/env python3
"""Frozen ripple patterns: how far one pool's return strays from the facet model's mean (issue 514).

run_ripple.py gives each ray its own random facet: the return averaged over ripple patterns. A real pool shows one
pattern at a time, and the pattern changes as the pool moves. An unfiltered trip sees each pattern as it comes, so
what matters for nuisance trips is the spread between patterns, not only their mean (this is what set the design's
filtered 10 % level, README §5). The aluminum LPBF study did
the same for its pool (desktop-lpbf back-reflection README §10.4, run_pool_ripple.py): short waves averaged over a
few patterns, and long waves, which act as random tilts of the whole pool, over 48.

Here each short-wave pattern is a frozen Gaussian random surface h(x, y) laid over the pool and the bead behind it
(the same reach as run_ripple.py's sigma: frozen chevrons on the bead), built from M = 64 random Fourier modes:
    h = Rq sqrt(2/M) sum_m cos(k_m . r + phi_m),  k_m ~ N(0, 2/lc^2) per axis,  phi_m ~ U(0, 2 pi),
which has a Gaussian correlation exp(-r^2/lc^2) and a total RMS slope sigma = 2 Rq / lc. Only the slope is applied:
the ray meets the smooth bead and reflects off the tilted normal (heights of 5-200 um against a 1.5 mm spot).
Two kinds of wave (estimates), at RMS slopes of 0.05, 0.1 and 0.2 rad as in run_ripple.py:
  1. short waves, lc 0.25 mm: capillary ripples and powder impacts, several under the 1.5 mm spot. N_PAT random
     patterns a case;
  2. long waves: the pool sloshing, with waves as long as the pool, so each pattern is close to one tilt of the
     whole pool (a 2 mm field varies by about a third of its slope across the spot). Only the liquid pool tilts:
     the solid bead behind it doesn't slosh (fix of 2026-12-18; the first run tilted both). These
     are mapped instead of sampled: the return at every whole-pool tilt (tx, ty) on a 0.05 rad grid out to
     0.5 rad, then weighted by a Gaussian tilt distribution of each RMS slope. That gives the tail (the share of
     time over the trip) exactly where 16 patterns would miss it. Tilts beyond 0.5 rad (0.2 % of the time at
     0.2 rad) are counted as over the trip.
Cases: the 27 beads (3 shapes x 3 settings x 3 push directions) at the working tilt, 10° (--tilt=15: the mount's
other working tilt). Cu, focus 19 mm above.

    python run_ripple_frozen.py [--head B|C] [--tilt=15] [--quick]    # about 25 min on two processes
Writes out/ripple_frozen.json and out/ripple_frozen.md (`--head C`: out/ripple_frozen_headC.*; `--tilt=15`:
out/ripple_frozen_t15.*).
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
from head import norm  # noqa: E402
from run_bead import KEYS, MODES, SHAPES  # noqa: E402

WHICH = H.head_arg()
QUICK = "--quick" in sys.argv
N_RAYS = 20_000                          # short-wave patterns
N_RAYS_MAP = 10_000                      # each point of a tilt map
N_PAT = 4 if QUICK else 12
MAP_STEP = 0.1 if QUICK else 0.05        # rad
MAP_R = 0.5                              # rad
TILT = next((int(a.split("=", 1)[1]) for a in sys.argv if a.startswith("--tilt=")), 10)
TILTS = [TILT]
STEM = "ripple_frozen" + ("" if TILT == 10 else f"_t{TILT}")
AZIMS = [240, 270, 300]                  # the push sector: the beam points along the travel, within 45°
SIGMAS = [0.05, 0.1, 0.2]
REGIMES = {"short": 0.25, "long": 2.0}   # correlation length, mm (estimates); "long" is mapped as tilts
TRIP = 0.10                              # the design's trip, fraction of output (README §5)
P = 1000.0


class Field:
    """A frozen Gaussian random surface in the plate frame (mm): correlation length lc, total RMS slope sigma."""

    def __init__(self, sigma, lc, seed, m=64):
        rng = np.random.default_rng(seed)
        self.k = rng.normal(0.0, math.sqrt(2.0) / lc, (m, 2))   # rad/mm
        self.phi = rng.uniform(0.0, 2 * math.pi, m)
        self.a = (sigma * lc / 2.0) * math.sqrt(2.0 / m)         # Rq sqrt(2/M)

    def grad(self, x, y):
        s = np.sin(np.outer(x, self.k[:, 0]) + np.outer(y, self.k[:, 1]) + self.phi)
        return -self.a * (s @ self.k[:, 0]), -self.a * (s @ self.k[:, 1])

    def slopes(self, x, y):
        gx, gy = self.grad(x, y)
        return np.hypot(gx, gy)


class Tilt:
    """A whole-pool tilt: the same slope (tx, ty) everywhere on the liquid pool (the long-wave limit)."""

    def __init__(self, tx, ty):
        self.tx, self.ty = tx, ty

    def grad(self, x, y):
        return np.full(len(x), self.tx), np.full(len(x), self.ty)


class FrozenBead(S.Bead):
    """surfaces.Bead with a frozen ripple on the pool and, for short waves, the bead behind it (where run_ripple.py
    puts its sigma). reach: the surface ids it applies to, 0 = pool, 1 = solid bead (never 2, the bare plate)."""

    def __init__(self, field, reach=(0, 1), **kw):
        super().__init__(**kw)
        self.field = field
        self.reach = tuple(reach)

    def _local(self, qs):
        nrm, mid, sig, rq = super()._local(qs)
        on = np.isin(mid, self.reach) & (nrm[:, 2] > 0.2)
        if on.any():
            gx, gy = -nrm[on, 0] / nrm[on, 2], -nrm[on, 1] / nrm[on, 2]
            hx, hy = self.field.grad(qs[on, 0], qs[on, 1])
            nrm = nrm.copy()
            nrm[on] = norm(np.stack([-(gx + hx), -(gy + hy), np.ones(int(on.sum()))], axis=1))
            sig = sig.copy()
            sig[on] = 0.0
        return nrm, mid, sig, rq


_HEADS = {}


def head():
    if "h" not in _HEADS:
        _HEADS["h"] = H.trim_focus(H.make(WHICH, defocus=19.0))
    return _HEADS["h"]


def fiber_end(r):
    return r["core"] + r["cladding"] + r["fiber_unguided"] + r["ferrule"] + r["qbh_face"]


def one(args):
    mode, shape, tilt, az, regime, sig, pat, seed = args
    cu = M.states("Cu")
    field = Field(sig, REGIMES[regime], seed=10_000 + seed)
    work = FrozenBead(field, mat_pool=cu["liquid_hi"], mat_solid=cu["hot"], mat_sub=cu["oxidized"], mode=mode,
                      hatch=1.2, tilt_deg=tilt, azim_deg=az, **SHAPES[shape])
    tal, _ = H.run(head(), work, n=N_RAYS, seed=50_000 + seed)
    return dict(mode=mode, shape=shape, tilt=tilt, azim=az, regime=regime, sigma=sig, pattern=pat,
                **{k: round(tal.get(k, 0.0), 4) for k in KEYS})


def one_map(args):
    mode, shape, tilt, az, tx, ty, seed = args
    cu = M.states("Cu")
    work = FrozenBead(Tilt(tx, ty), reach=(0,), mat_pool=cu["liquid_hi"], mat_solid=cu["hot"],
                      mat_sub=cu["oxidized"], mode=mode, hatch=1.2, tilt_deg=tilt, azim_deg=az, **SHAPES[shape])
    tal, _ = H.run(head(), work, n=N_RAYS_MAP, seed=90_000 + seed)
    return dict(mode=mode, shape=shape, tilt=tilt, azim=az, tx=tx, ty=ty,
                **{k: round(tal.get(k, 0.0), 4) for k in KEYS})


def tilt_grid():
    g = np.arange(-MAP_R, MAP_R + 1e-9, MAP_STEP)
    return [(round(float(a), 3), round(float(b), 3)) for a in g for b in g if math.hypot(a, b) <= MAP_R + 1e-9]


def weigh(points, sigma):
    """Gaussian weights of a whole-pool tilt with total RMS slope sigma (sigma/sqrt 2 per axis) on the grid's cells;
    the mass outside the grid's disk is returned apart."""
    s2 = sigma ** 2 / 2.0
    w = np.array([math.exp(-(a * a + b * b) / (2 * s2)) for a, b in points]) * MAP_STEP ** 2 / (2 * math.pi * s2)
    outside = math.exp(-MAP_R ** 2 / (2 * s2))
    w *= (1 - outside) / w.sum()
    return w, outside


def field_check(n=200_000):
    """The field's RMS slope over many points and patterns, against the sigma asked for."""
    out = {}
    rng = np.random.default_rng(3)
    for regime, lc in REGIMES.items():
        for sig in SIGMAS:
            vals = []
            for s in range(200):
                f = Field(sig, lc, seed=s)
                x, y = rng.uniform(-3, 3, n // 200), rng.uniform(-3, 3, n // 200)
                gx, gy = f.grad(x, y)
                vals.append(np.mean(gx ** 2 + gy ** 2))
            out[f"{regime} {sig:g}"] = round(float(math.sqrt(np.mean(vals))), 4)
    return out


def main():
    t0 = time.time()
    floor = json.loads((HERE / "out" / H.out_name("monitor", WHICH)).read_text())["ghost_floor_total_W"]
    trip_w = TRIP * P
    cases = [(mode, shape, tilt, az) for mode in MODES for shape in SHAPES for tilt in TILTS for az in AZIMS]
    jobs, seed = [], 0
    for sig in SIGMAS:
        for c in cases:
            for pat in range(N_PAT):
                seed += 1
                jobs.append((*c, "short", sig, pat, seed))
    grid = tilt_grid()
    mjobs = []
    for c in cases:
        for (tx, ty) in grid:
            seed += 1
            mjobs.append((*c, tx, ty, seed))
    with ProcessPoolExecutor(max_workers=2) as ex:
        rows = list(ex.map(one, jobs, chunksize=8))
        mrows = list(ex.map(one_map, mjobs, chunksize=16))
    facet = {}
    rp = HERE / "out" / H.out_name("ripple", WHICH)
    if rp.exists():
        for r in json.loads(rp.read_text())["rows"]:
            facet[(r["mode"], r["shape"], r["tilt"], r["azim"], r["sigma"])] = r

    # 1. short waves: the spread between patterns
    short = []
    for sig in SIGMAS:
        per = []
        for c in cases:
            rr = [r for r in rows if r["sigma"] == sig and (r["mode"], r["shape"], r["tilt"], r["azim"]) == c]
            fe = np.array([fiber_end(r) for r in rr])
            tp = np.array([r["mon_tap"] for r in rr]) + floor
            f = facet.get((*c, sig))
            per.append(dict(case=c, fe_mean=float(fe.mean()), fe_p90=float(np.percentile(fe, 90)),
                            fe_max=float(fe.max()), tap_max=float(tp.max()), core_max=max(r["core"] for r in rr),
                            trips=int(np.sum(tp >= trip_w)), facet_fe=None if f is None else fiber_end(f)))
        worst = max(per, key=lambda d: d["fe_max"])
        fsum = [(d["fe_mean"], d["facet_fe"]) for d in per if d["facet_fe"] is not None]
        short.append(dict(sigma=sig, patterns=N_PAT, cases=len(per),
                          worst_case=f"{worst['case'][0]}, {worst['case'][1]}, {worst['case'][3]}°",
                          worst_fe_mean=round(worst["fe_mean"], 2), worst_fe_p90=round(worst["fe_p90"], 2),
                          worst_fe_max=round(worst["fe_max"], 2),
                          worst_facet_fe=None if worst["facet_fe"] is None else round(worst["facet_fe"], 2),
                          tap_max=round(max(d["tap_max"] for d in per), 1),
                          core_max=round(max(d["core_max"] for d in per), 3),
                          trips=sum(d["trips"] for d in per), runs=len(per) * N_PAT,
                          sum_pattern_mean=round(sum(a for a, _ in fsum), 1),
                          sum_facet=round(sum(b for _, b in fsum), 1)))

    # 2. long waves: whole-pool tilt maps, weighted
    zero_check = []
    long_tab, long_cases = [], []
    for c in cases:
        mm = [r for r in mrows if (r["mode"], r["shape"], r["tilt"], r["azim"]) == c]
        pts = [(r["tx"], r["ty"]) for r in mm]
        fe = np.array([fiber_end(r) for r in mm])
        tp = np.array([r["mon_tap"] for r in mm]) + floor
        core = np.array([r["core"] for r in mm])
        z = [r for r in mm if r["tx"] == 0 and r["ty"] == 0][0]
        zero_check.append(fiber_end(z))
        over = tp >= trip_w
        # the smallest whole-pool tilt that reaches the trip, and which way it leans
        tmag = np.hypot([a for a, _ in pts], [b for _, b in pts])
        tmin = float(tmag[over].min()) if over.any() else None
        lean = None
        if over.any():
            k = int(np.argmin(np.where(over, tmag, np.inf)))
            lean = [pts[k][0], pts[k][1]]
        d = dict(mode=c[0], shape=c[1], tilt=c[2], azim=c[3], tilt_to_trip_rad=tmin, lean_at_trip=lean,
                 fe_map_max=round(float(fe.max()), 1), tap_map_max=round(float(tp.max()), 1),
                 core_map_max=round(float(core.max()), 3), by_sigma={})
        for sig in SIGMAS:
            w, outside = weigh(pts, sig)
            d["by_sigma"][f"{sig:g}"] = dict(fe_mean=round(float(np.sum(w * fe)), 2),
                                             tap_mean_on_map=round(float(np.sum(w * tp) / max(np.sum(w), 1e-12)), 2),
                                             share_over_trip=round(float(np.sum(w * over) + outside), 5),
                                             share_over_25pct=round(float(np.sum(w * (tp >= 0.25 * P)) + outside), 5),
                                             share_over_50pct=round(float(np.sum(w * (tp >= 0.50 * P)) + outside), 5),
                                             share_fe_over_250=round(float(np.sum(w * (fe > 250.0))), 5),
                                             share_outside_map=round(outside, 5))
        d["map_tx_ty_fiberend_core_tap"] = [[a, b, round(float(x), 2), round(float(y), 3), round(float(z), 2)]
                                            for (a, b), x, y, z in zip(pts, fe, core, tp)]
        long_cases.append(d)
    for sig in SIGMAS:
        k = f"{sig:g}"
        worst = max(long_cases, key=lambda d: d["by_sigma"][k]["share_over_trip"])
        f = facet.get((worst["mode"], worst["shape"], worst["tilt"], worst["azim"], sig))
        long_tab.append(dict(sigma=sig, worst_case=f"{worst['mode']}, {worst['shape']}, {worst['azim']}°",
                             worst_share_over_trip=worst["by_sigma"][k]["share_over_trip"],
                             worst_tap_mean=worst["by_sigma"][k]["tap_mean_on_map"],
                             max_share_over_25pct=max(d["by_sigma"][k]["share_over_25pct"] for d in long_cases),
                             max_share_over_50pct=max(d["by_sigma"][k]["share_over_50pct"] for d in long_cases),
                             worst_fe_mean=worst["by_sigma"][k]["fe_mean"],
                             worst_facet_fe=None if f is None else round(fiber_end(f), 2),
                             mean_share_over_trip=round(float(np.mean(
                                 [d["by_sigma"][k]["share_over_trip"] for d in long_cases])), 5),
                             sum_fe_mean=round(sum(d["by_sigma"][k]["fe_mean"] for d in long_cases), 1),
                             sum_facet=round(sum(fiber_end(facet[(d["mode"], d["shape"], d["tilt"], d["azim"], sig)])
                                                 for d in long_cases if (d["mode"], d["shape"], d["tilt"], d["azim"],
                                                                         sig) in facet), 1)))
    reach = [d["tilt_to_trip_rad"] for d in long_cases if d["tilt_to_trip_rad"] is not None]
    bead_smooth = {}
    bp = HERE / "out" / H.out_name("bead", WHICH)
    if bp.exists():
        for r in json.loads(bp.read_text())["rows"]:
            if r["defocus"] == 19.0 and r.get("alloy", "Cu") == "Cu":
                bead_smooth[(r["mode"], r["shape"], r["tilt"], r["azim"])] = fiber_end(r)
    zsum = sum(zero_check)
    bsum = sum(bead_smooth.get(c, 0.0) for c in cases)
    out = dict(note=__doc__.split("\n\n")[0], head=WHICH, quick=QUICK, n_rays_short=N_RAYS, n_rays_map=N_RAYS_MAP,
               patterns=N_PAT, map_step_rad=MAP_STEP, map_radius_rad=MAP_R, map_points=len(grid),
               lc_short_mm=REGIMES["short"], sigmas=SIGMAS, floor_W=floor, trip_W=trip_w,
               field_rms_slope_check=field_check(), short=short, long=long_tab,
               smallest_tilt_to_trip_rad=None if not reach else round(min(reach), 3),
               cases_that_can_trip=len(reach), zero_tilt_vs_run_bead=dict(map=round(zsum, 1), run_bead=round(bsum, 1)),
               long_cases=long_cases,
               short_rows=[{k: r[k] for k in ("mode", "shape", "tilt", "azim", "sigma", "pattern", "core", "cladding",
                                              "fiber_unguided", "ferrule", "qbh_face", "mon_tap", "chamber")}
                           for r in rows],
               seconds=round(time.time() - t0, 1))
    (HERE / "out" / H.out_name(STEM, WHICH, quick=QUICK)).write_text(json.dumps(out, indent=1))

    L = ["# Frozen ripple patterns (generated by run_ripple_frozen.py)\n",
         f"Head {WHICH}, 1 kW, Cu pool (R 0.90 liquid), focus 19 mm above, pushing at {TILTS[0]}° (the beam along the "
         f"travel, within 45°): 27 beads (3 shapes x 3 settings x 3 directions). W at 1 kW. 'Tap' includes the ghost "
         f"floor ({floor:.1f} W); the trip is at {trip_w:.0f} W.\n",
         "Field check (total RMS slope over 200 patterns, asked: got): " + ", ".join(
             f"{k}: {v:g}" for k, v in out["field_rms_slope_check"].items()) + "\n",
         f"## 1. Short waves (lc {REGIMES['short']:g} mm), {N_PAT} patterns a case, {N_RAYS:,} rays\n",
         "| RMS slope (rad) | Runs | Worst case | its mean | its p90 | its largest | facet model, same case | "
         "Largest tap | Largest core | Runs over the trip | All cases: mean over patterns / facet model |",
         "|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for t in short:
        fct = "" if t["worst_facet_fe"] is None else f"{t['worst_facet_fe']:.1f}"
        L.append(f"| {t['sigma']:g} | {t['runs']} | {t['worst_case']} | {t['worst_fe_mean']:.1f} | "
                 f"{t['worst_fe_p90']:.1f} | {t['worst_fe_max']:.1f} | {fct} | {t['tap_max']:.1f} | "
                 f"{t['core_max']:.3f} | {t['trips']} | {t['sum_pattern_mean']:.0f} / {t['sum_facet']:.0f} |")
    L += ["", f"## 2. Long waves: whole-pool tilts, {len(grid)} tilts a case out to {MAP_R:g} rad, "
          f"{N_RAYS_MAP:,} rays each\n",
          f"At zero tilt the maps give {zsum:.1f} W summed over the 27 cases, against {bsum:.1f} W from run_bead.py "
          "(the same smooth beads, other rays).\n",
          "Share of the time over the trip, for a pool whose whole-surface tilt is Gaussian with the RMS slope given "
          "(tilts beyond the map counted as over):\n",
          "| RMS slope (rad) | Worst case | its share over the trip | its mean tap | its mean fiber end | "
          "facet model, same case | Mean share over the 27 cases | Largest share over 25 % / 50 % of output | "
          "All cases: weighted mean / facet model |",
          "|---:|---|---:|---:|---:|---:|---:|---|---|"]
    for t in long_tab:
        fct = "" if t["worst_facet_fe"] is None else f"{t['worst_facet_fe']:.1f}"
        L.append(f"| {t['sigma']:g} | {t['worst_case']} | {t['worst_share_over_trip'] * 100:.2f} % | "
                 f"{t['worst_tap_mean']:.1f} | {t['worst_fe_mean']:.1f} | {fct} | "
                 f"{t['mean_share_over_trip'] * 100:.2f} % | {t['max_share_over_25pct'] * 100:.3f} % / "
                 f"{t['max_share_over_50pct'] * 100:.3f} % | {t['sum_fe_mean']:.0f} / {t['sum_facet']:.0f} |")
    L += ["", f"Smallest whole-pool tilt that reaches the trip: "
          f"{'none on the map' if not reach else f'{min(reach):.2f} rad ({math.degrees(min(reach)):.0f}°)'}; "
          f"{len(reach)} of 27 cases reach it somewhere on the map.\n",
          "| Setting, shape, direction | Tilt to trip, rad | Leaning (tx, ty) | Largest fiber end on the map | "
          "Largest core | Share over the trip at 0.05 / 0.1 / 0.2 rad |",
          "|---|---:|---|---:|---:|---|"]
    for d in sorted(long_cases, key=lambda d: (d["tilt_to_trip_rad"] is None, d["tilt_to_trip_rad"] or 0)):
        tt = "" if d["tilt_to_trip_rad"] is None else f"{d['tilt_to_trip_rad']:.2f}"
        ln = "" if d["lean_at_trip"] is None else f"({d['lean_at_trip'][0]:g}, {d['lean_at_trip'][1]:g})"
        sh = " / ".join(f"{d['by_sigma'][f'{sg:g}']['share_over_trip'] * 100:.2f} %" for sg in SIGMAS)
        L.append(f"| {d['mode']}, {d['shape']}, {d['azim']}° | {tt} | {ln} | {d['fe_map_max']:.0f} | "
                 f"{d['core_map_max']:.2f} | {sh} |")
    L.append(f"\n{time.time() - t0:.0f} s")
    (HERE / "out" / H.out_name(STEM, WHICH, quick=QUICK, ext=".md")).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
