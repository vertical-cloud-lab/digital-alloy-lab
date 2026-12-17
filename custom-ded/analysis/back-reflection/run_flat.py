#!/usr/bin/env python3
"""The cold plate at first light: where a flat plate's return lands, by alloy, finish, head tilt and defocus sign
(issue 514).

Before a pool forms the beam sees the bare plate. Finishes (estimates for the roughness; reflectances from
materials.py):
  polished  specular, the polished-solid reflectance;
  oxidized  specular, the oxidized-solid reflectance (a smooth plate with an oxide film or heat tint);
  machined  facet lobe, RMS slope 0.08 rad (LPBF study's machined and ground plates, 0.03-0.15 rad), polished R;
  blasted   facet scatter, RMS slope 0.40 rad (the LPBF study's glass-bead blast), oxidized R.
Plus a mild-steel start pad, polished and blasted (Fe optical constants; oxidized steel R 0.35, estimate).
Both lens models; head tilts 0, 3, 6, 10 and 15 deg; focus 19 mm above (+) or below (-) the surface.

    python run_flat.py        # about 3 min
Writes out/flat.json.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import head as H  # noqa: E402
import materials as M  # noqa: E402
import surfaces as S  # noqa: E402

N = 200_000
WHICH = H.head_arg()
TILTS = [0, 3, 6, 10, 15]
KEYS = ["core", "cladding", "fiber_unguided", "ferrule", "qbh_face", "collimator_housing", "collimator_mount",
        "upper_tube", "focus_mount", "lower_tube", "window_mount", "window_abs", "drawer", "bore", "tip_face",
        "outer_cone", "chamber", "work_abs", "reflected", "on_work", "mon_tap"]


def plates():
    out = []
    for al in M.ALLOYS:
        st = M.states(al)
        out += [(al, "polished", st["polished"], 0.0), (al, "oxidized", st["oxidized"], 0.0),
                (al, "machined", st["polished"], 0.08), (al, "blasted", st["oxidized"], 0.40)]
    sp = M.steel_states()
    out += [("steel", "polished", sp["polished"], 0.0), ("steel", "blasted", sp["oxidized"], 0.40)]
    return out


def main():
    t0 = time.time()
    rows = []
    seed = 500
    for lens in ["ideal", H.REAL_LENS[WHICH]]:
        for dz in [19.0, -19.0]:
            h = H.trim_focus(H.make(WHICH, lens=lens, defocus=dz))
            for al, fin, mat, sig in plates():
                for tilt in TILTS:
                    seed += 1
                    work = S.Plane(mat, sigma=sig, tilt_deg=tilt)
                    n = N if (lens == "ideal" or fin == "polished") else N // 2
                    tal, _ = H.run(h, work, n=n, seed=seed)
                    rows.append(dict(lens=lens, defocus=dz, alloy=al, finish=fin, R0=round(mat.R0, 4), sigma=sig,
                                     tilt=tilt, **{k: round(tal.get(k, 0.0), 4) for k in KEYS}))
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / H.out_name("flat", WHICH)).write_text(json.dumps(
        dict(note=__doc__.split("\n\n")[0], n_rays=N, head=WHICH, rows=rows, seconds=round(time.time() - t0, 1)),
        indent=1))
    for r in rows:
        if r["lens"] == "ideal" and r["alloy"] in ("NAB", "steel"):
            print(f"{r['defocus']:+.0f} {r['alloy']:6s} {r['finish']:8s} tilt {r['tilt']:2d}: core {r['core']:7.3f} "
                  f"clad {r['cladding']:7.2f} ferrule {r['ferrule']:6.1f} qbh {r['qbh_face']:6.1f} "
                  f"col {r['collimator_housing'] + r['collimator_mount']:5.1f} foc {r['focus_mount']:5.1f} "
                  f"tubes {r['upper_tube'] + r['lower_tube']:5.1f} win {r['window_abs'] + r['window_mount']:5.1f} "
                  f"bore {r['bore']:5.1f} tip {r['tip_face']:5.1f} outer {r['outer_cone']:5.1f} "
                  f"chamber {r['chamber']:6.1f} refl {r['reflected']:6.1f}")
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
