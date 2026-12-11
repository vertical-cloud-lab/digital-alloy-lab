"""WEG CWBS12-33-30C03 (K1, K2): the side profile traced off AutomationDirect's vector 2D drawing, checked against the
STEP AutomationDirect publishes for the same part number (#363, PR 364, child 5).

    python -m vendor.electronics.fit.weg_cwbs12        # from desktop-lpbf/cad -> fit/out/weg_cwbs12.json

The drawing is vector (pymupdf reads its 13,805 line and curve segments), so the trace is exact to the drawing: the scale
comes from three dimensioned extents (depth 137.5, height 78.4, width 44.8), each read back within 0.05 %. The STEP
is the contactor without its front auxiliary block (78.5 x 101.2 x 45.0); projected along its width, its silhouette
matches the drawing's main body (depth 0-98.7) at IoU 0.997. The block (98.7-137.5) is taken from the drawing alone.
Frames: the drawing's side view, x_d depth from the feet (the back extreme), y_d down from the top; the din.py frame,
x along the rail, y up the panel from the rail's center, z out of the panel.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out" / "weg_cwbs12.json"
DIMS = dict(depth=137.5, height=78.4, width=44.8, body_depth=98.7, base_height=78.0, holes=(35.0, 70.0), hole_d=4.5)
# the rail: the drawing's "35mm DIN RAIL" note has its extension lines at y_d 21.21 and 59.51 (the clip's opening);
# its middle is the rail's center. The device bears on the rail's flanges with the two clip lugs at x_d 5.0 (the
# back face behind them is at 5.5), so the rail's top (z 7.5) is x_d 5.0 and the feet sit 2.5 above the panel.
RAIL_YD, SEAT_XD = (21.21 + 59.51) / 2, 5.0


def segments(pg):
    segs = []
    for d in pg.get_drawings():
        for it in d["items"]:
            if it[0] == "l":
                segs.append((it[1].x, it[1].y, it[2].x, it[2].y))
            elif it[0] == "c":
                segs.append((it[1].x, it[1].y, it[4].x, it[4].y))
            elif it[0] == "re":
                r = it[1]
                segs += [(r.x0, r.y0, r.x1, r.y0), (r.x1, r.y0, r.x1, r.y1), (r.x1, r.y1, r.x0, r.y1), (r.x0, r.y1, r.x0, r.y0)]
    return np.array(segs)


def in_box(S, x0, x1, y0, y1):
    m = (np.minimum(S[:, 0], S[:, 2]) >= x0) & (np.maximum(S[:, 0], S[:, 2]) <= x1) & \
        (np.minimum(S[:, 1], S[:, 3]) >= y0) & (np.maximum(S[:, 1], S[:, 3]) <= y1)
    return S[m]


def extent(V):
    return (min(V[:, 0].min(), V[:, 2].min()), max(V[:, 0].max(), V[:, 2].max()),
            min(V[:, 1].min(), V[:, 3].min()), max(V[:, 1].max(), V[:, 3].max()))


def silhouette(V, e, k, px=40.0, pad=20):
    import cv2                                                              # noqa: PLC0415
    W, H = int((e[1] - e[0]) / k * px) + 2 * pad, int((e[3] - e[2]) / k * px) + 2 * pad
    img = np.zeros((H, W), np.uint8)
    for s in V:
        p1 = (int(round((s[0] - e[0]) / k * px)) + pad, int(round((s[1] - e[2]) / k * px)) + pad)
        p2 = (int(round((s[2] - e[0]) / k * px)) + pad, int(round((s[3] - e[2]) / k * px)) + pad)
        cv2.line(img, p1, p2, 255, 2)
    ff, mask = img.copy(), np.zeros((H + 2, W + 2), np.uint8)
    cv2.floodFill(ff, mask, (0, 0), 128)
    sil = np.where(ff == 128, 0, 255).astype(np.uint8)
    return cv2.morphologyEx(sil, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)), px, pad   # the extension lines go


def main():
    import cv2                                                              # noqa: PLC0415
    import pymupdf                                                          # noqa: PLC0415

    from ..vendor_cad import FILES, path, sha256                           # noqa: PLC0415
    from .sources import fetch                                              # noqa: PLC0415
    pg = pymupdf.open(fetch("weg_drawing"))[0]
    S = segments(pg)
    side, front = in_box(S, 300, 520, 280, 420), in_box(S, 560, 720, 280, 420)
    es, ef = extent(side), extent(front)
    obs = [("side view depth", es[1] - es[0], DIMS["depth"]), ("side view height", es[3] - es[2], DIMS["height"]),
           ("front view width", ef[1] - ef[0], DIMS["width"])]
    k = float(np.mean([p / d for _, p, d in obs]))                          # pt per mm
    scale = [dict(what=w, given=d, traced=round(p / k, 3), err_pct=round((p / k - d) / d * 100, 3)) for w, p, d in obs]
    # the 98.7: the extension line at the block's back (vertical, below the view)
    xs = sorted({round(s[0], 2) for s in S if abs(s[0] - s[2]) < 0.01 and s[1] > 405 and es[0] + 95 * k < s[0] < es[0] + 105 * k})
    body = [round((x - es[0]) / k, 2) for x in xs]
    scale.append(dict(what="extension line at the block's back (98.7)", given=DIMS["body_depth"], traced=body))
    sil, px, pad = silhouette(side, es, k)
    cs, _ = cv2.findContours(sil, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)
    ap = cv2.approxPolyDP(c, 0.25 * px, True)[:, 0, :].astype(float)       # 0.25 mm
    poly_d = [((u - pad) / px, (v - pad) / px) for u, v in ap]               # (x_d, y_d)
    prof = [(round(RAIL_YD - yd, 2), round(7.5 - SEAT_XD + xd, 2)) for xd, yd in poly_d]   # din (y, z)
    # front view: the screws (Hough circles on a 40 px/mm raster of the vector view)
    mat = pymupdf.Matrix(px / k, px / k)
    pix = pg.get_pixmap(matrix=mat, clip=pymupdf.Rect(ef[0] - 2, ef[2] - 2, ef[1] + 2, ef[3] + 2))
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, 0].copy()
    off = 2 * px / k
    cir = cv2.HoughCircles(255 - img, cv2.HOUGH_GRADIENT, dp=1, minDist=60, param1=80, param2=25, minRadius=70,
                           maxRadius=130)
    screws_front = sorted([(round(float((u - off) / px), 2), round(float(RAIL_YD - (v - off) / px), 2), round(float(2 * r / px), 2))
                           for u, v, r in cir[0]], key=lambda t: (-t[1], t[0]))
    res = dict(source="AutomationDirect 2D drawing CWBS12-33-30C03.pdf (9/23/2025), STEP CWBS12-33-30C03.STEP",
               scale_pt_per_mm=round(k, 5), scale_check=scale, rail_center_yd=RAIL_YD, seat_xd=SEAT_XD,
               profile_din=prof, screws_front_view=screws_front)
    # ---- the STEP: projected silhouette vs the drawing's (main body), its 12 terminal screws ----
    step = path("CWBS12-33-30C03.STEP")
    if step.exists() and sha256(step) == FILES["CWBS12-33-30C03.STEP"]["sha256"]:
        import cadquery as cq                                               # noqa: PLC0415
        from scipy.spatial import cKDTree                                   # noqa: PLC0415
        s = cq.importers.importStep(str(step))
        bb = s.val().BoundingBox()
        img2 = np.zeros_like(sil)
        screws = []
        for so in s.solids().vals():
            v, t = so.tessellate(0.1, 0.2)
            P = np.array([(p.y - bb.ymin, p.x - bb.xmin) for p in v])     # (x_d, y_d): the drawing shows it mirrored
            for tri in t:
                cv2.fillConvexPoly(img2, np.round(P[list(tri)] * px + pad).astype(np.int32), 255)
            b = so.BoundingBox()
            if abs(so.Volume() - 139.8) < 1.0:                              # the 12 terminal screws (M3.5 class)
                screws.append((round(bb.zmax - (b.zmin + b.zmax) / 2, 2), round(RAIL_YD - ((b.xmin + b.xmax) / 2 - bb.xmin), 2),
                               round(7.5 - SEAT_XD + b.ymax - bb.ymin, 2), round(b.xlen, 2)))
        c1 = int(DIMS["body_depth"] * px) + pad
        a, b_ = sil[:, :c1] > 0, img2[:, :c1] > 0
        iou = float((a & b_).sum() / (a | b_).sum())
        ca, _ = cv2.findContours(a.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cb, _ = cv2.findContours(b_.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        A = max(ca, key=cv2.contourArea)[:, 0, :].astype(float)
        B = max(cb, key=cv2.contourArea)[:, 0, :].astype(float)
        dd = cKDTree(B).query(A)[0] / px
        res.update(step_bbox=[round(v, 2) for v in (bb.xlen, bb.ylen, bb.zlen)], step_iou_body=round(iou, 4),
                   step_dev_mm=dict(median=round(float(np.median(dd)), 3), p95=round(float(np.percentile(dd, 95)), 3),
                                    max=round(float(dd.max()), 3)),
                   screws_step=sorted(screws, key=lambda t: (-t[1], t[0])))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps({k_: v for k_, v in res.items() if k_ not in ("profile_din",)}, indent=1))


if __name__ == "__main__":
    main()
