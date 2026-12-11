"""eletechsup 24DIA16_R: the bare board's pose in eletechsup's photo by silhouette, and where the lone 8-way sits.

    python -m vendor.electronics.fit.um72_photo      (from desktop-lpbf/cad; fetches the photo per fit/sources.py)

The photo (sources "eletechsup_photo_board", 1050 x 1050) shows the board without its carrier on a white ground,
so its silhouette is the board, the three blocks and the tall parts. The mask is every pixel that is colored or
dark, between the photo's two lines of text, closed and hole-filled. The model is um72.opto16() without the carrier,
rendered through a pinhole camera (principal point at the center, no distortion) by filling its triangles.

1. A first pose from four hand-picked points (three board corners and one block corner, ~ +-5 px), by solvePnP.
2. The pose and focal length refined to the best silhouette IoU (Nelder-Mead, then Powell; 7 parameters).
3. The +y edge's 8-way moved along its edge by dx (its header and plug together), the pose re-fitted at each dx, and
   the IoU recorded. Only the block's high-x end stands clear of the board in this view, so the silhouette bounds dx
   loosely (the range whose IoU lies within 0.002 of the best).
4. Under the drawn place's pose, the block's two ends picked in the photo and back-projected on to the plug's top
   edge lines: each end's x against the drawn one, the ray's miss distance from the line (the pose's consistency
   there), and the change per 3 px of picking error.
5. The reprojection error of the hand-picked points under that pose (a check on the pose, not a fit term).

Writes fit/out/um72_photo.json; with --overlay, /tmp/um72_photo_overlay.jpg (not committed: a third-party photo).
"""
import json
import pathlib
import sys

import cv2
import numpy as np
from scipy.ndimage import binary_fill_holes
from scipy.optimize import minimize

from .. import um72 as U
from .sources import fetch

OUT = pathlib.Path(__file__).parent / "out"
W = H = 1050
TEXT_BANDS = (125, 930)           # rows outside these hold the photo's two lines of red text
# hand-picked (model point, pixel), ~ +-5 px: the board's three visible corners (its top face) and the +y 8-way
# plug's top outer corner at its high-x (DIP switch) end
PICKS = [((69.25, 35.8, 34.6), (83.0, 560.0), "board corner, high x, +y (left in the photo)"),
         ((1.25, 35.8, 34.6), (704.0, 883.0), "board corner, low x, +y (front)"),
         ((1.25, -35.8, 34.6), (951.0, 459.0), "board corner, low x, -y (right)"),
         ((65.63, 40.9, 55.1), (38.0, 442.0), "+y 8-way plug, top outer corner, high-x end")]
# the +y 8-way's two ends, each picked (~ +-2 px) on an edge line of the plug's top: (pixel, (y, z) of the line,
# the drawn x, what). Back-projected through the fitted pose on to that line, each gives the end's x.
ENDS = [((38.0, 442.0), (40.9, 55.1), 65.63, "high-x end (DIP switch's), top outer corner"),
        ((511.7, 520.0), (25.8, 55.1), 25.19, "low-x end, top inner corner")]


def photo_mask(path):
    im = cv2.imread(str(path))
    rgb = im[:, :, ::-1].astype(int)
    mx, mn = rgb.max(2), rgb.min(2)
    obj = ((mx - mn) > 28) | (mn < 190)
    obj[:TEXT_BANDS[0]] = False
    obj[TEXT_BANDS[1]:] = False
    obj &= ~((rgb[:, :, 0] > 150) & (rgb[:, :, 1] < 90) & (rgb[:, :, 2] < 90))
    m = cv2.morphologyEx(obj.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    return binary_fill_holes(m), im


def meshes():
    """(fixed, lone): lists of (vertices, triangles); lone = the +y 8-way's header and plug."""
    it = U.opto16()
    fixed, lone = [], []
    for name, sh, _c in it.bodies:
        if name in ("carrier", "carrier screws"):
            continue
        for s in sh.Solids():
            v, t = s.tessellate(0.05, 0.2)
            m = (np.array([(p.x, p.y, p.z) for p in v]), np.array(t, dtype=np.int64))
            (lone if name in ("terminal headers", "terminal plugs") and s.BoundingBox().ymin > 0 else fixed).append(m)
    return fixed, lone


def K_of(f):
    return np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1.0]])


