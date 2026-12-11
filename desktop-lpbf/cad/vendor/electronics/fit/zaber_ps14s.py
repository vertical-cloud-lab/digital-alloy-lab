"""Zaber PS14S-48V37: the housing identified and checked against Zaber's own product photo (#363, PR 364, child 5).

    python -m vendor.electronics.fit.zaber_ps14s   # from desktop-lpbf/cad -> fit/out/zaber_ps14s.json

Zaber publishes no drawing or size. A US import record (ImportGenius, Zaber Technologies, bill of lading of
2021-11-06) lists four switching supplies by EDAC model number whose ratings match Zaber's four isolated supplies one
for one: EA11701S (48 V 3.75 A) is the PS14S-48V37. Wall Industries sells the same EDAC series as the DTEA1170 and
publishes its mechanical drawing (2015-10-07): 179 +-1 x 65 +-1 x 40 +-1, the three grooves with their jog, the LED
near the DC end, the ribbed boot, the C14 end, four feet and a label recess underneath; EDAC's catalog gives the
EA1170 as 179 x 64.2 x 40. The feature places are read off Wall's 917 x 593 raster at 1.645 px/mm (+-1 mm).

The check: a camera fit of that housing to Zaber's 1500 x 1500 product photo. Five box corners read off the photo
give the pose (OpenCV solvePnP, the focal length searched); the silhouette of the fitted box is scored against the
photo's dark pixels (the cords masked out). The photo is near-orthographic, so the corners cannot test proportions by
themselves: the test is the drawing's features (the LED, the six bends of the grooves' jog, the DC boot) back-
projected from the photo on to the fitted housing and compared with where Wall's drawing puts them.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out" / "zaber_ps14s.json"
sys.path.insert(0, str(HERE.parents[2]))

# the photo's points (px, read off the 1500 x 1500 photo at 1.4x and 4x zoom, +-2 px): five box corners for the pose,
# then the features the drawing places, back-projected on to the fitted housing. The housing's frame: x along the
# length from the C14 end, y across from the LED's long edge, z up from the body's underside.
CORNERS = {
    "top corner, C14 end, LED side": ((595.7, 359.3), lambda L, W, H: (0.0, 0.0, H)),
    "top corner, C14 end, far side": ((484.3, 478.6), lambda L, W, H: (0.0, W, H)),
    "bottom corner, C14 end, far side": ((491.4, 575.7), lambda L, W, H: (0.0, W, 0.0)),
    "top corner, DC end, LED side": ((1122.1, 559.3), lambda L, W, H: (L, 0.0, H)),
    "bottom corner, DC end, far side": ((1018.6, 787.9), lambda L, W, H: (L, W, 0.0)),
}
# features on the top face (x, y from Wall's drawing) and on the DC end face (y, z)
TOP = {
    "LED": ((1025.7, 552.1), (152.0, 14.5)),
    "groove 1 (nearest the LED), jog start": ((661.3, 442.5), (40.0, 26.3)),
    "groove 1, jog end": ((697.5, 500.0), (60.6, 41.5)),
    "groove 2, jog start": ((646.3, 455.0), (37.7, 32.9)),
    "groove 2, jog end": ((678.8, 511.3), (58.7, 48.2)),
    "groove 3, jog start": ((626.3, 465.5), (35.8, 39.6)),
    "groove 3, jog end": ((660.0, 522.5), (55.9, 54.9)),
}
END = {"DC boot, its axis at the case": ((1110.0, 640.0), (18.2, 20.0))}


def fit_pose(L, W, H, size=(1500, 1500)):
    import cv2                                                              # noqa: PLC0415
    names = list(CORNERS)
    img = np.array([CORNERS[k][0] for k in names], float)
    obj = np.array([CORNERS[k][1](L, W, H) for k in names], float)
    best = None
    for f in np.r_[np.arange(1500.0, 20000.0, 100.0), np.arange(20000.0, 200001.0, 2000.0)]:
        K = np.array([[f, 0, size[0] / 2], [0, f, size[1] / 2], [0, 0, 1.0]])
        try:                                       # SQPNP refuses points this close to the axis at long focal lengths
            ok, rv, tv = cv2.solvePnP(obj, img, K, None, flags=cv2.SOLVEPNP_SQPNP)
        except cv2.error:
            if best is None:
                continue
            ok, rv, tv = True, best["rv"].copy(), best["tv"] * (f / best["f"])
        if not ok:
            continue
        ok, rv, tv = cv2.solvePnP(obj, img, K, None, rv, tv, True, flags=cv2.SOLVEPNP_ITERATIVE)
        pr, _ = cv2.projectPoints(obj, rv, tv, K, None)
        e = np.linalg.norm(pr[:, 0, :] - img, axis=1)
        rms = float(np.sqrt((e ** 2).mean()))
        if tv[2, 0] > 0 and (best is None or rms < best["rms"] - 1e-6):
            best = dict(f=float(f), rv=rv, tv=tv, K=K, rms=rms,
                        per_point={n: round(float(v), 2) for n, v in zip(names, e)})
    return best


def back_project(fit, uv, plane):
    """The photo point uv on the housing's plane: ("z", H) the top, ("x", L) the DC end. Returns the point (mm)."""
    import cv2                                                              # noqa: PLC0415
    R, _ = cv2.Rodrigues(fit["rv"])
    C = (-R.T @ fit["tv"]).ravel()
    d = R.T @ (np.linalg.inv(fit["K"]) @ np.array([uv[0], uv[1], 1.0]))
    ax, val = plane
    i = "xyz".index(ax)
    t = (val - C[i]) / d[i]
    return C + t * d


