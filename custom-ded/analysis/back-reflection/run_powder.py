#!/usr/bin/env python3
"""Powder-covered plates: the "powder first" start, particle by particle (issue 514).

Before the pool forms, blown powder lands on the plate under the spot. powder.PowderLayer drops 45-150 um spheres onto
the plate (ballistic deposition in a periodic 1.2 mm cell) and follows each ray through them with Fresnel reflection
at every hit. Cases (every coverage is an estimate of what a few hundred ms of blown powder leaves):

    coverage 0.3     a sprinkle, most of the plate bare
    coverage 0.6     about one particle deep where covered
    2 layers         the mean top two median diameters up (coverage 0.85-0.95)

Particles: Cu, NAB and CuNi 90/10 at the polished-solid reflectance (gas-atomized powder is bright; the worst case).
Plate under them: the same alloy, polished (worst) or oxidized. Head tilts 0, 3, 6, 10 and 15 degrees, focus 19 mm
above the surface, the head's real lenses. Each case is the mean over 3 powder realizations (and its spread), since one
frozen layer can line a particle up with the beam (the LPBF study's sampling lesson). The coherent-backscatter peak
(a wave effect, up to 2x on the multiply-scattered share within a few mrad of the reversed beam) is not in the trace;
the README applies it as a factor on the core.

    python run_powder.py      # about 10-15 min on two processes
Writes out/powder.json.
"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import head as H  # noqa: E402
import materials as M  # noqa: E402
from powder import PowderLayer  # noqa: E402

N = 20_000
WHICH = H.head_arg()
TILTS = [0, 3, 6, 10, 15]
ALLOYS = ["Cu", "NAB", "CuNi90"]
COVERS = {"sprinkle 0.3": dict(coverage=0.3), "monolayer 0.6": dict(coverage=0.6), "2 layers": dict(mean_layers=2.0)}
PLATES = ["polished", "oxidized"]
SEEDS = [11, 12, 13]
KEYS = ["core", "cladding", "fiber_unguided", "ferrule", "qbh_face", "collimator_housing", "collimator_mount",
        "upper_tube", "focus_mount", "lower_tube", "window_mount", "window_abs", "drawer", "bore", "tip_face",
        "outer_cone", "chamber", "work_abs", "reflected", "through_window", "unresolved", "mon_tap"]
_H = {}


def head():
    if "h" not in _H:
        _H["h"] = H.trim_focus(H.make(WHICH, defocus=19.0))
    return _H["h"]


def one(args):
    alloy, cover, plate, tilt, seed = args
    st = M.states(alloy)
    w = PowderLayer(st["polished"], st[plate], cell=1.2, seed=seed, tilt_deg=tilt, **COVERS[cover])
    tal, _ = H.run(head(), w, n=N, seed=seed * 100 + tilt)
    return dict(alloy=alloy, cover=cover, plate=plate, tilt=tilt, seed=seed, coverage=round(w.coverage, 3),
                mean_top_um=round(w.mean_top * 1e3, 1), n_particles=w.n_part,
                **{k: round(tal.get(k, 0.0), 4) for k in KEYS})


def main():
    t0 = time.time()
    jobs = [(a, c, p, t, s) for a in ALLOYS for c in COVERS for p in PLATES for t in TILTS for s in SEEDS]
    with ProcessPoolExecutor(max_workers=2) as ex:
        rows = list(ex.map(one, jobs, chunksize=3))
    summ = []
    for a in ALLOYS:
        for c in COVERS:
            for p in PLATES:
                for t in TILTS:
                    sub = [r for r in rows if (r["alloy"], r["cover"], r["plate"], r["tilt"]) == (a, c, p, t)]
                    fe = np.array([r["core"] + r["cladding"] + r["fiber_unguided"] + r["ferrule"] + r["qbh_face"]
                                   for r in sub])
                    summ.append(dict(alloy=a, cover=c, plate=p, tilt=t,
                                     coverage=float(np.mean([r["coverage"] for r in sub])),
                                     core_mean=float(np.mean([r["core"] for r in sub])),
                                     core_max=float(np.max([r["core"] for r in sub])),
                                     clad_mean=float(np.mean([r["cladding"] for r in sub])),
                                     clad_max=float(np.max([r["cladding"] for r in sub])),
                                     fiber_end_mean=float(fe.mean()), fiber_end_max=float(fe.max()),
                                     through_window_mean=float(np.mean([r["through_window"] for r in sub])),
                                     nozzle_mean=float(np.mean([r["bore"] + r["tip_face"] + r["outer_cone"]
                                                                for r in sub])),
                                     reflected_mean=float(np.mean([r["reflected"] for r in sub]))))
    out = dict(note=__doc__.split("\n\n")[0], n_rays=N, seeds=SEEDS, rows=rows, summary=summ,
               seconds=round(time.time() - t0, 1))
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / H.out_name("powder", WHICH)).write_text(json.dumps(out, indent=1))
    for s in summ:
        print(f"{s['alloy']:6s} {s['cover']:14s} plate {s['plate']:8s} tilt {s['tilt']:2d}: cov {s['coverage']:.2f} "
              f"core {s['core_mean']:6.3f} (max {s['core_max']:6.3f}) clad {s['clad_mean']:6.2f} fiber end "
              f"{s['fiber_end_mean']:6.1f} (max {s['fiber_end_max']:6.1f}) window {s['through_window_mean']:6.1f} "
              f"reflected {s['reflected_mean']:5.0f}")
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
