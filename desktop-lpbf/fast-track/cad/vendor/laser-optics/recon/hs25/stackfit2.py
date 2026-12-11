"""Fit the input stack's block (with its 45 deg chamfer) and the input plate to corners picked in the two calibrated
listing photos (06, 08): 11 parameters, 14 corners (12 with both pixel coordinates, 2 with x only, where the edge's
end is hidden). The parameters' 1-sigma come from the Jacobian, scaled by the residual variance (at least 1.5 px).
Writes CAL/stack_p2.npy, CAL/stack_cov2.npy and CAL/stackfit2.json (parameters, sigma, covariance, each corner's error).

Parameters, in the stack frame (common.py): the block spans a0..a1, b0..b1, c0..c1; ch is the chamfer's leg across
its (a1, b0) edge; the plate is tp thick on the block's b1 face, from c = cp0 to c1 + dcp1, out to a = a1 + dap1.
The first fit (12.7 px RMS) had some of photo 06's corners misread; all picks were redone on zoomed crops after
locating each camera's center, and the corners seen in both views were checked by tri.py."""
import json
import sys

import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from camfit import project  # noqa: E402
from common import CAL, X0, YIN, ZIN  # noqa: E402


def head(a, b, c):
    return np.array([X0 - a, YIN + c, ZIN + b])


NAMES = ["a0", "a1", "b0", "b1", "c0", "c1", "ch", "tp", "cp0", "dcp1", "dap1"]


def kp(p, key):
    a0, a1, b0, b1, c0, c1, ch, tp, cp0, dcp1, dap1 = p
    ap, cp1 = a1 + dap1, c1 + dcp1
    return {
        "P_top_out_cp0": (ap, b1 + tp, cp0), "P_top_out_cp1": (ap, b1 + tp, cp1),
        "P_out_cp0_a0": (a0, b1 + tp, cp0), "P_out_cp1_a0": (a0, b1 + tp, cp1),
        "B_top_b1_c1": (a1, b1, c1), "B_chtop_c1": (a1, b0 + ch, c1), "B_chbot_c1": (a1 - ch, b0, c1),
        "B_bot_b0_c1": (a0, b0, c1), "B_bot_b1_c1": (a0, b1, c1),
        "B_bot_b0_c0": (a0, b0, c0), "B_chbot_c0": (a1 - ch, b0, c0),
    }[key]


# (u, v, which residuals: 'xy' or 'x')
OBS = {
    "08": {"P_top_out_cp0": (376.5, 39.5, "xy"), "P_top_out_cp1": (498.5, 86.5, "xy"),
           "B_top_b1_c1": (514.5, 86.0, "xy"), "B_chtop_c1": (564.5, 77.5, "xy"), "B_chbot_c1": (676.5, 189.0, "xy"),
           "B_bot_b0_c1": (671.0, 246.0, "xy"), "B_bot_b1_c1": (515.0, 285.0, "xy"), "P_out_cp1_a0": (499.0, 290.0, "x")},
    "06": {"B_bot_b0_c0": (476.0, 330.0, "xy"), "B_chbot_c0": (480.5, 267.5, "xy"), "B_bot_b0_c1": (328.0, 274.0, "xy"),
           "B_chbot_c1": (327.5, 211.0, "xy"), "P_top_out_cp0": (641.5, 64.0, "xy"), "P_out_cp0_a0": (642.0, 273.0, "x")},
}
CAMS = {k: np.load(CAL / f"cam{k}.npy") for k in OBS}


def residuals(p, obs=OBS):
    r = []
    for v, o in obs.items():
        for key, (u0, v0, m) in o.items():
            u, _ = project(CAMS[v], [head(*kp(p, key))])
            d = u[0] - np.array([u0, v0])
            r += list(d) if m == "xy" else [d[0]]
    return np.array(r)


def per_point(p):
    out = []
    for v, o in OBS.items():
        for key, (u0, v0, m) in o.items():
            u, _ = project(CAMS[v], [head(*kp(p, key))])
            d = u[0] - np.array([u0, v0])
            out.append((v, key, float(np.linalg.norm(d) if m == "xy" else abs(d[0]))))
    return out


if __name__ == "__main__":
    p0 = np.array([69.0, 152.8, -38.8, 45.5, -40.0, 45.8, 58.4, 7.8, -38.0, 0.0, 1.0])
    sol = least_squares(residuals, p0)
    p = sol.x
    r = residuals(p)
    dof = max(1, r.size - len(p))
    s2 = max(float((r ** 2).sum() / dof), 1.5 ** 2)
    cov = np.linalg.pinv(sol.jac.T @ sol.jac) * s2
    sd = np.sqrt(np.diag(cov))
    for n, v, s in zip(NAMES, p, sd):
        print(f"{n:5s} {v:8.2f} +- {s:.2f}")
    pp = per_point(p)
    for v, k, e in pp:
        print(f"  {v} {k:16s} {e:.2f} px")
    for v in OBS:
        ev = [e for vv, k, e in pp if vv == v]
        print(f"view {v}: rms {np.sqrt(np.mean(np.square(ev))):.2f} px over {len(ev)} points")
    print("rms all %.2f px, dof %d, sigma %.2f px" % (np.sqrt(np.mean(r ** 2)), dof, np.sqrt(s2)))
    a0, a1, b0, b1, c0, c1, ch, tp, cp0, dcp1, dap1 = p
    print(f"block a {a1 - a0:.1f}, b {b1 - b0:.1f}, c {c1 - c0:.1f}; chamfer leg {ch:.1f}; plate t {tp:.1f}, "
          f"width {c1 + dcp1 - cp0:.1f}, top a {a1 + dap1:.1f}")
    CAL.mkdir(parents=True, exist_ok=True)
    np.save(CAL / "stack_p2.npy", p)
    np.save(CAL / "stack_cov2.npy", cov)
    json.dump(dict(names=NAMES, p=p.tolist(), sd=sd.tolist(), cov=cov.tolist(), points=pp),
              open(CAL / "stackfit2.json", "w"), indent=1)