def silhouette_iou(L, W, H, fit, photo):
    import cv2                                                              # noqa: PLC0415
    im = cv2.imread(str(photo), cv2.IMREAD_GRAYSCALE)
    dark = im < 150
    win = np.zeros_like(dark)
    win[330:820, 460:1150] = True
    cords = np.zeros_like(dark)
    cords[330:480, 440:525] = True                    # the C13 plug and the AC cord at the C14 end
    cords[560:720, 1085:1160] = True                  # the DC boot and cord
    use = win & ~cords
    corners = np.array([(x, y, z) for x in (0, L) for y in (0, W) for z in (0, H)], float)
    pr, _ = cv2.projectPoints(corners, fit["rv"], fit["tv"], fit["K"], None)
    hull = cv2.convexHull(pr[:, 0, :].astype(np.float32))
    m = np.zeros_like(im, np.uint8)
    cv2.fillConvexPoly(m, hull.astype(np.int32), 1)
    a, b = dark & use, m.astype(bool) & use
    n, lab, st, _ = cv2.connectedComponentsWithStats(a.astype(np.uint8))
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    a = cv2.morphologyEx((lab == k).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)).astype(bool) & use
    return float((a & b).sum() / (a | b).sum()), a, b


def main():
    import cv2                                                              # noqa: PLC0415
    from vendor.electronics.fit.sources import fetch                       # noqa: PLC0415
    photo = fetch("zaber_photo")
    res = dict(part="Zaber PS14S-48V37 = EDAC EA11701S (EA1170 housing, Wall Industries DTEA1170)", fits={})
    for name, (L, W, H) in (("EA1170 (Wall DTEA1170: 179 x 65 x 40)", (179.0, 65.0, 40.0)),
                            ("EA1170 (EDAC catalog: 179 x 64.2 x 40)", (179.0, 64.2, 40.0)),
                            ("the repo's old box (200 x 69 x 44)", (200.0, 69.0, 44.0))):
        fit = fit_pose(L, W, H)
        iou, a, b = silhouette_iou(L, W, H, fit, photo)
        r = dict(focal_px=fit["f"], corners_reprojection_rms_px=round(fit["rms"], 2), per_corner_px=fit["per_point"],
                 silhouette_iou=round(iou, 4))
        # the photo's scale on the housing: px per mm along its top long edge
        p0, p1 = (np.array(CORNERS["top corner, C14 end, LED side"][0]), np.array(CORNERS["top corner, DC end, LED side"][0]))
        r["px_per_mm_top_edge"] = round(float(np.linalg.norm(p1 - p0) / L), 3)
        if not name.startswith("the repo"):
            feats = {}

            def sens(uv, plane, ix):
                # how far the back-projected point moves for a 3 px misread of the photo point (the worst of 8)
                P0 = back_project(fit, uv, plane)[ix]
                return max(float(np.linalg.norm(back_project(fit, (uv[0] + du, uv[1] + dv), plane)[ix] - P0))
                           for du in (-3, 0, 3) for dv in (-3, 0, 3) if du or dv)
            for k, (uv, xy) in TOP.items():
                P = back_project(fit, uv, ("z", H))
                feats[k] = dict(photo_mm=[round(float(P[0]), 1), round(float(P[1]), 1)], drawing_mm=list(xy),
                                diff_mm=round(float(np.hypot(P[0] - xy[0], P[1] - xy[1])), 1),
                                mm_per_3px=round(sens(uv, ("z", H), [0, 1]), 1))
            for k, (uv, yz) in END.items():
                P = back_project(fit, uv, ("x", L))
                feats[k] = dict(photo_mm=[round(float(P[1]), 1), round(float(P[2]), 1)], drawing_mm=list(yz),
                                diff_mm=round(float(np.hypot(P[1] - yz[0], P[2] - yz[1])), 1),
                                mm_per_3px=round(sens(uv, ("x", L), [1, 2]), 1))
            r["features_photo_vs_drawing"] = feats
            good = np.array([v["diff_mm"] for v in feats.values() if v["mm_per_3px"] <= 3.0])
            r["features_diff_mm"] = dict(
                well_conditioned=dict(n=int(len(good)), median=round(float(np.median(good)), 1),
                                      max=round(float(good.max()), 1)),
                excluded=[k for k, v in feats.items() if v["mm_per_3px"] > 3.0])
        res["fits"][name] = r
        if name.startswith("EA1170 (Wall"):
            im = cv2.imread(str(photo))
            vis = (im * 0.6).astype(np.uint8)
            vis[a & ~b] = (0, 0, 255)
            vis[b & ~a] = (255, 0, 0)
            vis[a & b] = (0, 200, 0)
            for k, (uv, _) in {**CORNERS, **TOP, **END}.items():
                cv2.circle(vis, (int(uv[0]), int(uv[1])), 5, (0, 255, 255), 2)
            cv2.imwrite("/tmp/work/zaber/fit_overlay.png", vis[300:850, 420:1200])
    res["note"] = ("the photo is near-orthographic (the focal length runs to the search's end), and under such a camera "
                   "five box corners fit any box's proportions about as well: the corners give the pose; the test of "
                   "the identification is where the drawing's features land on the photo (the LED, the grooves' jog, "
                   "the DC boot), back-projected on to the fitted housing. The import record and the drawing give "
                   "the size.")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
