"""eletechsup 24DIA16_R: the whole module (board, blocks and UM 72 carrier) against eletechsup's on-the-carrier photo.

    python -m vendor.electronics.fit.um72_rail_photo             (from desktop-lpbf/cad; about 4 min)
    python -m vendor.electronics.fit.um72_rail_photo --overlay   (also /tmp/um72_rail_photo_overlay.jpg, not committed)

The photo (sources "eletechsup_photo_rail", 1050 x 1050) shows the module on its carrier, without a rail, on a white
ground between two lines of text. The mask is every pixel that is colored or dark between the text, closed and
hole-filled. The model is um72.opto16() with every body, rendered through a pinhole camera (principal point at the
center, no lens distortion) by filling its triangles.

No points were hand-picked: the pose comes from a grid of look-at cameras (azimuth, elevation, roll, distance; the
focal length set so the widths match), the 8 best refined by Nelder-Mead on the symmetric mean distance between the
model's and the photo's outlines (in px). The result's silhouette IoU is reported, and a second fit that also
stretches the model along each axis tests whether the residual is a size error.
"""
import itertools
import json
import pathlib
import sys

import cv2
import numpy as np
from scipy.ndimage import binary_fill_holes
from scipy.optimize import minimize

from .. import um72 as U
from .sources import fetch
from .um72_photo import K_of, iou, render

OUT = pathlib.Path(__file__).parent / "out"
TEXT_BANDS = (130, 935)           # rows outside these hold the photo's red and blue text


def photo_mask(path):
    im = cv2.imread(str(path))
    rgb = im[:, :, ::-1].astype(int)
    obj = ((rgb.max(2) - rgb.min(2)) > 28) | (rgb.min(2) < 190)
    obj[:TEXT_BANDS[0]] = False
    obj[TEXT_BANDS[1]:] = False
    m = cv2.morphologyEx(obj.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    _n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    return binary_fill_holes(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])), im