def render(ms, rvec, tvec, f):
    img = np.zeros((H, W), np.uint8)
    for P, T in ms:
        uv, _ = cv2.projectPoints(P, rvec, tvec, K_of(f), None)
        uv = np.round(uv.reshape(-1, 2) * 4).astype(np.int32)
        for tri in uv[T]:                     # one at a time: fillPoly on a list cancels overlaps (even-odd)
            cv2.fillConvexPoly(img, tri, 1, lineType=cv2.LINE_8, shift=2)
    return img.astype(bool)


def iou(a, b):
    return float((a & b).sum() / (a | b).sum())


def placed(fixed, lone, dx):
    return fixed + [(P + np.array([dx, 0.0, 0.0]), T) for P, T in lone]


def fit_pose(ms, mask, x0):
    def cost(x):
        return 1.0 - iou(render(ms, x[0:3], x[3:6], np.exp(x[6])), mask)
    r = minimize(cost, x0, method="Nelder-Mead", options=dict(maxiter=900, xatol=1e-4, fatol=1e-6, adaptive=True))
    r = minimize(cost, r.x, method="Powell", options=dict(maxiter=4000, xtol=1e-4, ftol=1e-7))
    return r.x, 1.0 - r.fun


def first_pose():
    obj = np.array([p for p, _, _ in PICKS], float)
    img = np.array([q for _, q, _ in PICKS], float)
    best = None
    for f in (1500.0, 2000.0, 2500.0, 3000.0, 4000.0, 6000.0):
        ok, rv, tv = cv2.solvePnP(obj, img, K_of(f), None, flags=cv2.SOLVEPNP_AP3P)
        if not ok:
            continue
        uv, _ = cv2.projectPoints(obj, rv, tv, K_of(f), None)
        e = np.sqrt(((uv.reshape(-1, 2) - img) ** 2).sum(1).mean())
        if tv[2, 0] > 0 and (best is None or e < best[0]):
            best = (e, rv.ravel(), tv.ravel(), f)
    return np.r_[best[1], best[2], np.log(best[3])], best[0]


