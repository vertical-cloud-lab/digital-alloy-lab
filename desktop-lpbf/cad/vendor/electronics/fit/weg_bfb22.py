"""WEG CWBS12-33-30C03's front auxiliary block (K1, K2): AutomationDirect's STEP of WEG's BFB-22, tested against the
CWBS12-33-30C03 drawing's block (#363, PR 364, child 5).

    python -m vendor.electronics.fit.weg_bfb22             # from desktop-lpbf/cad -> fit/out/weg_bfb22.json
    python -m vendor.electronics.fit.weg_bfb22 --overlay   # also /tmp/weg_bfb22_side.png (drawing green, STEP red)

AutomationDirect's STEP for the CWBS12-33-30C03 lacks the front block (a BFBS with 2 NO + 2 NC; the 33's other 1 NO +
1 NC are built in), and no STEP of a BFBS is published. AutomationDirect does publish the STEP of WEG's BFB-22, the CWB
series' 2 NO + 2 NC front block, whose drawing gives the 42.0 x 45.0 face and the 40.5 depth that WEG's CWBS catalog
gives the BFBS (p. 21). This tests the BFB-22's solid against the CWBS drawing: its silhouette, projected along its
width, against the drawing's side view in front of the contactor's body; its 8 terminal screws against the circles in
the drawing's front view; and where its back, front plate and front tab land against the drawing's 98.7 and 137.5.
Frames as in weg_cwbs12.py; the BFB-22's file has the contactor file's axes (X up the height, Y out, Z across).
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from .weg_cwbs12 import RAIL_YD, SEAT_XD, extent, in_box, segments, silhouette

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out" / "weg_bfb22.json"
PX = 20.0                   # px per mm for the silhouettes
FRONT_Z = 101.15            # din z of the contactor STEP's front face, behind the 2.5 mm cover a fitted block replaces
BODY_XD = 98.7              # the drawing's dimension to the block's back
X0_FIT = 101.5              # silhouettes compared from here forward: in front of the body, where the block is alone


def main(overlay=False):
    import cadquery as cq                                                   # noqa: PLC0415
    import cv2                                                              # noqa: PLC0415
    import pymupdf                                                          # noqa: PLC0415
    from scipy.optimize import minimize                                     # noqa: PLC0415

    from ..vendor_cad import FILES, path, sha256                           # noqa: PLC0415
    from .sources import fetch                                              # noqa: PLC0415

    pg = pymupdf.open(fetch("weg_drawing"))[0]
    S = segments(pg)
    side, front = in_box(S, 300, 520, 280, 420), in_box(S, 560, 720, 280, 420)
    es, ef = extent(side), extent(front)
    k = float(np.mean([(es[1] - es[0]) / 137.5, (es[3] - es[2]) / 78.4, (ef[1] - ef[0]) / 44.8]))
    sil0, px, pad = silhouette(side, es, k, px=PX)
    sil = np.zeros((sil0.shape[0], sil0.shape[1] + int(6 * px)), np.uint8)   # room past 137.5 for the STEP's tab
    sil[:, :sil0.shape[1]] = sil0
    H, W = sil.shape

    step = path("BFB-22.STEP")
    if not (step.exists() and sha256(step) == FILES["BFB-22.STEP"]["sha256"]):
        raise SystemExit("BFB-22.STEP is not in the cache: run python -m vendor.electronics.fetch_vendor")
    sols = sorted(cq.importers.importStep(str(step)).solids().vals(), key=lambda s: -s.Volume())
    tris = []
    for so in sols:
        v, t = so.tessellate(0.05, 0.3)
        P = np.array([(p.x, p.y, p.z) for p in v])
        tris += [P[list(f)] for f in t]
    T = np.array(tris)

    def render(du, dv, flip):
        img = np.zeros((H, W), np.uint8)
        u = T[:, :, 1] + du                                                 # x_d, the depth
        v = (-T[:, :, 0] if flip else T[:, :, 0]) + dv                      # y_d, down from the top
        for p in np.round(np.stack([(u * px + pad) * 4, (v * px + pad) * 4], -1)).astype(np.int32):
            cv2.fillConvexPoly(img, p, 255, shift=2)
        return img

    def iou(img, x0):
        c = int(round(x0 * px)) + pad
        a, b = sil[:, c:] > 0, img[:, c:] > 0
        return float((a & b).sum() / (a | b).sum())

    side_fit, imgs = {}, {}
    for flip in (False, True):
        dv0 = 39.3
        du0 = max(np.arange(104.0, 116.01, 0.5), key=lambda du: iou(render(du, dv0, flip), X0_FIT))
        r = minimize(lambda q: 1.0 - iou(render(q[0], q[1], flip), X0_FIT), [du0, dv0], method="Nelder-Mead",
                     options=dict(xatol=0.02, fatol=1e-5, initial_simplex=[[du0, dv0], [du0 + 0.5, dv0], [du0, dv0 + 0.5]]))
        img = render(r.x[0], r.x[1], flip)
        imgs[flip] = img
        side_fit["mirrored top to bottom" if flip else "as the file"] = dict(
            du=round(float(r.x[0]), 3), dv=round(float(r.x[1]), 3), iou_from_101_5=round(1.0 - float(r.fun), 4),
            iou_from_98_7=round(iou(img, BODY_XD), 4))
    best = side_fit["as the file"]
    du, dv = best["du"], best["dv"]

    # the BFB-22's own features (file frame)
    y_back = sols[0].BoundingBox().ymin                                     # the housing's back, its seat
    ymaxes = sorted({round(s.BoundingBox().ymax, 2) for s in sols}, reverse=True)
    y_tab, y_plate = ymaxes[0], ymaxes[1]                                   # the front tab, the front plate
    allc = cq.Compound.makeCompound(sols)
    tab = allc.intersect(cq.Solid.makeBox(60.0, 10.0, 60.0, cq.Vector(-30.0, y_plate + 0.05, -30.0))).BoundingBox()
    vols = np.array([s.Volume() for s in sols])
    mode = float(np.median([v for v in vols if 100.0 < v < 200.0]))
    screws = [s for s in sols if abs(s.Volume() - mode) < 0.5]
    sc = np.array([((b.xmin + b.xmax) / 2, (b.zmin + b.zmax) / 2, b.ymax, b.xlen) for b in (s.BoundingBox() for s in screws)])

    # the drawing's front view: the block's 8 screw circles (weg_cwbs12.py's Hough circles, din x, y)
    fv = json.loads((HERE / "out" / "weg_cwbs12.json").read_text())["screws_front_view"]
    dr = np.array([(x, y) for x, y, d in fv if abs(y) < 16.0 and 4.0 < d < 5.5])
    # din x = cx - Z, y = cy - X (the contactor file's rotation); pair each STEP screw with the nearest circle
    cx0, cy0 = 22.4, RAIL_YD - dv
    pm = np.stack([cx0 - sc[:, 1], cy0 - sc[:, 0]], 1)
    pair = [int(np.argmin(((dr - p) ** 2).sum(1))) for p in pm]
    off = (dr[pair] - pm).mean(0)
    cx, cy = cx0 + off[0], cy0 + off[1]
    res_xy = dr[pair] - np.stack([cx - sc[:, 1], cy - sc[:, 0]], 1)
    rr = np.hypot(res_xy[:, 0], res_xy[:, 1])

    tz_fit = du + 7.5 - SEAT_XD                                             # din z = x_d + 2.5
    tz = FRONT_Z - y_back                                                   # seated on the contactor's front face
    out = dict(
        source="AutomationDirect STEP BFB-22.STEP (WEG BFB-22, SolidWorks 2019, 2020-08-11) and 2D drawing bfb-22.pdf; "
               "AutomationDirect 2D drawing CWBS12-33-30C03.pdf (9/23/2025); WEG CWBS catalog 50070878, p. 21",
        scale_pt_per_mm=round(k, 5), px_per_mm=PX,
        step_bbox=[round(v, 2) for v in (allc.BoundingBox().xlen, allc.BoundingBox().ylen, allc.BoundingBox().zlen)],
        side_fit=side_fit,
        side_fit_note="the BFB-22's silhouette projected along its width against the drawing's side view, compared "
                      "from x_d 101.5 (in front of the contactor's body) and from the block's dimensioned back, 98.7",
        seat_xd_fitted=round(y_back + du, 2), seat_xd_drawing=BODY_XD,
        front_plate_xd=round(y_plate + du, 2), front_xd_drawing=137.5, tab_front_xd=round(y_tab + du, 2),
        tab=dict(depth=round(y_tab - y_plate, 2), din_x=[round(cx - tab.zmax, 2), round(cx - tab.zmin, 2)],
                 din_y=[round(cy - tab.xmax, 2), round(cy - tab.xmin, 2)]),
        screws=dict(n=len(screws), head_dia=round(float(np.median(sc[:, 3])), 2),
                    top_below_plate=round(float(y_plate - np.median(sc[:, 2])), 2),
                    vs_drawing_mm=dict(median=round(float(np.median(rr)), 3), max=round(float(rr.max()), 3)),
                    pitch_along_rail=sorted({round(float(v), 2) for v in np.diff(np.unique(np.round(sc[:, 1], 2)))}),
                    rows_apart=round(float(np.ptp(sc[:, 0])), 2)),
        placement=dict(R="x = cx - Z, y = cy - X, z = Y + tz (the contactor file's rotation)", cx=round(float(cx), 3),
                       cy=round(float(cy), 3), cy_side_fit=round(RAIL_YD - dv, 3), tz=round(tz, 3),
                       tz_side_fit=round(tz_fit, 3), note="tz seats the housing's back on the contactor STEP's front "
                       "face (z 101.15); the side fit puts it %.2f further out" % (tz_fit - tz)),
        depths=dict(seat_to_plate=round(y_plate - y_back, 2), seat_to_tab=round(y_tab - y_back, 2),
                    drawing_block=round(137.5 - BODY_XD, 2), weg_catalog_block=40.5,
                    overall_to_plate=round(y_plate + tz - (7.5 - SEAT_XD), 2), overall_to_tab=round(y_tab + tz - (7.5 - SEAT_XD), 2),
                    overall_drawing=137.5, overall_weg_catalog_dc=139.2),
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    if overlay:
        a = int(85 * px) + pad
        im = np.dstack([np.zeros_like(sil), sil, imgs[False]])[:, a:]
        cv2.imwrite("/tmp/weg_bfb22_side.png", im)


if __name__ == "__main__":
    main(overlay="--overlay" in sys.argv)
