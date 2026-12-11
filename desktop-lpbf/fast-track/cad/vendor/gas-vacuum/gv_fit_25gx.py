"""Silhouette fit of harris_25gx() to Airgas's HCL3000540 product photo (#363, child 3): how well the grade-C 25GX matches
the one public photo of it, and where it doesn't.

    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/fetch_vendor.py --only argon     # the photo, into /tmp/gv-vendor
    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_fit_25gx.py                   # -> out/fit_25gx.json

A pinhole camera (focal length, rotation, translation; principal point at the photo's center, no distortion) is fitted
to the photo's silhouette (not-white pixels, holes filled) by maximizing the IoU with our model's projected triangles,
from 45 starts (Powell, then Nelder-Mead) at half size, leaving the outlet out (its angle is measured with this camera;
the IoU reported is the whole model's). Then five points marked by eye on the photo (+-6 px) are
compared with our model's: the two gauge hubs, the knob's center, and the outlet's base and tip. The outlet is too
small in the silhouette to place it (a fit that frees its angle hides it behind the body), so its angle is measured
instead: the photo's outlet axis (base to tip) against ours projected by the fitted camera, for angles about the body's
axis from 40 to 100 deg off straight down (no tilt toward the knob, which one view can't see). The photo stays in /tmp:
it is a reseller's image and is never committed; an overlay of both outlines is written beside it for a person to look
at.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import sys

import cv2
import numpy as np
from scipy.optimize import minimize

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gv_parts as P  # noqa: E402

PHOTO = pathlib.Path(os.environ.get("GV_VENDOR_DIR", "/tmp/gv-vendor")) / "argon/harris-photo/airgas_HCL3000540_1200.jpg"
BX = -95.0                                     # harris_25gx's body axis (x)


def out_at(r, deg=None):
    """A point on harris_25gx's outlet axis, r from the body's axis, the outlet deg off straight down toward -x."""
    t = math.radians(P.OUTLET_25GX_DEG if deg is None else deg)
    return (BX - math.sin(t) * r, 0.0, -math.cos(t) * r)


OUT_BASE, OUT_TIP = (467, 970), (347, 1042)    # the outlet's hex on the body and its thread's end, on the photo
MARKS = {                                      # model point (mm, the part's frame) -> photo pixel (1200 x 1136, by eye)
    "left gauge hub": ((BX - 33.0, -18.0, 72.0), (286, 356)),
    "right gauge hub": ((BX + 33.0, -18.0, 72.0), (848, 248)),
    "knob center": ((BX, -100.0, 0.0), (964, 876)),
    "outlet base": (out_at(30.5), OUT_BASE),
    "outlet tip": (out_at(48.5), OUT_TIP),
}
R0 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)    # camera right = +x, down = -z, forward = +y (front view)
CEN = np.array([BX, -30.0, 30.0])


def silhouette(img, close):
    nw = cv2.morphologyEx((img.min(axis=2) < 236).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((close, close), np.uint8))
    hh, ww = nw.shape
    inv = (1 - nw).astype(np.uint8)
    for y_, x_ in ([(0, x) for x in range(ww)] + [(hh - 1, x) for x in range(ww)] + [(y, 0) for y in range(hh)]
                   + [(y, ww - 1) for y in range(hh)]):
        if inv[y_, x_] == 1:                   # the background, from every border pixel (the photo is cropped tight)
            cv2.floodFill(inv, np.zeros((hh + 2, ww + 2), np.uint8), (x_, y_), 2)
    return (inv != 2).astype(np.uint8)


def rod(wv):
    th = float(np.linalg.norm(wv))
    if th < 1e-12:
        return np.eye(3)
    k = wv / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K


def project(X, p, scale, W0, H0):
    R = rod(p[:3]) @ R0
    f = math.exp(p[6])
    Xc = X @ R.T + (-R @ CEN + p[3:6])
    z = Xc[..., 2]
    return np.stack([f * scale * Xc[..., 0] / z + W0 * scale / 2, f * scale * Xc[..., 1] / z + H0 * scale / 2], -1), z


def render(TR, p, scale, W0, H0):
    uv, z = project(TR, p, scale, W0, H0)
    if (z <= 1).any():
        return None
    m = np.zeros((int(H0 * scale), int(W0 * scale)), np.uint8)
    q = np.round(uv * 16).astype(np.int64)
    for t in q[(np.abs(q) < 2 ** 28).all(axis=(1, 2))].astype(np.int32):
        cv2.fillConvexPoly(m, t, 1, lineType=cv2.LINE_8, shift=4)   # one by one: fillPoly would XOR overlaps
    return m


def iou(a, b):
    return float((a & b).sum() / max((a | b).sum(), 1))


def main():
    img = cv2.imread(str(PHOTO))
    if img is None:
        sys.exit(f"{PHOTO} not found: run fetch_vendor.py first")
    H0, W0 = img.shape[:2]
    S = 0.5
    small = cv2.resize(img, (int(W0 * S), int(H0 * S)), interpolation=cv2.INTER_AREA)
    m_small, m_full = silhouette(small, 7), silhouette(img, 13)
    g = P.harris_25gx()
    TRS = {}
    for name, body in g.bodies.items():
        vs, ts = body.tessellate(0.4, 0.3)
        V = np.array([(v.x, v.y, v.z) for v in vs])
        TRS[name] = V[np.array(ts)]
    TR = np.concatenate(list(TRS.values()))
    TRC = np.concatenate([t for name, t in TRS.items() if name != "outlet"])   # the camera's fit leaves the outlet out

    def loss(p):
        m = render(TRC, p, S, W0, H0)
        return 1.0 if m is None else 1.0 - iou(m, m_small)

    starts = []
    for yaw in (-45, -30, -15, 0, 15):
        for pitch in (0, 15, 30):
            for f in (1500.0, 3000.0, 6000.0):
                p0 = np.r_[math.radians(pitch), math.radians(yaw), 0.0, 0.0, 0.0, f * 230.0 / 1100.0, math.log(f)]
                starts.append((loss(p0), p0))
    starts.sort(key=lambda s: s[0])
    fits = []
    for _, p0 in starts[:6]:
        r = minimize(loss, p0, method="Powell", options=dict(maxiter=6000, xtol=1e-4, ftol=1e-5))
        r = minimize(loss, r.x, method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-5, fatol=1e-6))
        fits.append((r.fun, r.x))
    fits.sort(key=lambda s: s[0])
    p = fits[0][1]
    mf = render(TR, p, 1.0, W0, H0)
    marks = {}
    for k, (X, uv) in MARKS.items():
        q, z = project(np.array([X], float), p, 1.0, W0, H0)
        e = float(np.hypot(*(q[0] - np.array(uv, float))))
        marks[k] = dict(photo_px=list(uv), model_px=[round(float(v), 1) for v in q[0]], error_px=round(e, 1),
                        error_mm_at_its_depth=round(e * float(z[0]) / math.exp(p[6]), 1))
    ph = np.array(OUT_TIP, float) - np.array(OUT_BASE, float)

    def axis_err(deg):                         # degrees between the photo's outlet axis and ours, projected
        q, _ = project(np.array([out_at(30.5, deg), out_at(48.5, deg)]), p, 1.0, W0, H0)
        v = q[1] - q[0]
        return math.degrees(math.acos(float(np.clip(v @ ph / np.linalg.norm(v) / np.linalg.norm(ph), -1.0, 1.0))))
    degs = np.arange(40.0, 100.01, 0.5)
    errs = np.array([axis_err(x) for x in degs])
    k = int(np.argmin(errs))
    out = dict(photo=PHOTO.name, photo_px=[W0, H0], silhouette_iou=round(iou(mf, m_full), 3),
               focal_px=round(math.exp(p[6]), 1), camera_to_model_center_mm=round(float(np.linalg.norm(p[3:6])), 1),
               starts_within_0_01_of_best=int(sum(f_ <= fits[0][0] + 0.01 for f_, _ in fits)), marks=marks,
               outlet_angle_deg=dict(drawn=P.OUTLET_25GX_DEG, photo_axis=float(degs[k]),
                                     within_3deg_of_the_photo_axis=[float(degs[errs <= errs[k] + 3.0].min()),
                                                                   float(degs[errs <= errs[k] + 3.0].max())],
                                     axis_error_at_drawn_deg=round(axis_err(P.OUTLET_25GX_DEG), 1)))
    ov = img.copy()
    for m_, col, wd in ((m_full, (0, 160, 0), 2), (mf, (0, 0, 255), 3)):
        cnt, _ = cv2.findContours(m_, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(ov, cnt, -1, col, wd)
    cv2.imwrite(str(PHOTO.with_name("fit_25gx_overlay.png")), ov)          # beside the photo, in /tmp: not committed
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "fit_25gx.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
