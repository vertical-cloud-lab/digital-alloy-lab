"""Pinhole camera fits: f (px), rotation vector, translation; principal point fixed (image center unless given)."""
import numpy as np, cv2
from scipy.optimize import least_squares
def K_of(f, cx, cy):
    return np.array([[f, 0, cx], [0, f, cy], [0, 0, 1.0]])
def project(f, rvec, t, X, cx, cy, k1=0.0):
    R, _ = cv2.Rodrigues(np.asarray(rvec, float))
    Xc = (R @ np.asarray(X, float).T).T + t
    x = Xc[:, 0] / Xc[:, 2]; y = Xc[:, 1] / Xc[:, 2]
    r2 = x * x + y * y
    d = 1 + k1 * r2
    return np.stack([f * x * d + cx, f * y * d + cy], 1), Xc[:, 2]
def fit(X, u, size, f0=None, fix_f=None, cx=None, cy=None, k1=False):
    """X (n,3) model points, u (n,2) pixels. Returns dict(f, rvec, t, rms, res, cov)."""
    W, H = size
    cx = W / 2 if cx is None else cx; cy = H / 2 if cy is None else cy
    X = np.asarray(X, float); u = np.asarray(u, float)
    best = None
    for fg in ([fix_f] if fix_f else ([f0] if f0 else [0.6 * W, 0.9 * W, 1.3 * W, 2.0 * W, 3.0 * W])):
        K = K_of(fg, cx, cy)
        ok, rv, tv = cv2.solvePnP(X, u, K, None, flags=cv2.SOLVEPNP_SQPNP if len(X) >= 3 else cv2.SOLVEPNP_ITERATIVE)
        if not ok:
            continue
        p0 = np.r_[fg, rv.ravel(), tv.ravel(), 0.0]
        def res(p):
            ff = fix_f if fix_f else p[0]
            pr, z = project(ff, p[1:4], p[4:7], X, cx, cy, p[7] if k1 else 0.0)
            return (pr - u).ravel()
        r = least_squares(res, p0, x_scale="jac")
        rms = np.sqrt(np.mean(r.fun ** 2))
        if best is None or rms < best["rms"]:
            J = r.jac; dof = max(1, len(r.fun) - (7 if not fix_f else 6) - (1 if k1 else 0))
            s2 = np.sum(r.fun ** 2) / dof
            try:
                cov = np.linalg.pinv(J.T @ J) * s2
            except Exception:
                cov = None
            best = dict(f=float(fix_f or r.x[0]), rvec=r.x[1:4], t=r.x[4:7], k1=float(r.x[7]) if k1 else 0.0,
                        rms=float(rms), res=r.fun.reshape(-1, 2), cov=cov, cx=cx, cy=cy)
    return best
def ray(cam, uv):
    """Unit ray direction in the model frame and the camera center, for pixel uv."""
    R, _ = cv2.Rodrigues(np.asarray(cam["rvec"], float))
    d_c = np.array([(uv[0] - cam["cx"]) / cam["f"], (uv[1] - cam["cy"]) / cam["f"], 1.0])
    C = -R.T @ cam["t"]
    d = R.T @ d_c
    return C, d / np.linalg.norm(d)
def hit_plane(cam, uv, n, d0):
    """Intersect the ray through pixel uv with the plane n.X = d0 (model frame)."""
    C, d = ray(cam, uv)
    s = (d0 - n @ C) / (n @ d)
    return C + s * d, s
