"""Pinhole camera for a listing photo: f, principal point and pose (Rodrigues vector, translation) from known 3D points
and their image points, by least squares from an SQPnP start. Used by calibrate.py; project() is used everywhere.
P = (f, cx, cy, rx, ry, rz, tx, ty, tz); a 3D point in the head's frame maps to pixels through project(P, X)."""
import cv2
import numpy as np
from scipy.optimize import least_squares


def line(seg):
    return np.cross([seg[0], seg[1], 1.0], [seg[2], seg[3], 1.0])


def inter(a, b):
    """Intersection of two image segments' lines (x0, y0, x1, y1)."""
    v = np.cross(line(a), line(b))
    return v[:2] / v[2]


def project(P, X):
    f, cx, cy = P[:3]
    rv, t = P[3:6], P[6:9]
    R, _ = cv2.Rodrigues(np.asarray(rv, float))
    Xc = (R @ np.asarray(X, float).T).T + t
    return np.c_[f * Xc[:, 0] / Xc[:, 2] + cx, f * Xc[:, 1] / Xc[:, 2] + cy], Xc


def fit(X, x, f0, size, fix_pp=False, w=None):
    """Returns (P, per-point pixel error, 1-sigma of P from the Jacobian and the residual variance)."""
    X = np.asarray(X, float)
    x = np.asarray(x, float)
    K = np.array([[f0, 0, size[0] / 2], [0, f0, size[1] / 2], [0, 0, 1]])
    ok, rv, tv = cv2.solvePnP(X, x, K, None, flags=cv2.SOLVEPNP_SQPNP)
    p0 = np.r_[f0, size[0] / 2, size[1] / 2, rv.ravel(), tv.ravel()]
    w = np.ones(len(X)) if w is None else np.asarray(w, float)

    def res(p):
        q = p.copy()
        if fix_pp:
            q[1], q[2] = size[0] / 2, size[1] / 2
        u, _ = project(q, X)
        r = (u - x) * w[:, None]
        # weak prior: principal point near the image center (crops move it, so keep it loose: sigma 60 px)
        return np.r_[r.ravel(), (q[1] - size[0] / 2) / 60.0, (q[2] - size[1] / 2) / 60.0]
    sol = least_squares(res, p0, x_scale='jac')
    p = sol.x.copy()
    if fix_pp:
        p[1], p[2] = size[0] / 2, size[1] / 2
    u, Xc = project(p, X)
    err = np.linalg.norm(u - x, axis=1)
    J = sol.jac
    dof = max(1, 2 * len(X) - len(p))
    s2 = float(np.sum((u - x) ** 2) / dof)
    try:
        cov = np.linalg.inv(J.T @ J) * s2
        sd = np.sqrt(np.diag(cov))
    except np.linalg.LinAlgError:
        sd = np.full(len(p), np.nan)
    return p, err, sd
