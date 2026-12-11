"""Silhouette fit of harris_header_2(left=True) (pipe, outlet union, valves, handwheels; no bracket) to the header photo
in Harris's Gas Distribution Systems catalog, p. 22 (#363, child 3). The valves were scaled from this photo, so the fit
checks the drawing against its own source (how well the drawn shapes follow it), not against new evidence.

    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/fetch_vendor.py --only argon/harris    # the catalog
    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_fit_header.py                      # -> out/fit_header.json

The photo is a three-valve header seen from the front with its outlet union on the left, like the left-hand 9103310;
only its left 604 px (the outlet, two valves and the pipe to where ours ends) are compared. A pinhole camera is fitted
to the silhouette as in gv_fit_25gx.py, then six points marked by eye (+-2 px) are compared with our model's.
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
import gv_fit_25gx as F  # noqa: E402
import gv_parts as P  # noqa: E402

CATALOG = pathlib.Path(os.environ.get("GV_VENDOR_DIR", "/tmp/gv-vendor")) / "argon/harris/lincoln_39505c61.pdf"
CROP = 604                                                          # px: the photo's left part, to our pipe's end
MARKS = {   # model point (the header's frame) -> photo pixel (1008 x 423, by eye)
    "valve 1, CGA 580 inlet": ((0.0, -40.0, 66.0), (170.0, 198.3)),
    "valve 2, CGA 580 inlet": ((254.0, -40.0, 66.0), (530.0, 199.0)),
    "valve 1, handwheel top": ((0.0, 0.0, 124.0), (170.7, 115.0)),
    "valve 2, handwheel top": ((254.0, 0.0, 124.0), (530.0, 116.0)),
    "outlet union nut, center": ((-63.0, 0.0, 0.0), (60.0, 290.0)),
    "pipe axis at valve 2": ((254.0, 0.0, 0.0), (530.0, 289.0)),
}


def photo():
    """Page 22's photo: the page that lists 9103310."""
    import fitz
    out = pathlib.Path("/tmp/gv-fit/harris_header_p22.jpeg")
    if not out.exists():
        doc = fitz.open(str(CATALOG))
        pg = next(p for p in doc if "9103310" in p.get_text())
        im = max(pg.get_images(full=True), key=lambda i: doc.extract_image(i[0])["width"])
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(doc.extract_image(im[0])["image"])
    return cv2.imread(str(out)), out


def main():
    full, path = photo()
    img = full[:, :CROP].copy()
    H0, W0 = img.shape[:2]
    mask = F.silhouette(img, 5)
    g = P.harris_header_2(left=True)
    TR = []
    for k, body in g.bodies.items():
        if k in ("wall_bracket", "u_bolt"):
            continue
        vs, ts = body.tessellate(0.3, 0.3)
        V = np.array([(v.x, v.y, v.z) for v in vs])
        TR.append(V[np.array(ts)])
    TR = np.concatenate(TR)
    F.R0 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)    # camera right = +x, down = -z, forward = +y
    F.CEN = np.array([127.0, 0.0, 40.0])

    def loss(p):
        m = F.render(TR, p, 1.0, W0, H0)
        return 1.0 if m is None else 1.0 - F.iou(m, mask)

    starts = []
    for yaw in (-10, 0, 10):
        for pitch in (-10, 0, 10, 20):
            for f in (2000.0, 5000.0, 15000.0):
                p0 = np.r_[math.radians(pitch), math.radians(yaw), 0.0, 0.0, 0.0, f * 400.0 / 560.0, math.log(f)]
                starts.append((loss(p0), p0))
    starts.sort(key=lambda s: s[0])
    fits = []
    for _, p0 in starts[:6]:
        r = minimize(loss, p0, method="Powell", options=dict(maxiter=6000, xtol=1e-4, ftol=1e-5))
        r = minimize(loss, r.x, method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-5, fatol=1e-6))
        fits.append((r.fun, r.x))
    fits.sort(key=lambda s: s[0])
    p = fits[0][1]
    f = math.exp(p[6])
    mf = F.render(TR, p, 1.0, W0, H0)
    marks = {}
    for k, (X, uv) in MARKS.items():
        q, z = F.project(np.array([X], float), p, 1.0, W0, H0)
        e = float(np.hypot(*(q[0] - np.array(uv))))
        marks[k] = dict(photo_px=list(uv), model_px=[round(float(v), 1) for v in q[0]], error_px=round(e, 1),
                        error_mm=round(e * float(z[0]) / f, 1))
    out = dict(photo=f"{CATALOG.name}, p. 22, the header photo's left {CROP} px of {full.shape[1]} x {H0}",
               silhouette_iou=round(F.iou(mf, mask), 3), focal_px=round(f, 1),
               camera_to_model_center_mm=round(float(np.linalg.norm(p[3:6])), 1), marks=marks,
               reprojection_rms_px=round(float(np.sqrt(np.mean([m["error_px"] ** 2 for m in marks.values()]))), 1))
    ov = img.copy()
    for m_, col in ((mask, (0, 160, 0)), (mf, (0, 0, 255))):
        cnt, _ = cv2.findContours(m_, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(ov, cnt, -1, col, 1)
    cv2.imwrite(str(path.with_name("fit_header_overlay.png")), ov)        # in /tmp: not committed
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "fit_header.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
