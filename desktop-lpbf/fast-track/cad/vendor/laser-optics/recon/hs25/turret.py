"""The focusing turret, a stack of rings on the input axis: each ring's silhouette extremes in a calibrated photo are
fitted with a circle (a, r) about the axis (2 px picking sigma), and the ring heights are read where a given radius's
projected extreme crosses a picked image row. Photo 06 gives the lock ring's and the sleeve's a and diameter; both
photos give the heights of the sleeve, brass focus ring, lock ring and lens cell."""
import sys

import numpy as np
from scipy.optimize import brentq, least_squares

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from camfit import project  # noqa: E402
from tri import CAM, X0, YIN, ZIN  # noqa: E402


def head(a, b, c):
    return np.array([X0 - a, YIN + c, ZIN + b])


def extremes(view, a, r, b0=0.0, c0=0.0):
    th = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    P = np.array([head(a, b0 + r * np.cos(t), c0 + r * np.sin(t)) for t in th])
    u, _ = project(CAM[view], P)
    i, j = np.argmin(u[:, 0]), np.argmax(u[:, 0])
    return u[i], u[j], u


def fit_ring(view, left, right, a0=40, r0=30):
    def res(t):
        l, rr, _ = extremes(view, t[0], t[1])
        return np.r_[l - left, rr - right]
    s = least_squares(res, [a0, r0])
    J = s.jac
    cov = np.linalg.pinv(J.T @ J) * 2.0 ** 2
    return s.x, np.sqrt(np.diag(cov)), res(s.x)


def a_at(view, y, r, side="right"):
    """The a at which a ring of radius r about the input axis has its silhouette extreme on image row y."""
    def f(a):
        return extremes(view, a, r)[1 if side == "right" else 0][1] - y
    return brentq(f, -20, 120)


if __name__ == "__main__":
    # photo 06: left/right silhouette extremes (x, y) of the knurled lock ring and of the sleeve
    for name, L, R in (("lock ring (06)", (413, 362), (552, 345)), ("sleeve (06)", (416, 400), (553, 385))):
        x, sd, r = fit_ring("06", np.array(L, float), np.array(R, float))
        print(name, "a %.1f +- %.1f, d %.1f +- %.1f" % (x[0], sd[0], 2 * x[1], 2 * sd[1]), "res", np.round(r, 1))
        l8, r8, _ = extremes("08", x[0], x[1])            # predicted extremes in photo 08 at the same a, r
        print("   predicted in 08: left", np.round(l8, 1), "right", np.round(r8, 1))
    # ring heights: image rows of each edge on the turret's right silhouette (radius 27.3)
    for y, what in ((375, "sleeve bottom (base top)"), (330, "brass ring bottom"), (316, "brass top / lock ring bottom"),
                    (297, "lock ring top")):
        print("08", what, "a = %.1f" % a_at("08", y, 27.3))
    for y, what in ((440, "sleeve bottom (base top)"), (375, "brass ring bottom"), (360, "brass top / lock ring bottom"),
                    (345, "lock ring top")):
        print("06", what, "a = %.1f" % a_at("06", y, 27.3))
    # the lens cell's top (narrower): photo 08's right edge of the cell at x about 581, rows 280 and 290
    for y in (280, 290):
        for r in (20, 23):
            a = a_at("08", y, r)
            print("08 cell r", r, "y", y, "a = %.1f" % a, "x_right %.1f" % extremes("08", a, r)[1][0])
