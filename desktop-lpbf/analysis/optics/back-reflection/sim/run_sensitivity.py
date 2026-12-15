#!/usr/bin/env python3
"""How matte must a blasted plate be, and how much do the estimates move the answer (issue 451, second pass)?

1. Blasted-surface parameters: Gaussian random surfaces of RMS height Rq 0.25-3 um and correlation length 5-20 um
   (RMS slope ~ sqrt(2) Rq / lc), R 0.7: the worst watts into the core over the T3 blanks (mean over 32 realizations)
   and in 1 % of spots, at k 0.58 and 0.86. This sets the drawing's "evenly matte" note.
2. The estimates the worst cases rest on, and how the answer scales with each (linear ones are stated, not rerun):
   liquid aluminum's reflectance (0.88 -> 0.96), the blasted plate's total reflectance (0.7 -> 0.9).

-> out/sensitivity.json.  Run: /path/to/python desktop-lpbf/analysis/optics/back-reflection/sim/run_sensitivity.py
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import beamline as B  # noqa: E402
import returns as RT  # noqa: E402
import run_pool as RP  # noqa: E402
import surfaces as S  # noqa: E402

OUT = HERE.parent / "out"


def main():
    _, _, xy = RT.plate_grid(1.0)
    xy = xy[RT.in_blanks(xy)]
    rows = []
    for rq in (0.25, 0.5, 1.0, 2.0, 3.0):
        for lc in (5.0, 10.0, 20.0):
            surf = RT.Surface(f"blasted Rq {rq} lc {lc}", 0.70,
                              lambda g, r, rq=rq, lc=lc: S.gaussian_surface(g, rq, lc, lc, r), 32, seed=3)
            worst = worst99 = 0.0
            for k in (0.58, 0.86):
                W, _ = RT.core_watts(B.Config(k2=k), surf, xy)
                W99, _ = RT.core_watts(B.Config(k2=k), surf, xy, p99=True)
                worst, worst99 = max(worst, float(W.max())), max(worst99, float(W99.max()))
            sl = float(np.hypot(*surf.slopes))
            rows.append(dict(Rq_um=rq, lc_um=lc, rms_slope_rad=sl, worst_W=worst, worst_p99_W=worst99,
                             specular_share=surf.spec_share))
            print(f"Rq {rq} lc {lc}: slope {sl:.3f}, worst {worst:.3g} W, 1 % {worst99:.3g} W, "
                  f"specular share {surf.spec_share:.3g}", flush=True)
    res = dict(blasted=rows,
               linear=dict(liquid_R=dict(base=RP.R_LIQ, high=RP.R_LIQ_HI, factor=RP.R_LIQ_HI / RP.R_LIQ,
                                         note="every melt-pool number scales with it"),
                           blasted_R=dict(base=0.7, high=0.9, factor=0.9 / 0.7,
                                          note="the blasted plate's numbers scale with it (estimate)"),
                           v_coat=dict(factor=(0.975 / 0.915) ** 2,
                                       note="a V-coated slide passes more light both ways (ft1t3-optics.md)"),
                           laser_power=dict(note="every return scales with the power at the plate: 200 W halves them")))
    (OUT / "sensitivity.json").write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
