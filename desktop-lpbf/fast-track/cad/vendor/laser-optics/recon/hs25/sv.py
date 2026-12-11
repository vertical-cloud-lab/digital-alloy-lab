"""Single-view constrained solves: a point picked in one calibrated photo, with all but one or two of its stack
coordinates known from the block fit, is solved for the rest by least squares on its pixel (1.5 px picking sigma).
The demo prints the checks made on the block's faces before stackfit2.py (c0 and b1 from one view, the b of the block's
-c face edge along photo 06, the chamfer's leg from photo 08's chamfer corner, and the block's and the plate's top)."""
import sys

import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from camfit import project  # noqa: E402
from tri import CAM, X0, YIN, ZIN  # noqa: E402


def head(a, b, c):
    return np.array([X0 - a, YIN + c, ZIN + b])


def solve(view, uv, f, x0):
    """f(t) -> (a,b,c) for unknown vector t; least squares on the pixel."""
    def r(t):
        return project(CAM[view], [head(*f(t))])[0][0] - np.asarray(uv)
    s = least_squares(r, np.atleast_1d(np.asarray(x0, float)))
    J = s.jac
    cov = np.linalg.pinv(J.T @ J) * 1.5 ** 2
    return s.x, np.sqrt(np.diag(cov)), np.linalg.norm(r(s.x))


if __name__ == "__main__":
    A0, B0, C1, AMC = 69.0, -38.8, 45.8, 94.3        # the first fit's a0, b0, c1 and a1 - ch
    print("c0 from 06 (476,330):", solve("06", (476, 330), lambda t: (A0, B0, t[0]), [-37]))
    print("c0 from 06 (480.5,267.5) as (a1-ch,b0,c0):", solve("06", (480.5, 267.5), lambda t: (AMC, B0, t[0]), [-37]))
    print("b1 from 08 (515,285) at (a0,.,c1):", solve("08", (515, 285), lambda t: (A0, t[0], C1), [40]))
    for x in (600, 610, 622, 642):
        y = 287 + (x - 600) * (-0.344)
        print(f"b at 06 ({x},{y:.0f}) on (a0,.,c0=-37.5):", solve("06", (x, y), lambda t: (A0, t[0], -37.5), [40]))
    print("ch from 08 K4 (564.5,77.5) = (amc+ch, b0+ch, c1):",
          solve("08", (564.5, 77.5), lambda t: (AMC + t[0], B0 + t[0], C1), [50]))
    print("a1,b1 from 08 K3 (514.5,86) = (a1,b1,c1):", solve("08", (514.5, 86), lambda t: (t[0], t[1], C1), [150, 40]))
    print("a,b from 08 (498.5,86.5) = plate outer top cp1 (a,b,c1):",
          solve("08", (498.5, 86.5), lambda t: (t[0], t[1], C1), [150, 50]))
