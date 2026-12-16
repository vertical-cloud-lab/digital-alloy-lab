#!/usr/bin/env python3
"""Where a head tilt turns (issue 451, §10.4 and §10.8): about the bed, as the tracer models it, or about the head's
seat, as a shim alone does.

beamline.Config.head_tilt leans the plate's normal against the optics, and returns.geometry finds each bed point's
chief ray with the head untilted. That is the head turned about the point where its axis meets the bed: every bed
point keeps its place in the field, and its lean grows by the whole tilt. A shim under the head turns it about its
seat instead, the lens flange at beamline.FLANGE_A (346.66 mm above the bed). The axis then meets the bed
FLANGE_A x tan(tilt) further toward +y for the right way (6.05 mm at 1 deg), and each bed point sits that much nearer
the axis in the field. Since the chief rays fan out from F/k above the bed (296-439 mm, near the seat), its lean
changes by only tilt x (1 - FLANGE_A k / F). Here the seat case is the tracer's tilt with Config.axis moved by
FLANGE_A x tan(tilt): the core return of a smooth pool on run_design.py's basis (the T3 blanks on a 1 mm grid, 40
shapes, 8 scan directions, k 0.58 and 0.86, with ftctl's hatch rule taken about the drawn axis), uncoated slide.
Its bed-pivot rows repeat out/design.json's tilt_pool and out/wedge.json's design_basis (checked when it runs).

-> out/pivot.json.  Run: /path/to/python desktop-lpbf/analysis/optics/back-reflection/sim/run_pivot.py
(numpy; about 30 s)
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


def seat(deg):
    """The tracer's head tilt (deg, + the right way) turned about the seat: the axis moved along y."""
    t = math.radians(deg)
    ax = B.AXIS
    return dict(head_tilt=(0.0, t), axis=(ax[0], ax[1] + B.FLANGE_A * math.tan(t)))


CASES = {
    "level": {},
    "1 deg the right way, about the bed": dict(head_tilt=(0.0, math.radians(1.0))),
    "1 deg the right way, about the seat": seat(1.0),
    "3 deg the right way, about the bed": dict(head_tilt=(0.0, math.radians(3.0))),
    "3 deg the right way, about the seat": seat(3.0),
    "1 deg the wrong way, about the bed": dict(head_tilt=(0.0, -math.radians(1.0))),
    "1 deg the wrong way, about the seat": seat(-1.0),
}


def main():
    t0 = time.time()
    g = S.Grid(1024, 0.5)
    _, _, xy = RT.plate_grid(1.0)
    xy = xy[RT.in_blanks(xy)]
    Ts = RT.stack_T(B.Config())
    scale = RT.P_LASER * RT.T_LENS * Ts * RP.R_LIQ * Ts * RT.T_LENS
    geos = {(c, k): RT.geometry(B.Config(k2=k, **kw), xy)["alpha"] for c, kw in CASES.items() for k in (0.58, 0.86)}
    rel = xy - np.array(B.Config().axis)                 # ftctl's hatch rule uses the drawn axis
    out_dir = np.degrees(np.arctan2(rel[:, 1], rel[:, 0]))
    worst = {c: 0.0 for c in CASES}
    worst_rule = {c: 0.0 for c in CASES}
    shapes = [(d, w, L) for d in (1.0, 2.0, 5.0, 10.0, 20.0) for w in (40.0, 60.0) for L in (0.0, 10.0, 20.0, 40.0)]
    for d, w, L in shapes:
        for sd in range(0, 360, 45):
            a, eta = S.core_map(g, S.pool_surface(g, d, w, L, sd))
            inward = np.abs((sd - out_dir + 180) % 360 - 180) >= 90.0
            for (c, k), al in geos.items():
                W = scale * S.eta_at(a, eta, al[:, 0], al[:, 1])
                worst[c] = max(worst[c], float(W.max()))
                if inward.any():
                    worst_rule[c] = max(worst_rule[c], float(W[inward].max()))
    lean = {}
    for c, kw in CASES.items():
        t = kw.get("head_tilt", (0.0, 0.0))[1]
        lean[c] = {f"k {k:.2f}": float(1e3 * (RT.geometry(B.Config(k2=k, **kw), xy)["u"][:, 1] + t).min())
                   for k in (0.58, 0.72, 0.86)}
    # the bed-pivot rows repeat the design basis
    des = json.loads((OUT / "design.json").read_text())["tilt_pool"]
    wed = json.loads((OUT / "wedge.json").read_text())["design_basis"]["core"]
    for c, ref in (("level", des["level"]), ("3 deg the right way, about the bed", des["head tilted 3 deg the right way"]),
                   ("1 deg the right way, about the bed", wed["head tilted 1 deg the right way"]),
                   ("1 deg the wrong way, about the bed", wed["head tilted 1 deg the wrong way"])):
        a, b = worst_rule[c], ref["worst_with_direction_rule_W"]
        assert abs(a - b) <= 1e-6 * max(1.0, b), (c, a, b)
    rows = {c: dict(worst_W=worst[c], worst_with_direction_rule_W=worst_rule[c],
                    min_lean_on_blanks_mrad=lean[c], axis_on_bed=list(CASES[c].get("axis", B.AXIS)))
            for c in CASES}
    for c, r in rows.items():
        print(f"{c}: {r['worst_with_direction_rule_W']:.2f} W with the rule ({r['worst_W']:.1f} any direction), "
              f"least lean {min(r['min_lean_on_blanks_mrad'].values()):.1f} mrad", flush=True)
    res = dict(note="core W at 400 W, uncoated slide, smooth pool, worst over the T3 blanks (1 mm grid, 40 shapes, 8 "
                    "directions, k 0.58/0.86), with and without ftctl's hatch rule; 'about the seat': the head turned "
                    "about the lens flange (beamline.FLANGE_A above the bed), so its axis meets the bed FLANGE_A x "
                    "tan(tilt) further toward +y; min_lean_on_blanks_mrad: the least lean of a chief ray against the "
                    "plate's normal over the blanks, toward +y",
               flange_mm=B.FLANGE_A, rows=rows)
    (OUT / "pivot.json").write_text(json.dumps(res, indent=1) + "\n")
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
