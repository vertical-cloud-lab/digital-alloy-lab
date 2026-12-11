"""WEG CWBS12-33-30C03 (K1, K2): the finished model against all three views of AutomationDirect's 2D drawing, and its
four panel holes against the drawing's back view and the STEP (#363, PR 364, child 5).

    python -m vendor.electronics.fit.weg_views        # from desktop-lpbf/cad -> fit/out/weg_views.json (about 1 min)

fit/weg_cwbs12.py traced the side view and fit/weg_bfb22.py placed the front block. This script compares the finished
model, din.weg_contactor(), with every view as a silhouette, in both forms: the makers' solids (both AutomationDirect
STEPs cached) and the drawn model (vendor_cad.ENABLED off). The drawing is third-angle: the back view (left of the side
view) and the front view (right of it) share the side view's rows, so their height is fixed by the side view's rail
(the "35mm DIN RAIL" extension lines, fit/weg_cwbs12.RAIL_YD) and only the sideways shift is fitted. A second fit frees
the height too, as a check. Silhouettes at 20 px/mm: the drawing's outline filled from outside after a 0.45 mm opening
(dimension and extension lines go), the model's triangles filled. Reported: IoU, the distance between the two outlines
(median, p95, max) and the shifts. The holes: the circles in the back view (Hough on a 40 px/mm raster) against the
STEP's 4.5 mm bores and the drawn model's.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

from .weg_cwbs12 import DIMS, RAIL_YD, SEAT_XD, extent, in_box, segments, silhouette

OUT = pathlib.Path(__file__).resolve().parent / "out" / "weg_views.json"
PX = 20.0                                          # px per mm
PAD = 20
BOXES = dict(back=(90, 180, 280, 420), side=(300, 520, 280, 420), front=(560, 720, 280, 420))   # PDF pt


def model_tris(it):
    """Every body's triangles in din.py's frame (mm)."""
    out = []
    for _n, sh, _c in it.bodies:
        for so in sh.Solids():
            v, t = so.tessellate(0.05, 0.2)
            out.append((np.array([(p.x, p.y, p.z) for p in v]), np.array(t, dtype=np.int64)))
    return out


def fill(tris, uv_of, shape):
    import cv2                                                                  # noqa: PLC0415
    img = np.zeros(shape, np.uint8)
    for P, T in tris:
        uv = np.round(uv_of(P) * 4).astype(np.int32)
        for tri in uv[T]:                     # one at a time: fillPoly on a list cancels overlaps
            cv2.fillConvexPoly(img, tri, 1, lineType=cv2.LINE_8, shift=2)
    return img.astype(bool)


def outline_dist(a, b):
    import cv2                                                                  # noqa: PLC0415
    from scipy.spatial import cKDTree                                           # noqa: PLC0415

    def c(m):
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        return max(cs, key=cv2.contourArea)[:, 0, :].astype(float)
    A, B = c(a), c(b)
    d = np.concatenate([cKDTree(B).query(A)[0], cKDTree(A).query(B)[0]]) / PX
    return dict(median=round(float(np.median(d)), 3), p95=round(float(np.percentile(d, 95)), 3),
                max=round(float(d.max()), 3))


def best_shift(a, b, lim_mm=4.0, free_v=False):
    """The integer shift (du, dv) of b that maximizes IoU with a, |du|, |dv| <= lim; dv = 0 unless free_v."""
    from scipy.signal import fftconvolve                                        # noqa: PLC0415
    A, B = a.astype(np.float32), b.astype(np.float32)
    cc = fftconvolve(A, B[::-1, ::-1], mode="full")             # cc[i, j]: overlap with b shifted by (i-H+1, j-W+1)
    H, W = B.shape
    L = int(lim_mm * PX)
    vs = range(-L, L + 1) if free_v else (0,)
    best = None
    for dv in vs:
        row = cc[dv + H - 1, W - 1 - L:W + L]
        j = int(np.argmax(row))
        inter = float(row[j])
        if best is None or inter > best[0]:
            best = (inter, j - L, dv)
    return best[1], best[2]


def shifted(b, du, dv):
    out = np.zeros_like(b)
    H, W = b.shape
    ys, ye = max(0, dv), min(H, H + dv)
    xs, xe = max(0, du), min(W, W + du)
    out[ys:ye, xs:xe] = b[ys - dv:ye - dv, xs - du:xe - du]
    return out


def iou(a, b):
    return float((a & b).sum() / (a | b).sum())


def compare(name, sil_d, tris, uv_of, mirror_note):
    from scipy.ndimage import binary_fill_holes                                 # noqa: PLC0415
    m = binary_fill_holes(fill(tris, uv_of, sil_d.shape))
    du, _ = best_shift(sil_d, m)
    fixed = shifted(m, du, 0)
    du2, dv2 = best_shift(sil_d, m, free_v=True)
    free = shifted(m, du2, dv2)
    return dict(view=name, orientation=mirror_note, iou=round(iou(sil_d, fixed), 4), outline_mm=outline_dist(sil_d, fixed),
                sideways_shift_mm=round(du / PX, 2),
                height_free=dict(iou=round(iou(sil_d, free), 4), shift_mm=[round(du2 / PX, 2), round(dv2 / PX, 2)]))


def step_bores(it, r=2.25, tol=0.2):
    """Centers (x, y) of the cylindrical faces of radius r +- tol whose axes run along z (the panel holes)."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface                             # noqa: PLC0415
    from OCP.GeomAbs import GeomAbs_Cylinder                                     # noqa: PLC0415
    pts = []
    for n, sh, _c in it.bodies:
        if "block" in n or "screw" in n:
            continue
        for f in sh.Faces():
            ad = BRepAdaptor_Surface(f.wrapped)
            if ad.GetType() != GeomAbs_Cylinder:
                continue
            cy = ad.Cylinder()
            d = cy.Axis().Direction()
            if abs(cy.Radius() - r) > tol or abs(abs(d.Z()) - 1.0) > 1e-3:
                continue
            p = cy.Location()
            pts.append((p.X(), p.Y(), cy.Radius()))
    groups = []
    for x, y, rr in pts:
        for g in groups:
            if abs(g[0][0] - x) < 0.5 and abs(g[0][1] - y) < 0.5:
                g.append((x, y, rr))
                break
        else:
            groups.append([(x, y, rr)])
    return sorted([(round(float(np.mean([p[0] for p in g])), 2), round(float(np.mean([p[1] for p in g])), 2),
                    round(float(2 * np.mean([p[2] for p in g])), 2)) for g in groups], key=lambda t: (-t[1], t[0]))