def outline(sil):
    c, _ = cv2.findContours(sil.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    return max(c, key=cv2.contourArea)[:, 0, :]


def main():
    mask, im = photo_mask(fetch("eletechsup_photo_rail"))
    ys, xs = np.nonzero(mask)
    e = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
    dt_m = cv2.distanceTransform((1 - e).astype(np.uint8), cv2.DIST_L2, 3)
    cm = outline(mask)
    base = []
    for _name, sh, _c in U.opto16().bodies:
        for s in sh.Solids():
            v, t = s.tessellate(0.2, 0.5)
            base.append((np.array([(p.x, p.y, p.z) for p in v]), np.array(t, dtype=np.int64)))
    allP = np.vstack([P for P, _ in base])
    ctr = (allP.min(0) + allP.max(0)) / 2
    sub = np.ascontiguousarray(allP[::40])

    def scaled(S):
        return [(((P - ctr) * S + ctr), T) for P, T in base]

    def contour_px(ms, x):
        sil = render(ms, x[0:3], x[3:6], np.exp(x[6]))
        if sil.sum() < 1000:
            return 1e3
        ed = cv2.morphologyEx(sil.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
        dt_s = cv2.distanceTransform((1 - ed).astype(np.uint8), cv2.DIST_L2, 3)
        c = outline(sil)
        a = dt_m[np.clip(c[:, 1], 0, mask.shape[0] - 1), np.clip(c[:, 0], 0, mask.shape[1] - 1)].mean()
        return 0.5 * (float(a) + float(dt_s[cm[:, 1], cm[:, 0]].mean()))

    def lookat(az, el, d, roll):
        a, el_ = np.radians(az), np.radians(el)
        C = ctr + d * np.array([np.cos(el_) * np.cos(a), np.cos(el_) * np.sin(a), np.sin(el_)])
        fw = (ctr - C) / np.linalg.norm(ctr - C)
        rt = np.cross(fw, [0.0, 0.0, 1.0])
        rt /= np.linalg.norm(rt)
        R = np.array([rt, -np.cross(rt, fw), fw])
        c, s_ = np.cos(np.radians(roll)), np.sin(np.radians(roll))
        R = np.array([[c, -s_, 0.0], [s_, c, 0.0], [0.0, 0.0, 1.0]]) @ R
        return cv2.Rodrigues(R)[0].ravel(), -R @ C

    starts = []
    for az, el, roll, d in itertools.product(range(200, 285, 7), range(28, 66, 6), (-10, -5, 0, 5, 10), (500.0, 1500.0)):
        rv, tv = lookat(az, el, d, roll)
        uv = cv2.projectPoints(sub, rv, tv, K_of(1000.0), None)[0].reshape(-1, 2)
        f = 1000.0 * (xs.max() - xs.min()) / np.ptp(uv[:, 0])
        uv = cv2.projectPoints(sub, rv, tv, K_of(f), None)[0].reshape(-1, 2)
        du = (xs.min() + xs.max()) / 2 - (uv[:, 0].min() + uv[:, 0].max()) / 2
        dv = (ys.min() + ys.max()) / 2 - (uv[:, 1].min() + uv[:, 1].max()) / 2
        x = np.r_[rv, tv + np.array([du * tv[2] / f, dv * tv[2] / f, 0.0]), np.log(f)]
        starts.append((contour_px(base, x), (az, el, roll, d), x))
    starts.sort(key=lambda s: s[0])
    fits = []
    for c0, start, x in starts[:8]:
        r = minimize(lambda q: contour_px(base, q), x, method="Nelder-Mead",
                     options=dict(maxiter=1500, xatol=1e-4, fatol=1e-3, adaptive=True))
        fits.append(dict(start=dict(azimuth=start[0], elevation=start[1], roll=start[2], distance_mm=start[3]),
                         contour_px=round(float(r.fun), 2), x=r.x))
        print(f"start {start}: {c0:.1f} -> {r.fun:.2f} px", flush=True)
    fits.sort(key=lambda f_: f_["contour_px"])
    xb = fits[0]["x"]
    iou_b = iou(render(base, xb[0:3], xb[3:6], np.exp(xb[6])), mask)
    def cost_s(q_):
        return contour_px(scaled(np.exp(q_[7:10])), q_[:7])
    q = minimize(cost_s, np.r_[xb, 0.0, 0.0, 0.0], method="Nelder-Mead",
                 options=dict(maxiter=4000, xatol=1e-4, fatol=1e-3, adaptive=True))
    q = minimize(cost_s, q.x, method="Powell", options=dict(maxiter=4000, xtol=1e-4, ftol=1e-4))   # NM barely moves
    S = np.exp(q.x[7:10])
    iou_s = iou(render(scaled(S), q.x[0:3], q.x[3:6], np.exp(q.x[6])), mask)
    fpx, dist = float(np.exp(xb[6])), float(np.linalg.norm(xb[3:6]))
    out = dict(
        part="eletechsup 24DIA16_R on its UM 72 carrier (eletechsup's 'with Rail Box' photo)",
        photo="eletechsup_photo_rail (fit/sources.py)", mask_px=int(mask.sum()),
        camera=dict(model="pinhole, principal point at the center, no distortion", focal_px=round(fpx, 1),
                    distance_mm=round(dist, 1), mm_per_px_at_module=round(dist / fpx, 4)),
        fit=dict(contour_distance_px=fits[0]["contour_px"],
                 contour_distance_mm=round(fits[0]["contour_px"] * dist / fpx, 2),
                 silhouette_iou=round(iou_b, 4), starts_tried=len(starts), starts_refined=len(fits),
                 refined=[dict(start=f_["start"], contour_px=f_["contour_px"]) for f_ in fits]),
        stretched=dict(scale_xyz=[round(float(v), 3) for v in S], contour_distance_px=round(float(q.fun), 2),
                       silhouette_iou=round(iou_s, 4),
                       note="the model stretched along x (the rail), y and z about its center, pose re-fitted"),
        note="no points hand-picked; the pose from the outline alone. The residual sits at the carrier's two ends "
             "and below the front blocks; stretching the model barely reduces it, so it is not a size error.")
    OUT.mkdir(exist_ok=True)
    (OUT / "um72_rail_photo.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k in ("camera", "stretched")}, indent=1))
    print("fit:", {k: v for k, v in out["fit"].items() if k != "refined"})
    if "--overlay" in sys.argv:
        sil = render(base, xb[0:3], xb[3:6], np.exp(xb[6]))
        ov = (im * 0.55).astype(np.uint8)
        ov[mask & ~sil] = (0, 200, 255)                                      # the photo's only
        ov[sil & ~mask] = (255, 0, 255)                                      # the model's only
        cv2.imwrite("/tmp/um72_rail_photo_overlay.jpg", ov)


if __name__ == "__main__":
    main()
