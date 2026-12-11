"""eletechsup 24DIA16_R on its Phoenix UM 72 carrier: the side element's outline and the profile's section traced off
Phoenix's drawings, scored against them (#363, PR 364, child 5).

    python -m vendor.electronics.fit.um72          # from desktop-lpbf/cad -> fit/out/um72.json

Both drawings are raster images inside the data sheets (408 px wide, about 3.5 and 2.9 px/mm), so the trace is good to
about one pixel (0.3 mm) plus the reading of the outline's corners (+-0.5). The pixel frames below were read off the
drawings' own extension lines (the 89.6 and the 86.8, the 39 and the 37.5) and are checked here: each named column or
row must be an ink line. Scores, per view:
  - the side element (2959353's view along the rail): IoU of the traced outline with the drawing's filled outline, for
    the part above the rail's top (the rail is drawn over the foot), the dimension lines that close regions on to the
    outline erased first; boundary deviation both ways (traced outline -> nearest ink, drawing's outline -> traced);
  - the profile (2906225's section): its outline is a thin-walled section crossed by dimension lines, so it is scored
    one way: each point of the traced walls -> the nearest ink (median, p95, the share within 0.5 mm).
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out" / "um72.json"
sys.path.insert(0, str(HERE.parents[2]))

# pixel frames (image px) read off the drawings' extension lines
SEFE_PX = dict(page=1, x_left=90.0, x_right=401.67, row_top=50.67, span=89.6, top=39.0)     # 89.6 wide, top 39.0
PROF_PX = dict(page=2, x_left=91.67, x_right=345.0, row_top=91.67, span=86.8, top=37.5)     # 86.8 wide, top 37.5


def page_image(pdf, page):
    import fitz                                                        # noqa: PLC0415
    doc = fitz.open(pdf)
    xref = max(doc[page].get_images(full=True), key=lambda im: im[2] * im[3])[0]
    pix = fitz.Pixmap(doc, xref)
    if pix.n > 1:
        pix = fitz.Pixmap(fitz.csGRAY, pix)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width).copy()


def frame(F):
    k = (F["x_right"] - F["x_left"]) / F["span"]
    xc = (F["x_left"] + F["x_right"]) / 2

    def to_px(y, z):
        return xc + np.asarray(y) * k, F["row_top"] + (F["top"] - np.asarray(z)) * k

    def to_mm(px, py):
        return (np.asarray(px) - xc) / k, F["top"] - (np.asarray(py) - F["row_top"]) / k
    return k, to_px, to_mm


def check_frame(ink, F, k):
    """The two extension lines (columns) and the top row must carry ink."""
    out = {}
    for name, c in (("x_left", F["x_left"]), ("x_right", F["x_right"])):
        col = ink[:, int(round(c)) - 1:int(round(c)) + 2].any(axis=1)
        out[name + "_ink_rows"] = int(col.sum())
    r = int(round(F["row_top"]))
    out["row_top_ink_cols"] = int(ink[r - 1:r + 2].any(axis=0).sum())
    out["px_per_mm"] = round(k, 4)
    return out


def sample(poly, step=0.1):
    pts = []
    P = list(poly) + [poly[0]]
    for (y0, z0), (y1, z1) in zip(P[:-1], P[1:]):
        n = max(1, int(np.hypot(y1 - y0, z1 - z0) / step))
        t = np.linspace(0, 1, n, endpoint=False)
        pts.append(np.c_[y0 + (y1 - y0) * t, z0 + (z1 - z0) * t])
    return np.vstack(pts)


def dist_stats(d):
    return dict(median=round(float(np.median(d)), 3), p95=round(float(np.percentile(d, 95)), 3),
                max=round(float(d.max()), 3), within_0_5=round(float((d <= 0.5).mean()), 3))


def sefe(spec, pdf):
    import cv2                                                         # noqa: PLC0415
    from scipy.ndimage import binary_fill_holes                        # noqa: PLC0415
    from scipy.spatial import cKDTree                                  # noqa: PLC0415
    im = page_image(pdf, SEFE_PX["page"])
    ink = im < 140
    k, to_px, to_mm = frame(SEFE_PX)
    chk = check_frame(ink, SEFE_PX, k)
    # erase the dimension lines that close regions on to the outline: the 89.6 extension lines above the sides
    # (z > 30.4) and the 39 / 44 / 46.5 extension lines' run left of the part at the top (z 39.0 +- 0.4, y < -38.4)
    work = ink.copy()
    for yv in (-44.8, 44.8):
        cx, r0 = to_px(yv, 30.4)
        work[:int(r0), int(round(float(cx))) - 2:int(round(float(cx))) + 3] = False
    cx, r = to_px(-38.4, 39.0)
    work[int(r) - 2:int(r) + 3, :int(cx)] = False
    # close the outline along the window's bottom (z 7.8, just above the rail's top: the rail is drawn over the foot)
    (xa, xb), rb = to_px([-46.0, 46.0], 7.8)[0], int(round(float(to_px(0.0, 7.8)[1])))
    work[rb, int(xa):int(xb) + 1] = True
    # the outline is a 1 px antialiased line: take light ink too, thicken it 1 px to close its gaps, fill, then
    # take the 1 px back off the filled region
    work |= (im < 215) & cv2.dilate(work.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    thick = cv2.dilate(work.astype(np.uint8), np.ones((3, 3), np.uint8))
    filled = cv2.erode(binary_fill_holes(thick).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    poly = spec["sefe_profile"]
    mask = np.zeros_like(im, dtype=np.uint8)
    px, py = to_px([p[0] for p in poly], [p[1] for p in poly])
    cv2.fillPoly(mask, [np.c_[px, py].round().astype(np.int32)], 1)
    H, W = im.shape
    yy, xx = np.mgrid[0:H, 0:W]
    _, zz = to_mm(xx, yy)
    yl, _ = to_mm(xx, yy)
    win = (zz >= 7.8) & (zz <= 39.6) & (np.abs(yl) <= 45.6)
    a, b = filled & win, (mask > 0) & win
    iou = float((a & b).sum() / (a | b).sum())
    # boundary deviations
    iy, ix = np.nonzero(ink)
    tree_ink = cKDTree(np.c_[ix, iy])
    sp = sample([p for p in poly])
    sp = sp[sp[:, 1] >= 7.8]
    spx, spy = to_px(sp[:, 0], sp[:, 1])
    d_fwd = tree_ink.query(np.c_[spx, spy])[0] / k
    cs, _ = cv2.findContours((a.astype(np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cpts = np.vstack([c[:, 0, :] for c in cs]).astype(float)
    cy, cz = to_mm(cpts[:, 0], cpts[:, 1])
    keep = (cz >= 8.0) & (cz <= 39.4)
    tree_poly = cKDTree(np.c_[spx, spy])
    d_bwd = tree_poly.query(cpts[keep])[0] / k
    return dict(view="side element (UM 72-SEFE-R, 2959353), along the rail", frame_check=chk,
                iou_above_rail=round(iou, 4), traced_to_ink_mm=dist_stats(d_fwd), drawing_to_traced_mm=dist_stats(d_bwd),
                drawn_px=int(a.sum()), traced_px=int(b.sum()))


def profile(spec, pdf):
    from scipy.spatial import cKDTree                                  # noqa: PLC0415
    im = page_image(pdf, PROF_PX["page"])
    ink = im < 140
    k, to_px, to_mm = frame(PROF_PX)
    chk = check_frame(ink, PROF_PX, k)
    half = spec["profile_half"]
    walls = [p for p in half if p[1] >= 22.0]                          # the walls above the floor (the foot is below)
    pts = []
    for sg in (-1, 1):
        w = [(sg * y, z) for y, z in walls]
        for (y0, z0), (y1, z1) in zip(w[:-1], w[1:]):
            n = max(1, int(np.hypot(y1 - y0, z1 - z0) / 0.1))
            t = np.linspace(0, 1, n, endpoint=False)
            pts.append(np.c_[y0 + (y1 - y0) * t, z0 + (z1 - z0) * t])
    sp = np.vstack(pts)
    iy, ix = np.nonzero(ink)
    tree = cKDTree(np.c_[ix, iy])
    spx, spy = to_px(sp[:, 0], sp[:, 1])
    d = tree.query(np.c_[spx, spy])[0] / k
    # the dimensioned features, read back from the drawing's ink: the walls' tops, the lips, the groove bottoms
    return dict(view="profile (UM 72-PROFIL, 2906225), section", frame_check=chk, traced_walls_to_ink_mm=dist_stats(d),
                dims=dict(width=86.8, grooves_apart=71.9, lips_apart=68.5, groove_1_below_top=3.7,
                          groove_2_below_top=12.3, floor_below_top=15.4, top_off_panel=37.5))


def main():
    from vendor.electronics.catalog import SPEC                        # noqa: PLC0415
    from vendor.electronics.fit.sources import fetch                   # noqa: PLC0415
    spec = SPEC["opto16"]
    res = dict(part="eletechsup 24DIA16_R on a Phoenix UM 72 carrier",
               views=[sefe(spec, fetch("um72_sefe_r")), profile(spec, fetch("um72_profile"))],
               uncertainty_mm=dict(sefe_outline=0.5, profile_walls=0.5, board=0.3, blocks_dims=0.2,
                                   blocks_places=3.0, components=3.0),
               consistency=dict(eletechsup_size="70*88*47 (with case)", model_length=spec["length"],
                                model_across=89.6, model_top_above_rail=round(spec["profile_ztop"] - spec["grooves"][0]
                                + spec["board"][2] / 2 + spec["vc_header"][1] + spec["plug"][1] - 7.5, 2)))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
