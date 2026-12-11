"""Zaber PS14S-48V37 (EDAC EA1170 housing): the model against the four views of Wall Industries' DTEA1170 drawing
(#363, PR 364, child 5).

    python -m vendor.electronics.fit.zaber_views      # from desktop-lpbf/cad -> fit/out/zaber_views.json (seconds)

The drawing (sources "wall_dtea1170_drawing") is a 917 x 593 raster with four views of the housing: the top (the
grooves and the LED), the C14 end, the side and the bottom (the feet and the label). catalog.SPEC["ps14s"] was read
off it, so this checks the transcription, at the raster's resolution (about 0.6 mm a pixel). Each view's housing is
the drawing's ink closed and filled from outside within a crop that cuts the cords and dimension lines off, then
opened by 3 px. The model's housing (body, feet, label, LED: no cords, plug, boot or pins) is projected at the
drawing's scale, flipped whichever way fits better, and slid to the best IoU (a translation only). Reported per view:
IoU, the distance between the two outlines (median, p95, max, mm) and the extents.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

OUT = pathlib.Path(__file__).resolve().parent / "out" / "zaber_views.json"
K = 1.637                       # px per mm: the drawing's 179 dimension over the top view's length (as fit/zaber_ps14s.py)
# crops (px: x0, x1, y0, y1), each inside the dimension lines and short of the cords; the projection's axes
# (model axis, sign) for the drawing's right and down
VIEWS = dict(
    top=dict(crop=(57, 357, 80, 198), right=(0, 1), down=(1, 1)),
    c14_end=dict(crop=(52, 175, 283, 364), right=(1, 1), down=(2, -1)),
    side=dict(crop=(188, 492, 283, 364), right=(0, 1), down=(2, -1)),
    bottom=dict(crop=(57, 357, 449, 568), right=(0, 1), down=(1, -1)),
)
HOUSING = ("body", "feet", "label", "LED")


def drawing_mask(im, crop):
    import cv2                                                                  # noqa: PLC0415
    x0, x1, y0, y1 = crop
    d = (im[y0:y1, x0:x1] < 200).astype(np.uint8)
    d = cv2.morphologyEx(d, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    pad = np.pad(d, 1)
    ff = pad.copy()
    cv2.floodFill(ff, np.zeros((ff.shape[0] + 2, ff.shape[1] + 2), np.uint8), (0, 0), 2)
    inside = (ff != 2)[1:-1, 1:-1]
    inside = cv2.morphologyEx(inside.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inside.astype(np.uint8))
    return lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])) if n > 1 else inside


def model_mask(tris, right, down, flip, shape, margin=6):
    import cv2                                                                  # noqa: PLC0415
    (ia, sa), (ib, sb) = right, down
    sb = sb * (-1 if flip else 1)
    allp = np.concatenate([P for P, _ in tris])
    u0, v0 = (sa * allp[:, ia]).min(), (sb * allp[:, ib]).min()
    img = np.zeros(shape, np.uint8)
    for P, T in tris:
        uv = np.stack([(sa * P[:, ia] - u0) * K + margin, (sb * P[:, ib] - v0) * K + margin], 1)
        uv = np.round(uv * 4).astype(np.int32)
        for tri in uv[T]:
            cv2.fillConvexPoly(img, tri, 1, lineType=cv2.LINE_8, shift=2)
    return img.astype(bool)


def best_fit(a, b, lim=25):
    from scipy.signal import fftconvolve                                        # noqa: PLC0415
    cc = fftconvolve(a.astype(np.float32), b[::-1, ::-1].astype(np.float32), mode="full")
    H, W = b.shape
    win = cc[H - 1 - lim:H + lim, W - 1 - lim:W + lim]
    i, j = np.unravel_index(int(np.argmax(win)), win.shape)
    dv, du = i - lim, j - lim
    out = np.zeros_like(b)
    out[max(0, dv):min(H, H + dv), max(0, du):min(W, W + du)] = \
        b[max(0, -dv):min(H, H - dv), max(0, -du):min(W, W - du)]
    return out, (int(du), int(dv))


def outline_mm(a, b):
    import cv2                                                                  # noqa: PLC0415
    from scipy.spatial import cKDTree                                           # noqa: PLC0415

    def c(m):
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        return max(cs, key=cv2.contourArea)[:, 0, :].astype(float)
    A, B = c(a), c(b)
    d = np.concatenate([cKDTree(B).query(A)[0], cKDTree(A).query(B)[0]]) / K
    return dict(median=round(float(np.median(d)), 2), p95=round(float(np.percentile(d, 95)), 2), max=round(float(d.max()), 2))


def main():
    import cv2                                                                  # noqa: PLC0415

    from ..supplies import desktop_brick                                        # noqa: PLC0415
    from .sources import fetch                                                  # noqa: PLC0415
    im = cv2.imread(str(fetch("wall_dtea1170_drawing")), cv2.IMREAD_GRAYSCALE)
    it = desktop_brick("ps14s")
    tris = []
    for n, sh, _c in it.bodies:
        if n in HOUSING:
            for so in sh.Solids():
                v, t = so.tessellate(0.1, 0.3)
                tris.append((np.array([(p.x, p.y, p.z) for p in v]), np.array(t, dtype=np.int64)))
    rows = {}
    for name, vw in VIEWS.items():
        a = drawing_mask(im, vw["crop"])
        ys, xs = np.nonzero(a)
        cands = []
        for flip in (False, True):
            b = model_mask(tris, vw["right"], vw["down"], flip, a.shape)
            bb, shift = best_fit(a, b)
            iou = float((a & bb).sum() / (a | bb).sum())
            cands.append((iou, flip, bb, shift))
        iou, flip, bb, shift = max(cands, key=lambda c: c[0])
        ym, xm = np.nonzero(bb)
        rows[name] = dict(iou=round(iou, 4), other_flip_iou=round(min(c[0] for c in cands), 4),
                          outline_mm=outline_mm(a, bb),
                          drawing_extent_mm=[round((xs.max() - xs.min() + 1) / K, 1), round((ys.max() - ys.min() + 1) / K, 1)],
                          model_extent_mm=[round((xm.max() - xm.min() + 1) / K, 1), round((ym.max() - ym.min() + 1) / K, 1)],
                          flipped=flip, shift_px=list(shift))
    res = dict(source="Wall Industries DTEA1170 mechanical drawing (2015-10-07), 917 x 593 px", px_per_mm=K,
               model="supplies.desktop_brick('ps14s'): body, feet, label and LED (no cords, plug, boot or pins)",
               views=rows,
               note="the drawing was the model's source, so this tests the transcription at about 0.6 mm a pixel; "
                    "a crop's cut through the cords' exits and the 0.6 mm pixels bound the IoU")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
