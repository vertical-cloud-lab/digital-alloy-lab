"""How much the stack fit leans on each camera's calibration. A long lens trades focal length against distance
(calibrate.py: f 2772 +- 225 px in 06, 2661 +- 144 px in 08), which stackfit2.py's sigma (cameras held) leaves out.
Each camera is refitted with f held at f +- 1 sigma (its pose free), the stack refitted, and the parameters' shifts
taken as the camera's share of their uncertainty, added in quadrature over the two views. Writes CAL/camsens.json."""
import json
import sys

import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import calibrate as CB  # noqa: E402
import stackfit2 as SF  # noqa: E402
from camfit import project  # noqa: E402
from common import CAL  # noqa: E402

# derived sizes: name -> gradient over stackfit2.NAMES (a0, a1, b0, b1, c0, c1, ch, tp, cp0, dcp1, dap1)
DERIVED = {"block length a1 - a0": [-1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0],
           "block height b1 - b0": [0, 0, -1, 1, 0, 0, 0, 0, 0, 0, 0],
           "block width c1 - c0": [0, 0, 0, 0, -1, 1, 0, 0, 0, 0, 0],
           "plate's outer face b1 + tp": [0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0],
           "plate's +c edge c1 + dcp1": [0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0],
           "plate width c1 + dcp1 - cp0": [0, 0, 0, 0, 0, 1, 0, 0, -1, 1, 0],
           "plate's far end a1 + dap1": [0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1]}

if __name__ == "__main__":
    p_fit = np.load(CAL / "stack_p2.npy")
    sd_fit = np.sqrt(np.diag(np.load(CAL / "stack_cov2.npy")))
    cams = {v: np.load(CAL / f"cam{v}.npy") for v in ("06", "08")}
    shift = {}
    for view, pts in CB.VIEWS.items():
        X = np.array([v[0] for v in pts.values()], float)
        x = np.array([v[1] for v in pts.values()], float)
        w = np.array([v[2] for v in pts.values()], float)
        p = cams[view]
        sf, _ = CB.f_sigma(p, X, x, w)
        rows = []
        for sgn in (-1.0, 1.0):
            f_new = p[0] + sgn * sf

            def r6(q):
                u, _ = project(np.r_[f_new, p[1], p[2], q], X)
                return ((u - x) * w[:, None]).ravel()
            q = least_squares(r6, p[3:]).x
            u, _ = project(np.r_[f_new, p[1], p[2], q], X)
            rms = float(np.sqrt(np.mean(np.sum((u - x) ** 2, axis=1))))
            SF.CAMS.update(cams)
            SF.CAMS[view] = np.r_[f_new, p[1], p[2], q]
            sol = least_squares(SF.residuals, p_fit)
            rows.append(sol.x - p_fit)
            print(f"{view} f {f_new:.0f} (calibration rms {rms:.2f} px): stack rms "
                  f"{np.sqrt(np.mean(sol.fun ** 2)):.2f} px, shifts " +
                  " ".join(f"{n} {d:+.2f}" for n, d in zip(SF.NAMES, sol.x - p_fit)))
        shift[view] = np.max(np.abs(rows), axis=0)
        G = np.array(list(DERIVED.values()), float)
        shift[view + "_derived"] = np.max(np.abs(np.array(rows) @ G.T), axis=0)
        SF.CAMS.update(cams)
    sd_cam = np.sqrt(shift["06"] ** 2 + shift["08"] ** 2)
    sd_all = np.sqrt(sd_fit ** 2 + sd_cam ** 2)
    print("parameter  value  sd(fit)  sd(cameras)  sd(total)")
    for n, v, a, b, c in zip(SF.NAMES, p_fit, sd_fit, sd_cam, sd_all):
        print(f"{n:5s} {v:8.2f} {a:6.2f} {b:6.2f} {c:6.2f}")
    G = np.array(list(DERIVED.values()), float)
    cov = np.load(CAL / "stack_cov2.npy")
    dv = G @ p_fit
    dsd_fit = np.sqrt(np.einsum("ij,jk,ik->i", G, cov, G))
    dsd_cam = np.sqrt(shift["06_derived"] ** 2 + shift["08_derived"] ** 2)
    dsd_all = np.sqrt(dsd_fit ** 2 + dsd_cam ** 2)
    for n, v, a, b, c in zip(DERIVED, dv, dsd_fit, dsd_cam, dsd_all):
        print(f"{n:30s} {v:8.2f} {a:6.2f} {b:6.2f} {c:6.2f}")
    json.dump(dict(names=SF.NAMES, p=p_fit.tolist(), sd_fit=sd_fit.tolist(), sd_cam=sd_cam.tolist(),
                   sd_total=sd_all.tolist(), shift_06=shift["06"].tolist(), shift_08=shift["08"].tolist(),
                   derived={n: dict(value=float(v), sd_fit=float(a), sd_cam=float(b), sd_total=float(c))
                            for n, v, a, b, c in zip(DERIVED, dv, dsd_fit, dsd_cam, dsd_all)}),
              open(CAL / "camsens.json", "w"), indent=1)
