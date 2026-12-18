#!/usr/bin/env python3
"""A rippled pool: how the return changes when the pool's surface is not smooth (issue 514).

The aluminum LPBF's study found that a rippled pool can return more than a smooth one (desktop-lpbf back-reflection
README, section 10.4: capillary ripples of Rq 0.05-0.4 um over 15 um and long waves of 0.5-2 um over 60 um, or random
tilts of the whole pool). A DED pool is ten times larger, its surface oscillates, and the bead behind it freezes the
ripple (chevrons). No measurement of a copper DED pool's surface slopes at this scale was found, so the ripple is a
facet model with an RMS slope sigma (estimates, bracketing it): 0.05 rad (a gentle ripple: 4 um over 0.5 mm),
0.1 rad and 0.2 rad (a strong one: 10 um over 0.3 mm), where slope ~ 2 pi x amplitude / wavelength. The ripple
wavelengths are far above 1.08 um, so geometric optics (tilted facets) holds. The same sigma goes on the liquid pool
and on the solid bead behind it (surfaces.Bead pool_sigma, solid_sigma; surfaces.Cap pool_sigma).

Two parts:
  1. beads: the shapes, settings, tilts and 12 scan directions of run_bead.py (focus 19 mm above; run_bead.py shows
     the focus sign moves results by a few percent), each at sigma 0.05, 0.1, 0.2;
  2. smooth-cap worst cases from the pool-cap scan (the three run_design.py picks per tilt: most core, most on the
     fiber end, most left inside the head), through the real lenses, at sigma 0 (a check against run_design.py),
     0.05, 0.1, 0.2.

    python run_ripple.py [--head B|C]     # about 10 min on two processes
Writes out/ripple.json and out/ripple.md (`--head C`: out/ripple_headC.*).
"""
from __future__ import annotations

import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import head as H  # noqa: E402
import materials as M  # noqa: E402
import surfaces as S  # noqa: E402
from run_bead import KEYS, MODES, SHAPES  # noqa: E402

WHICH = H.head_arg()
N_BEAD = 40_000
N_CAP = 100_000
TILTS = [0, 3, 6, 10, 15]
AZIMS = list(range(0, 360, 30))
SIGMAS = [0.05, 0.1, 0.2]

_HEADS = {}


def head(dz):
    if dz not in _HEADS:
        _HEADS[dz] = H.trim_focus(H.make(WHICH, defocus=dz))
    return _HEADS[dz]


def fiber_end(r):
    return r["core"] + r["cladding"] + r["fiber_unguided"] + r["ferrule"] + r["qbh_face"]


def walls(r):
    return sum(r[k] for k in ("collimator_housing", "collimator_mount", "upper_tube", "focus_mount", "lower_tube",
                              "window_mount", "drawer"))


def sector(tilt, az):
    if tilt == 0:
        return "level"
    az = az % 360
    if 225 <= az <= 315:
        return "push"
    if 45 <= az <= 135:
        return "drag"
    return "across"


def one_bead(args):
    mode, shape, tilt, az, sig, n, seed = args
    cu = M.states("Cu")
    work = S.Bead(mat_pool=cu["liquid_hi"], mat_solid=cu["hot"], mat_sub=cu["oxidized"], mode=mode, hatch=1.2,
                  tilt_deg=tilt, azim_deg=az, pool_sigma=sig, solid_sigma=sig, **SHAPES[shape])
    tal, _ = H.run(head(19.0), work, n=n, seed=seed)
    return dict(part="bead", mode=mode, shape=shape, tilt=tilt, azim=az, sigma=sig,
                **{k: round(tal.get(k, 0.0), 4) for k in KEYS})


def one_cap(args):
    pick, Rc, w, y0, dz, tilt, sig, n, seed = args
    cu = M.states("Cu")
    work = S.Cap(Rc, w, cu["liquid_hi"], cu["polished"], y0=y0, tilt_deg=tilt, pool_sigma=sig)
    tal, _ = H.run(head(dz), work, n=n, seed=seed)
    return dict(part="cap", pick=pick, Rc=None if not math.isfinite(Rc) else Rc, w=w, y0=y0, defocus=dz, tilt=tilt,
                sigma=sig, **{k: round(tal.get(k, 0.0), 4) for k in KEYS})


def cap_picks():
    """run_design.py's three picks per tilt, from this head's pool-cap scan (pool centers within 1.5 mm)."""
    pool = json.loads((HERE / "out" / H.out_name("pool_scan", WHICH)).read_text())

    def fe(r):
        return r["core"] + r["cladding"] + r["ferrule"] + r["qbh_face"]

    def in_head(r):
        return r["reflected"] - fe(r) - r["chamber"] - r["tip_face"] - r["bore"]

    out = []
    for tilt in TILTS:
        sub = [r for r in pool["rows"] if r["tilt"] == tilt and abs(r["y0"]) <= 1.5]
        for what, key in (("core", lambda r: r["core"]), ("fiber end", fe), ("head's walls", in_head)):
            r = max(sub, key=key)
            Rc = r["Rc"] if r["Rc"] is not None else math.inf
            out.append((what, Rc, r["w"], r["y0"], r["defocus"], tilt))
    return out


