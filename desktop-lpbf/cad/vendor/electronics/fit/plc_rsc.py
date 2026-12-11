"""Phoenix Contact PLC-RSC-24DC/21 (2966171): the 6.2 mm module's side profile traced off Phoenix's own vector
drawings (#363, PR 364, child 5).

    python -m vendor.electronics.fit.plc_rsc       # from desktop-lpbf/cad -> fit/out/plc_rsc.json

No PLC-RSC data sheet has a drawing. Phoenix's 2023 data sheets for two adapters that clip on to a row of these
modules do: PLC-V8/FLK14/OUT (2295554, page 6) and PLC-V8/FLK14/IN (2296553, page 8) each draw a 6.2 mm module on
NS 35 with the adapter on one side, as vector lines. The OUT drawing's adapter covers the module's rail-latch side, so
its lever side is clear; the IN drawing's adapter covers the lever side. The profile is the lever half (y >= 0) from
OUT and the latch half (y < 0) from IN, joined at the rail's center.

Calibration, per drawing, from its own extension lines (read here off the vector data and checked to be there):
x from the 104 (OUT) or 97 (IN) overall dimension, z from the 87 (the rail's top to the lever's top). The rail's
center is each drawing's dash-dot center line. The labeled 64 / 40 and 41 / 56 are rounded: at the 104's and the
97's scale the module reaches 39.97 on the lever side and 40.46 on the latch side (the catalog: 80 high).

Lines: the outlines are drawn 0.66 and 0.99 pt wide, the dimension, extension and center lines 0.53, the arrowheads
filled: the trace keeps the outlines only. Each drawing's outline is rasterized at 20 px/mm in the din.py frame (y
across the rail from its center, z out of the panel, the rail's top at 7.5), filled from outside, and the two halves
joined. Scores: the two drawings against each other where both show the module clear (|y| <= 14), the polygon
against the filled halves, and the polygon's edge against the nearest outline line (median, p95).
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out" / "plc_rsc.json"
sys.path.insert(0, str(HERE.parents[2]))

R = 20.0                                    # px per mm in the raster
YR, ZR = (-50.0, 60.0), (-3.0, 98.0)        # raster window (mm): y, z
RAIL_H = 7.5
CAL = {
    "out": dict(src="plc_v8_out", page=5, x_left=149.71, xc=365.05, x_right=499.45, span=104.0, y_top=217.70,
                y_rail=509.82, height=87.0, half="lever (y >= 0)"),
    "in": dict(src="plc_v8_in", page=7, x_left=165.62, xc=301.69, x_right=491.48, span=97.0, y_top=171.09,
               y_rail=463.17, height=87.0, half="latch (y < 0)"),
}


def bez(p0, p1, p2, p3, n=12):
    t = np.linspace(0, 1, n)[:, None]
    P = [np.array([p.x, p.y]) for p in (p0, p1, p2, p3)]
    return ((1 - t) ** 3) * P[0] + 3 * ((1 - t) ** 2) * t * P[1] + 3 * (1 - t) * t * t * P[2] + t ** 3 * P[3]


def drawing(pdf, page):
    """The page's stroked paths as polylines (pt), split by pen: outline (>= 0.6 pt) and thin (dimension lines)."""
    import fitz                                                             # noqa: PLC0415
    pg = fitz.open(pdf)[page]
    outline, thin = [], []
    for d in pg.get_drawings():
        if "s" not in (d.get("type") or ""):
            continue
        w = d.get("width") or 0.0
        for it in d["items"]:
            if it[0] == "l":
                pl = np.array([[it[1].x, it[1].y], [it[2].x, it[2].y]])
            elif it[0] == "c":
                pl = bez(it[1], it[2], it[3], it[4])
            elif it[0] == "re":
                r = it[1]
                pl = np.array([[r.x0, r.y0], [r.x1, r.y0], [r.x1, r.y1], [r.x0, r.y1], [r.x0, r.y0]])
            else:
                continue
            (outline if w >= 0.6 else thin).append(pl)
    return outline, thin


def calib(c):
    kx = (c["x_right"] - c["x_left"]) / c["span"]
    kz = (c["y_rail"] - c["y_top"]) / c["height"]
    return kx, kz


def to_mm(c, pts):
    kx, kz = calib(c)
    return np.c_[(pts[:, 0] - c["xc"]) / kx, RAIL_H + (c["y_rail"] - pts[:, 1]) / kz]


def to_px(yz):
    return np.c_[(yz[:, 0] - YR[0]) * R, (ZR[1] - yz[:, 1]) * R]


def check_cal(thin, c):
    """Each calibration line must be in the drawing's thin pen: the extension lines (x) and the 87's two (y)."""
    xs = [pl[0, 0] for pl in thin if abs(pl[0, 0] - pl[-1, 0]) < 0.05]
    ys = [pl[0, 1] for pl in thin if abs(pl[0, 1] - pl[-1, 1]) < 0.05]
    miss = [k for k in ("x_left", "xc", "x_right") if min(abs(np.array(xs) - c[k])) > 0.05]
    miss += [k for k in ("y_top", "y_rail") if min(abs(np.array(ys) - c[k])) > 0.05]
    kx, kz = calib(c)
    return dict(px_per_mm_x=round(kx, 4), px_per_mm_z=round(kz, 4), anisotropy=round(kx / kz - 1, 4),
                center_from_left_mm=round((c["xc"] - c["x_left"]) / kx, 2),
                center_to_right_mm=round((c["x_right"] - c["xc"]) / kx, 2), lines_missing=miss)


