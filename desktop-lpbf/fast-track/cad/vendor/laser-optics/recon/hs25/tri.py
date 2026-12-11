"""Two-view triangulation in the calibrated photos 06 and 08: a point seen in both is solved for by least squares on its
pixels. Returns its stack coordinates (a, b, c), their 1-sigma for a 1.5 px picking error, and each view's pixel error.
The demo triangulates the input plate's outer top corner on the c0 side (the two candidate picks in photo 06)."""
import sys

import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from camfit import project  # noqa: E402
from common import CAL, X0, YIN, ZIN  # noqa: E402

CAM = {v: np.load(CAL / f"cam{v}.npy") for v in ("06", "08")}


def tri(obs):
    def res(X):
        return np.concatenate([project(CAM[v], [X])[0][0] - np.asarray(uv) for v, uv in obs.items()])
    s = least_squares(res, np.array([X0 - 100, YIN, ZIN]))
    X = s.x
    r = res(X).reshape(-1, 2)
    J = s.jac
    cov = np.linalg.pinv(J.T @ J) * 1.5 ** 2     # 1.5 px picking sigma
    sd = np.sqrt(np.diag(cov))
    abc = (X0 - X[0], X[2] - ZIN, X[1] - YIN)
    return abc, (sd[0], sd[2], sd[1]), np.linalg.norm(r, axis=1)


if __name__ == "__main__":
    pairs = {
        "plate top outer cp0 (08 377.5,42.5 / 06 655,60)": {"08": (377.5, 42.5), "06": (655, 60)},
        "plate top outer cp0 alt (06 642.5,64)": {"08": (377.5, 42.5), "06": (642.5, 64)},
    }
    for k, o in pairs.items():
        abc, sd, e = tri(o)
        print(k, "a b c = %.1f %.1f %.1f" % abc, "+-", "%.1f %.1f %.1f" % sd, "reproj", np.round(e, 1))