def main():
    mask, im = photo_mask(fetch("eletechsup_photo_board"))
    fixed, lone = meshes()
    x0, e0 = first_pose()
    print(f"first pose from {len(PICKS)} picks: {e0:.1f} px RMS, f {np.exp(x0[6]):.0f} px", flush=True)
    x, best = fit_pose(placed(fixed, lone, 0.0), mask, x0)
    print(f"dx 0: IoU {best:.4f}, f {np.exp(x[6]):.0f} px", flush=True)
    scan = {}
    for dx in (-8.0, -6.0, -4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0):
        xd, s = fit_pose(placed(fixed, lone, dx), mask, x)
        scan[dx] = (s, xd)
        print(f"dx {dx:+.0f}: IoU {s:.4f}", flush=True)
    dbest = max(scan, key=lambda d: scan[d][0])
    sbest = scan[dbest][0]
    near = [d for d in scan if scan[d][0] >= sbest - 0.002]
    xb = scan[0.0][1]                                     # the drawn place's pose: the ends are measured under it
    fpx = float(np.exp(xb[6]))
    R, _ = cv2.Rodrigues(xb[0:3])
    C = -R.T @ xb[3:6]
    Kinv = np.linalg.inv(K_of(fpx))

    def on_xline(u, v, y0, z0):
        d = R.T @ (Kinv @ np.array([u, v, 1.0]))
        d /= np.linalg.norm(d)
        e, P0 = np.array([1.0, 0.0, 0.0]), np.array([0.0, y0, z0])
        w0 = C - P0
        b, dd, ee = d @ e, d @ w0, e @ w0
        den = 1.0 - b * b
        t, s_ = (b * ee - dd) / den, (ee - b * dd) / den
        return float(s_), float(np.linalg.norm((C + t * d) - (P0 + s_ * e)))
    ends = []
    for (u, v), (y0, z0), drawn, what in ENDS:
        x_, miss = on_xline(u, v, y0, z0)
        du = abs(on_xline(u + 3, v, y0, z0)[0] - x_)
        dv = abs(on_xline(u, v + 3, y0, z0)[0] - x_)
        ends.append(dict(end=what, pixel=[u, v], x_mm=round(x_, 2), drawn_x_mm=drawn, diff_mm=round(x_ - drawn, 2),
                         ray_miss_mm=round(miss, 2), mm_per_3px=round(max(du, dv), 2)))
        print(f"{what}: x {x_:.2f} (drawn {drawn}), miss {miss:.2f} mm, {max(du, dv):.2f} mm per 3 px", flush=True)
    obj = np.array([p for p, _, _ in PICKS], float)
    uv, _ = cv2.projectPoints(obj, xb[0:3], xb[3:6], K_of(fpx), None)
    res = np.sqrt(((uv.reshape(-1, 2) - np.array([q for _, q, _ in PICKS])) ** 2).sum(1))
    dist = float(np.linalg.norm(xb[3:6]))
    out = dict(
        part="eletechsup 24DIA16_R, the bare board (eletechsup's 'Only Board' photo)",
        photo="eletechsup_photo_board (fit/sources.py)", mask_px=int(mask.sum()),
        camera=dict(model="pinhole, principal point at the center, no distortion", focal_px=round(fpx, 1),
                    distance_mm=round(dist, 1), mm_per_px_at_board=round(dist / fpx, 4)),
        first_pose=dict(picks=len(PICKS), reprojection_rms_px=round(float(e0), 2)),
        drawn_place=dict(silhouette_iou=round(scan[0.0][0], 4),
                         picks_reprojection_px={PICKS[i][2]: round(float(r), 1) for i, r in enumerate(res)},
                         picks_reprojection_rms_px=round(float(np.sqrt((res ** 2).mean())), 2),
                         lone_8way_ends=ends,
                         lone_8way_length_mm=round(ends[0]["x_mm"] - ends[1]["x_mm"], 2), drawn_length_mm=40.44),
        silhouette_scan=dict(best_dx_mm=dbest, best_iou=round(sbest, 4), dx_range_within_0_002_mm=[min(near), max(near)],
                             scan=[dict(dx_mm=d, iou=round(scan[d][0], 4)) for d in sorted(scan)]),
        note="dx moves the +y edge's 8-way (header and plug) along x from its drawn place (header 25.09-65.73, "
             "flush with the DIP switch's end of the space between the side elements); the pose is re-fitted at "
             "each dx.")
    OUT.mkdir(exist_ok=True)
    (OUT / "um72_photo.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out["drawn_place"], indent=1))
    if "--overlay" in sys.argv:
        sil = render(placed(fixed, lone, 0.0), xb[0:3], xb[3:6], fpx)
        ov = im.copy()
        edge = cv2.morphologyEx(sil.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(bool)
        ov[edge] = (255, 0, 255)
        medge = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(bool)
        ov[medge & ~edge] = (0, 200, 255)
        for (_p, q, _n), u in zip(PICKS, uv.reshape(-1, 2)):
            cv2.circle(ov, (int(q[0]), int(q[1])), 6, (0, 0, 255), 2)
            cv2.drawMarker(ov, (int(u[0]), int(u[1])), (255, 0, 0), cv2.MARKER_CROSS, 12, 2)
        cv2.imwrite("/tmp/um72_photo_overlay.jpg", ov)


if __name__ == "__main__":
    main()