def summarize(rows, smooth):
    """Per tilt, sector and sigma: the largest fiber end, core, cladding, tap and walls over modes, shapes and
    directions; sigma 0 from run_bead.py's focus +19 rows (the smooth pool) for comparison."""
    tab = []
    for tilt in TILTS:
        for sec in ("level", "push", "across", "drag"):
            for sig in [0.0] + SIGMAS:
                src = smooth if sig == 0.0 else rows
                sub = [r for r in src if r["tilt"] == tilt and sector(tilt, r["azim"]) == sec
                       and (sig == 0.0 or r["sigma"] == sig)]
                if not sub:
                    continue
                w = max(sub, key=fiber_end)
                tab.append(dict(tilt=tilt, sector=sec, sigma=sig, n=len(sub),
                                fiber_end_max=round(fiber_end(w), 2), core_max=round(max(r["core"] for r in sub), 3),
                                cladding_max=round(max(r["cladding"] for r in sub), 2),
                                tap_max=round(max(r["mon_tap"] for r in sub), 2),
                                walls_max=round(max(walls(r) for r in sub), 1),
                                worst=dict(mode=w["mode"], shape=w["shape"], azim=w["azim"])))
    return tab


def main():
    t0 = time.time()
    jobs, seed = [], 31000
    for sig in SIGMAS:
        for mode in MODES:
            for shape in SHAPES:
                for tilt in TILTS:
                    for az in (AZIMS if tilt else [0]):
                        seed += 1
                        jobs.append((mode, shape, tilt, az, sig, N_BEAD, seed))
    cjobs = []
    for (what, Rc, w, y0, dz, tilt) in cap_picks():
        for sig in [0.0] + SIGMAS:
            seed += 1
            cjobs.append((what, Rc, w, y0, dz, tilt, sig, N_CAP, seed))
    with ProcessPoolExecutor(max_workers=2) as ex:
        rows = list(ex.map(one_bead, jobs, chunksize=4))
        crows = list(ex.map(one_cap, cjobs, chunksize=2))
    bead = json.loads((HERE / "out" / H.out_name("bead", WHICH)).read_text())
    smooth = [r for r in bead["rows"] if r["defocus"] == 19.0 and r["alloy"] == "Cu"]
    tab = summarize(rows, smooth)
    out = dict(note=__doc__.split("\n\n")[0], head=WHICH, n_rays_bead=N_BEAD, n_rays_cap=N_CAP, sigmas=SIGMAS,
               table=tab, rows=rows, cap_rows=crows, seconds=round(time.time() - t0, 1))
    (HERE / "out" / H.out_name("ripple", WHICH)).write_text(json.dumps(out, indent=1))

    L = ["# A rippled pool (generated by run_ripple.py)\n",
         f"Head {WHICH}, 1 kW, Cu pool (R 0.90 liquid), focus 19 mm above the work. Ripple: a facet model with RMS "
         "slope sigma on the pool and the bead behind it (estimates: 0.05 gentle, 0.2 strong); sigma 0 is the smooth "
         "pool of run_bead.py. W; the largest over the 3 settings, 3 shapes and the sector's scan directions. 'Tap' "
         "excludes the ghost floor.\n",
         "## Beads\n",
         "| Tilt | Sector | RMS slope (rad) | Cases | Fiber end | Core | Cladding | Tap | Head walls | Worst at |",
         "|---:|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for t in tab:
        w = t["worst"]
        L.append(f"| {t['tilt']}° | {t['sector']} | {t['sigma']:g} | {t['n']} | {t['fiber_end_max']:.1f} | "
                 f"{t['core_max']:.2f} | {t['cladding_max']:.1f} | {t['tap_max']:.1f} | {t['walls_max']:.0f} | "
                 f"{w['mode']}, {w['shape']}, {w['azim']}° |")
    L += ["", "## Smooth-cap worst cases, rippled (real lenses)\n",
          "| Tilt | Pick | Cap | RMS slope (rad) | Fiber end | Core | Cladding | Tap | Head walls |",
          "|---:|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in crows:
        cap = f"Rc {r['Rc'] if r['Rc'] is not None else 'flat'} mm, {r['w']:g} mm wide, offset {r['y0']:g}"
        L.append(f"| {r['tilt']}° | {r['pick']} | {cap} | {r['sigma']:g} | {fiber_end(r):.1f} | {r['core']:.2f} | "
                 f"{r['cladding']:.1f} | {r['mon_tap']:.1f} | {walls(r):.0f} |")
    L.append(f"\n{time.time() - t0:.0f} s")
    (HERE / "out" / H.out_name("ripple", WHICH, ext=".md")).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
