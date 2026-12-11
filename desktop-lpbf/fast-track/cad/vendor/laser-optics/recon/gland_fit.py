"""Fit Lapp SKINTOP BS-M outlines (catalog p. 719: SW, C, D per size; the profile's proportions from the catalog's
drawing) to the gland's SAM 2 mask in the L1 strip photo (qrAAAeSwI8hq7o64), on the strip pose of strip_pose2.py.
Free: the gland's base center on the strip (y_g, z_g; local frame of strip_pose2: origin at the DE-9's center) and its
axis (yaw, pitch off the panel normal). Per size: the best IoU. Then a free scale s on the M16 outline."""
import pathlib
import sys, json, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))
import cam as CM
from silfit import iou
from scipy.optimize import minimize
cam = json.load(open("/tmp/recon/work/strip_cam2.json")); cam["rvec"] = np.array(cam["rvec"]); cam["t"] = np.array(cam["t"])
M = np.load("/tmp/recon/masks_strip_gland.npy")
x0, y0, x1, y1 = 640, 140, 980, 320
Mc = M[y0:y1, x0:x1]
SIZES = {"M12": (12.0, 15.0, 64.0, 8.0), "M16": (16.0, 19.0, 86.0, 8.0), "M20": (20.0, 25.0, 101.0, 8.0),
         "M25": (25.0, 30.0, 125.0, 9.0)}
def profile(M_, SW, C, D):
    """(length, r0, r1) segments from the panel face outward; drawing proportions (fractions of C; radii of the
    hex's mean silhouette 1.077 SW / 2)."""
    rf = 1.077 * SW / 2
    return [(0.049 * C, rf, rf), (0.067 * C, 0.85 * rf, 0.85 * rf), (0.144 * C, 0.98 * rf, 0.98 * rf),
            (0.553 * C, 0.85 * rf, 0.70 * rf), (0.096 * C, 0.65 * rf, 0.65 * rf)]
def frustum_pts(c, a, r0, r1, L, n_th=48, n_l=6):
    a = a / np.linalg.norm(a)
    t = np.cross(a, [0, 0, 1.0]); t /= np.linalg.norm(t); b = np.cross(a, t)
    th = np.linspace(0, 2 * np.pi, n_th, endpoint=False); ring = np.outer(np.cos(th), t) + np.outer(np.sin(th), b)
    s = np.linspace(0, 1, n_l)
    return (c[None, None, :] + (s * L)[:, None, None] * a[None, None, :]
            + (r0 + (r1 - r0) * s)[:, None, None] * ring[None, :, :]).reshape(-1, 3)
def sil(prof, yg, zg, yaw, pitch):
    a = np.array([np.cos(pitch) * np.cos(yaw), np.cos(pitch) * np.sin(yaw), np.sin(pitch)])
    c = np.array([0.0, yg, zg]); m = np.zeros((y1 - y0, x1 - x0), np.uint8)
    for L, r0, r1 in prof:
        P = frustum_pts(c, a, r0, r1, L)
        uv, z = CM.project(cam["f"], cam["rvec"], cam["t"], P, cam["cx"], cam["cy"])
        hull = cv2.convexHull((uv - [x0, y0]).astype(np.float32))
        cv2.fillPoly(m, [np.round(hull).astype(np.int32)], 1)
        c = c + L * a
    return m.astype(bool)
def fit(prof, p0=(0.0, 98.0, 0.0, 0.0)):
    obj = lambda p: 1 - iou(sil(prof, p[0], p[1], np.radians(p[2]), np.radians(p[3])), Mc)
    best = None
    for dy in (-6, 0, 6):
        for dzg in (-6, 0, 6):
            r = minimize(obj, np.r_[p0[0] + dy, p0[1] + dzg, 0.0, 0.0], method="Powell",
                         options=dict(xtol=0.05, ftol=1e-5, maxfev=3000))
            if best is None or r.fun < best.fun: best = r
    return best

def main():
    out = {}
    for k, (M_, SW, C, D) in SIZES.items():
        r = fit(profile(M_, SW, C, D))
        out[k] = dict(iou=round(1 - r.fun, 4), y_g=round(r.x[0], 1), z_g=round(r.x[1], 1), yaw=round(r.x[2], 1), pitch=round(r.x[3], 1))
        print(k, out[k], flush=True)
    # free scale on the M16 outline (all lengths and radii x s)
    def obj_s(p):
        M_, SW, C, D = SIZES["M16"]
        prof = [(L * p[4], r0 * p[4], r1 * p[4]) for L, r0, r1 in profile(M_, SW, C, D)]
        return 1 - iou(sil(prof, p[0], p[1], np.radians(p[2]), np.radians(p[3])), Mc)
    b = out["M16"]
    r = minimize(obj_s, np.r_[b["y_g"], b["z_g"], b["yaw"], b["pitch"], 1.0], method="Powell", options=dict(xtol=0.02, ftol=1e-6, maxfev=6000))
    out["free_scale_on_M16"] = dict(iou=round(1 - r.fun, 4), s=round(r.x[4], 3), y_g=round(r.x[0], 1), z_g=round(r.x[1], 1),
                                    yaw=round(r.x[2], 1), pitch=round(r.x[3], 1))
    print("free scale", out["free_scale_on_M16"])
    # separate radial and axial scales (radius x sr, lengths x sl)
    def obj_2(p):
        M_, SW, C, D = SIZES["M16"]
        prof = [(L * p[5], r0 * p[4], r1 * p[4]) for L, r0, r1 in profile(M_, SW, C, D)]
        return 1 - iou(sil(prof, p[0], p[1], np.radians(p[2]), np.radians(p[3])), Mc)
    r2 = minimize(obj_2, np.r_[r.x, r.x[4]], method="Powell", options=dict(xtol=0.02, ftol=1e-6, maxfev=8000))
    out["radial_axial_on_M16"] = dict(iou=round(1 - r2.fun, 4), s_radial=round(r2.x[4], 3), s_axial=round(r2.x[5], 3),
                                      y_g=round(r2.x[0], 1), z_g=round(r2.x[1], 1), yaw=round(r2.x[2], 1), pitch=round(r2.x[3], 1))
    print("radial/axial", out["radial_axial_on_M16"])
    json.dump(out, open("/tmp/recon/work/gland_fit.json", "w"), indent=1)


if __name__ == "__main__":
    main()
