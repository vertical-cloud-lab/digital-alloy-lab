"""Silhouette fit of justrite_35306() (with one capped size-300 cylinder in its left slot) to the 35306 photo in Justrite's
gas-cylinder brochure, p. 15 (#363, child 3): how well the stand's members, scaled from that photo (grade C), match it.

    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/fetch_vendor.py --only argon/justrite   # the brochure
    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_fit_35306.py                         # -> out/fit_35306.json

The photo is taken out of the brochure into /tmp (never committed). A pinhole camera is fitted to its silhouette
(not-white pixels; the frame is open, so no holes are filled) as in gv_fit_25gx.py. Six corners marked by eye (+-2 px)
are then compared with our model's, and the panel's three visible corners are cast back onto the panel's plane, which
measures the panel in the photo.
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

BROCHURE = pathlib.Path(os.environ.get("GV_VENDOR_DIR", "/tmp/gv-vendor")) / "argon/justrite/Justrite_Gas_Cylinder_Brochure.pdf"
YO, D, H, PX = P.JR["W"] / 2, P.JR["D"], P.JR["H"], P.JR["up"] + P.JR["t"]       # PX: the panel's front face
MARKS = {   # model point (the stand's frame) -> photo pixel (385 x 833, by eye)
    "panel, top left": ((PX, -YO, H), (107.3, 16.7)),
    "panel, top right": ((PX, YO, H), (362.7, 5.0)),
    "panel, bottom left": ((PX, -YO, H - P.JR["panel_h"]), (108.3, 165.7)),
    "base, front left": ((D, -YO, 1.5), (65.0, 770.0)),
    "base, front right": ((D, YO, 1.5), (298.3, 822.7)),
    "base, back right": ((0.0, YO, 1.5), (365.0, 795.0)),
}


def photo():
    """The 35306 photo: page 15's image at the bottom left (above the label '35306')."""
    import fitz
    out = pathlib.Path("/tmp/gv-fit/jr_35306.jpeg")
    if not out.exists():
        doc = fitz.open(str(BROCHURE))
        pg = next(p for p in doc if "35306" in p.get_text() and "Process Stations" in p.get_text())
        im = min((i for i in pg.get_images(full=True) if pg.get_image_bbox(i).y0 > 300),
                 key=lambda i: pg.get_image_bbox(i).x0)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(doc.extract_image(im[0])["image"])
    return cv2.imread(str(out)), out


def main():
    img, path = photo()
    H0, W0 = img.shape[:2]
    mask = cv2.morphologyEx((img.min(axis=2) < 236).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    st = P.justrite_35306()
    cy = P.cylinder_300(cap=True).placed((P.JR["up"] + P.JR["br_d"] + 117.475, -127.0, P.JR["t"]))
    TR = []
    for g in (st, cy):
        for body in g.bodies.values():
            vs, ts = body.tessellate(1.0, 0.3)
            V = np.array([(v.x, v.y, v.z) for v in vs])
            TR.append(V[np.array(ts)])
    TR = np.concatenate(TR)
    F.R0 = np.array([[0, 1, 0], [0, 0, -1], [-1, 0, 0]], float)    # camera right = +y, down = -z, forward = -x
    F.CEN = np.array([130.0, 0.0, 900.0])

    def loss(p):
        m = F.render(TR, p, 1.0, W0, H0)
        return 1.0 if m is None else 1.0 - F.iou(m, mask)

    starts = []
    for yaw in (-50, -35, -20, 0, 20):
        for pitch in (-10, 0, 10, 20):
            for f in (1000.0, 2000.0, 4000.0):
                p0 = np.r_[math.radians(pitch), math.radians(yaw), 0.0, 0.0, 0.0, f * 1900.0 / 790.0, math.log(f)]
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
    # the panel's corners cast back onto its plane (x = PX); +-2 px of marking moves each about 6 mm
    R = F.rod(p[:3]) @ F.R0
    tp = -R @ F.CEN + p[3:6]
    C = -R.T @ tp

    def on_panel(uv):
        d = R.T @ np.array([(uv[0] - W0 / 2) / f, (uv[1] - H0 / 2) / f, 1.0])
        return C + (PX - C[0]) / d[0] * d

    tl, tr, bl = (on_panel(MARKS[k][1]) for k in ("panel, top left", "panel, top right", "panel, bottom left"))
    out = dict(photo=f"{BROCHURE.name}, p. 15, the 35306 ({W0} x {H0} px)", silhouette_iou=round(F.iou(mf, mask), 3),
               focal_px=round(f, 1), camera_in_stand_frame_mm=[round(float(v)) for v in C], marks=marks,
               reprojection_rms_px=round(float(np.sqrt(np.mean([m["error_px"] ** 2 for m in marks.values()]))), 1),
               panel_in_photo_mm=dict(width=round(float(tr[1] - tl[1]), 1), top=round(float((tl[2] + tr[2]) / 2), 1),
                                      height=round(float((tl[2] - bl[2])), 1), plus_minus=10.0),
               panel_drawn_mm=dict(width=P.JR["W"], top=H, height=P.JR["panel_h"]))
    ov = img.copy()
    for m_, col in ((mask, (0, 160, 0)), (mf, (0, 0, 255))):
        cnt, _ = cv2.findContours(m_, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(ov, cnt, -1, col, 1)
    cv2.imwrite(str(path.with_name("fit_35306_overlay.png")), ov)            # in /tmp: not committed
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "fit_35306.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