def fill(outline, c):
    import cv2                                                              # noqa: PLC0415
    W, H = int((YR[1] - YR[0]) * R), int((ZR[1] - ZR[0]) * R)
    ink = np.zeros((H, W), np.uint8)
    for pl in outline:
        cv2.polylines(ink, [to_px(to_mm(c, pl)).round().astype(np.int32)], False, 1, 2)
    seat = to_px(np.array([[-17.6, RAIL_H], [17.6, RAIL_H]])).round().astype(np.int32)   # the rail's top: the seat
    cv2.polylines(ink, [seat], False, 1, 2)
    thick = cv2.dilate(ink, np.ones((3, 3), np.uint8))
    ff = thick.copy() * 255
    m = np.zeros((H + 2, W + 2), np.uint8)
    cv2.floodFill(ff, m, (0, 0), 128)
    inside = cv2.erode((ff != 128).astype(np.uint8), np.ones((3, 3), np.uint8))
    return ink.astype(bool), inside.astype(bool)


def grid():
    W, H = int((YR[1] - YR[0]) * R), int((ZR[1] - ZR[0]) * R)
    v, u = np.mgrid[0:H, 0:W]
    return YR[0] + (u + 0.5) / R, ZR[1] - (v + 0.5) / R


def main():
    import cv2                                                              # noqa: PLC0415
    from scipy.spatial import cKDTree                                       # noqa: PLC0415
    from vendor.electronics.fit.sources import fetch                        # noqa: PLC0415
    yy, zz = grid()
    res, fills, inks = dict(part="Phoenix Contact PLC-RSC-24DC/21 (2966171)", drawings={}), {}, {}
    for key, c in CAL.items():
        outline, thin = drawing(fetch(c["src"]), c["page"])
        res["drawings"][key] = dict(source=c["src"], page=c["page"] + 1, half=c["half"], outline_paths=len(outline),
                                    calibration=check_cal(thin, c))
        inks[key], fills[key] = fill(outline, c)
    # the two drawings against each other where both show the module clear of their adapters
    win = (np.abs(yy) <= 14.0) & (zz >= 8.5)
    a, b = fills["out"] & win, fills["in"] & win
    res["cross_check"] = dict(window="|y| <= 14, z >= 8.5 (both drawings clear)",
                              iou=round(float((a & b).sum() / (a | b).sum()), 4))
    body = np.where(yy >= 0.0, fills["out"], fills["in"])
    body &= zz >= 0.0
    body &= ~((np.abs(yy) < 17.6) & (zz < RAIL_H + 0.05))                 # the clip recess (din.py)
    cs, _ = cv2.findContours(body.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c0 = max(cs, key=cv2.contourArea)
    ap = cv2.approxPolyDP(c0, 0.1 * R, True)[:, 0, :].astype(float)
    poly = np.c_[YR[0] + (ap[:, 0] + 0.5) / R, ZR[1] - (ap[:, 1] + 0.5) / R]
    m = np.zeros(body.shape, np.uint8)
    cv2.fillPoly(m, [ap.round().astype(np.int32)], 1)
    res["polygon_vs_fill_iou"] = round(float((m.astype(bool) & body).sum() / (m.astype(bool) | body).sum()), 4)
    # the polygon's edge against the nearest outline line of the drawing its half came from
    d_all = []
    for key, sel in (("out", lambda y: y >= 0.2), ("in", lambda y: y <= -0.2)):
        iv, iu = np.nonzero(inks[key])
        tree = cKDTree(np.c_[iu, iv])
        P = list(map(tuple, poly)) + [tuple(poly[0])]
        pts = []
        for (y0, z0), (y1, z1) in zip(P[:-1], P[1:]):
            n = max(1, int(np.hypot(y1 - y0, z1 - z0) / 0.1))
            t = np.linspace(0, 1, n, endpoint=False)
            pts.append(np.c_[y0 + (y1 - y0) * t, z0 + (z1 - z0) * t])
        pts = np.vstack(pts)
        pts = pts[sel(pts[:, 0]) & ~((np.abs(pts[:, 1] - RAIL_H) < 0.3) & (np.abs(pts[:, 0]) < 17.7))]
        d_all.append(tree.query(to_px(pts))[0] / R)
    d = np.concatenate(d_all)
    res["polygon_to_ink_mm"] = dict(median=round(float(np.median(d)), 3), p95=round(float(np.percentile(d, 95)), 3),
                                    max=round(float(d.max()), 3), within_0_2=round(float((d <= 0.2).mean()), 3))
    res["extents_mm"] = dict(y_min=round(float(poly[:, 0].min()), 2), y_max=round(float(poly[:, 0].max()), 2),
                             z_max=round(float(poly[:, 1].max()), 2), z_min=round(float(poly[:, 1].min()), 2),
                             catalog="6.2 wide, 80 high, 94 deep", drawing="87 rail top to lever top, 94 overall")
    res["profile"] = [[round(float(y), 2), round(float(z), 2)] for y, z in poly]
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "profile"}, indent=1), len(res["profile"]), "points")
    # an overlay for the eye: both drawings' outlines and the polygon
    vis = np.full(body.shape + (3,), 255, np.uint8)
    vis[body] = (225, 225, 225)
    vis[inks["out"] & (yy >= 0)] = (200, 60, 60)
    vis[inks["in"] & (yy < 0)] = (60, 60, 200)
    cv2.polylines(vis, [ap.round().astype(np.int32)], True, (0, 160, 0), 2)
    cv2.imwrite("/tmp/work/plc/trace_overlay.png", cv2.resize(vis, (vis.shape[1] // 2, vis.shape[0] // 2)))


if __name__ == "__main__":
    main()