def main():
    import cv2                                                                  # noqa: PLC0415
    import pymupdf                                                              # noqa: PLC0415
    from scipy.ndimage import binary_fill_holes                                 # noqa: PLC0415

    from .. import din, vendor_cad                                              # noqa: PLC0415
    from ..catalog import SPEC                                                  # noqa: PLC0415
    from .sources import fetch                                                  # noqa: PLC0415

    pg = pymupdf.open(fetch("weg_drawing"))[0]
    S = segments(pg)
    V = {k: in_box(S, *b) for k, b in BOXES.items()}
    es = extent(V["side"])
    k0 = (es[1] - es[0]) / DIMS["depth"]
    # the back view's "4X dia. 0.18" leader ends in an open arrowhead above its top left corner: keep to the rows
    # below the side view's top (less 0.5 mm), which the back (78.0 tall against 78.4) lies within
    V["back"] = in_box(S, BOXES["back"][0], BOXES["back"][1], es[2] - 0.5 * k0, BOXES["back"][3])
    E = {k: extent(v) for k, v in V.items()}
    ef = E["front"]
    obs = [(es[1] - es[0], DIMS["depth"]), (es[3] - es[2], DIMS["height"]), (ef[1] - ef[0], DIMS["width"])]
    k = float(np.mean([p / d for p, d in obs]))                                 # pt per mm, as fit/weg_cwbs12.py
    res = dict(source="AutomationDirect 2D drawing CWBS12-33-30C03.pdf (9/23/2025): back, side and front views",
               scale_pt_per_mm=round(k, 5), px_per_mm=PX,
               view_extents_mm={kk: [round((e[1] - e[0]) / k, 2), round((e[3] - e[2]) / k, 2)] for kk, e in E.items()},
               rows_vs_side_view_top_mm={kk: round((e[2] - es[2]) / k, 2) for kk, e in E.items()})
    # the drawing's silhouettes, each on a raster whose rows are the side view's (w: mm down from its top)
    sil = {}
    for kk, v in V.items():
        e = (E[kk][0], E[kk][1], es[2] - 2 * k, max(E[kk][3], es[3]) + 2 * k)
        s_, _px, _pad = silhouette(v, e, k, px=PX, pad=PAD)
        sil[kk] = (binary_fill_holes(s_ > 0), e)
    forms = {}
    back_shift, back_mirror = None, True
    for form, enabled in (("makers' solids (both STEPs cached)", True), ("drawn (DAL_VENDOR_CAD=0)", False)):
        vendor_cad.ENABLED = enabled
        it = din.weg_contactor()
        if enabled and it.meta.get("grade") != "A":
            forms[form] = "not cached: run python -m vendor.electronics.fetch_vendor"
            continue
        tris = model_tris(it)
        rows = []
        for kk, (sd, e) in sil.items():
            top = (e[2] - es[2]) / k                                            # the raster's row 0, mm below the side view's top

            def w_of(P, top=top):
                return (RAIL_YD - P[:, 1] - top) * PX + PAD
            if kk == "side":
                # depth across (the feet at the left), as fit/weg_cwbs12.py: x_d = z - (7.5 - SEAT_XD)
                def uv_of(P, w_of=w_of):
                    return np.ascontiguousarray(np.stack([(P[:, 2] - (7.5 - SEAT_XD)) * PX + PAD, w_of(P)], 1))
                rows.append(compare(kk, sd, tris, uv_of, "depth to the right, the feet at x_d 0 (fit/weg_cwbs12.py)"))
                continue
            cand = []
            for sgn, note in ((1.0, "x to the right"), (-1.0, "x to the left (mirrored)")):
                def uv_of(P, sgn=sgn, w_of=w_of):
                    u = sgn * (P[:, 0] - 22.4) + (E[kk][1] - E[kk][0]) / k / 2
                    return np.ascontiguousarray(np.stack([u * PX + PAD, w_of(P)], 1))
                cand.append(compare(kk, sd, tris, uv_of, note))
            if abs(cand[0]["iou"] - cand[1]["iou"]) < 5e-4:        # a mirror-symmetric silhouette: third-angle's
                best, other = (cand[1], cand[0]) if kk == "back" else (cand[0], cand[1])
                best["orientation_note"] = ("the silhouette is mirror-symmetric (both ways within 0.0005 IoU), so "
                                            "this is third-angle projection's: the back seen from behind")
                if kk == "front":
                    best["orientation_note"] = best["orientation_note"].replace("the back seen from behind",
                                                                                "the front seen from the front")
            else:
                best, other = sorted(cand, key=lambda r: -r["iou"])
            best["other_orientation_iou"] = other["iou"]
            rows.append(best)
        bk = next(r for r in rows if r["view"] == "back")
        if enabled or back_shift is None:
            back_shift, back_mirror = bk["sideways_shift_mm"], bk["orientation"].startswith("x to the left")
        bores = step_bores(it) if enabled else None
        forms[form] = dict(views=rows, **({"step_bores_din_xy_d": bores} if bores is not None else {}))
    vendor_cad.ENABLED = True
    res["model"] = forms
    # the back view's holes (Hough, 40 px/mm), in din y (the rows) and x (centered on the view, mirrored: seen from behind)
    eb = E["back"]
    px2 = 40.0
    mat = pymupdf.Matrix(px2 / k, px2 / k)
    pix = pg.get_pixmap(matrix=mat, clip=pymupdf.Rect(eb[0] - 2, eb[2] - 2, eb[1] + 2, eb[3] + 2))
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, 0].copy()
    off = 2 * px2 / k
    cir = cv2.HoughCircles(255 - img, cv2.HOUGH_GRADIENT, dp=1, minDist=60, param1=80, param2=25, minRadius=70,
                           maxRadius=110)
    # each circle's diameter and center from the vector drawing, whose circles are polylines (all 13,805 items are
    # lines): their vertices within 3.5 mm of the Hough center, grouped by radius, the group nearest 2.25 fitted
    ends = np.array([(p_.x, p_.y) for d in pg.get_drawings() for it_ in d["items"] if it_[0] == "l"
                     for p_ in (it_[1], it_[2])])
    wb = (eb[1] - eb[0]) / k
    holes = []
    for u, v, _r in (cir[0] if cir is not None else []):
        cx, cy = eb[0] - 2 + u / px2 * k, eb[2] - 2 + v / px2 * k          # page pt
        dd = np.hypot(ends[:, 0] - cx, ends[:, 1] - cy) / k
        near = ends[(dd > 1.2) & (dd < 3.5)]
        if len(near) < 3:
            continue
        rr = np.hypot(near[:, 0] - cx, near[:, 1] - cy) / k
        best = None
        for r0 in np.unique(np.round(rr, 1)):                                 # the radius group nearest 2.25
            g = near[np.abs(rr - r0) < 0.06]
            if len(g) >= 3 and (best is None or abs(r0 - 2.25) < abs(best[0] - 2.25)):
                best = (r0, g)
        if best is None:
            continue
        g = best[1]
        A_ = np.c_[2 * g[:, 0], 2 * g[:, 1], np.ones(len(g))]               # least-squares circle (Kasa)
        sol = np.linalg.lstsq(A_, (g ** 2).sum(1), rcond=None)[0]
        ux, uy = sol[0], sol[1]
        rad = float(np.sqrt(sol[2] + ux ** 2 + uy ** 2)) / k
        u_mm = (ux - eb[0]) / k                                               # from the view's left extent
        x = 22.4 - (u_mm - wb / 2 - back_shift) if back_mirror else 22.4 + (u_mm - wb / 2 - back_shift)
        holes.append((round(float(x), 2), round(float(RAIL_YD - (uy - es[2]) / k), 2), round(2 * rad, 2), len(g)))
    holes.sort(key=lambda t: (-t[1], t[0]))
    s = SPEC["contactor"]
    res["holes"] = dict(
        drawing_back_view=holes,
        drawing_note="(x, y, dia., vertices fitted): y from the side view's rail (third-angle rows); x from the back "
                     "view's middle, moved by its fitted sideways shift (the makers' solids), so the pattern's middle "
                     "is the model's by construction and only the spacing tests it",
        drawn_model=[list(h) + [s["hole_d"]] for h in s["holes"]],
        dimensioned=dict(spacing=list(DIMS["holes"]), dia=DIMS["hole_d"]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
