"""Inputs for orc/deme_doser.py's doser4 case, made on the runner with the same generator the LIGGGHTS cases use:
the micro line tube (10 mm bore, 2-start, 6 turns) as an OBJ in world coordinates (meters, exit center at the origin,
tilted 22.5 deg, gravity -z) and its pre-fill at CG 4 (npy, meters).

    /tmp/venv/bin/python desktop-lpbf/analysis/doser-line/orc/make_inputs.py
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "dem")))
import doser_dem as dd  # noqa: E402
from auger_geometry import AugerParams, auger_triangles  # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, "..", "out", "dem"))
MICRO = dict(bore_r=5.0, core_r=2.0, pitch=5.0, flight_t=1.2, n_turns=6, feed_h=4, funnel_h=6.0, funnel_top_r=4.3,
             exit_r=1.25, n_theta=40, dr=1.0, starts=2)


def main():
    os.makedirs(OUT, exist_ok=True)
    P = AugerParams(**MICRO)
    a = math.radians(22.5)
    tris = auger_triangles(P)                            # twin frame, mm
    W = dd.to_world(tris.reshape(-1, 3), a).reshape(tris.shape) * 1e-3
    with open(os.path.join(OUT, "micro_tube_world.obj"), "w") as f:
        for t in W:
            for v in t:
                f.write(f"v {v[0]:.7e} {v[1]:.7e} {v[2]:.7e}\n")
        for i in range(len(W)):
            f.write(f"f {3 * i + 1} {3 * i + 2} {3 * i + 3}\n")
    fr, dreal = dd.psd_bins()
    d_mm = dreal * 4.0 * 1e-3
    pts, types = dd.initial_packing(P, d_mm, fr, P.z_top - d_mm.max(), seed=7)
    keep = (pts[:, 0] < -0.5) | (pts[:, 2] < P.funnel_h)
    pts = pts[keep]
    Pw = dd.to_world(pts, a) * 1e-3
    np.save(os.path.join(OUT, "micro_fill_cg4.npy"), Pw)
    print(json.dumps(dict(triangles=len(W), fill_points=len(Pw), d_parcel_mm=d_mm.tolist())))


if __name__ == "__main__":
    main()
