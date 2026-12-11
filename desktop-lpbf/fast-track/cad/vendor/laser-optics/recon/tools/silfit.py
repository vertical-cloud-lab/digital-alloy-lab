"""Silhouettes of parametric solids through a calibrated camera (convex hull of the projected surface points, per
convex piece), IoU against a mask, and fits."""
import numpy as np, cv2
import cam as CM
def cyl_points(c, a, r, L, n_th=72, n_l=24):
    """Surface points of a cylinder: axis start c, unit direction a, radius r, length L."""
    a = np.asarray(a, float) / np.linalg.norm(a)
    t = np.cross(a, [0, 0, 1.0]); t = t if np.linalg.norm(t) > 1e-6 else np.cross(a, [0, 1.0, 0]); t /= np.linalg.norm(t)
    b = np.cross(a, t)
    th = np.linspace(0, 2 * np.pi, n_th, endpoint=False)
    ring = np.outer(np.cos(th), t) + np.outer(np.sin(th), b)
    s = np.linspace(0, L, n_l)
    return (np.asarray(c, float)[None, None, :] + s[:, None, None] * a[None, None, :] + r * ring[None, :, :]).reshape(-1, 3)
def sil_mask(cam, pieces, shape):
    """Union of the convex hulls of each piece's projected points."""
    m = np.zeros(shape, np.uint8)
    for P in pieces:
        uv, z = CM.project(cam["f"], cam["rvec"], cam["t"], P, cam["cx"], cam["cy"], cam.get("k1", 0.0))
        if (z <= 0).any():
            continue
        hull = cv2.convexHull(uv.astype(np.float32))
        cv2.fillPoly(m, [np.round(hull).astype(np.int32)], 1)
    return m.astype(bool)
def iou(a, b):
    i = np.logical_and(a, b).sum(); u = np.logical_or(a, b).sum()
    return i / u if u else 0.0
