"""Dell Pro Tower QCT1250: the model rendered against Dell's front, back and top views (#363, PR 364, child 6).

    xvfb-run -a python -m vendor.electronics.fit.dell_views     # from desktop-lpbf/cad -> fit/out/dell_views.json
                                                                # overlays in /tmp/dell_views_<view>.png (and _top)

Dell's Figures 1 and 2 (sources.py "dell_manual", xrefs 1254 and 1380) are orthographic renders in which the case
fills 712 x 1498 px (front) and 711 x 1497 px (back): 4.617 px/mm across and 4.616 up. The tower is built as Dell
ships it (a cover in every slot, no card) and rendered the same way: parallel projection, unlit, each body in its
model color, the inside black. Inside the case's outline, per view:
  - back: the dark mask (gray < 70, the threshold dell_tower.py's openings were read at) and its IoU; then each
    opening (a connected dark region of 8 px or more) is matched one-to-one to the render's nearest within 3 mm whose
    area is within 0.5-2x, and the centroids' residuals are given in px and mm (the reprojection error of the
    features, the views being orthographic at a known scale);
  - front: the light mask (gray > 90: the I/O inset, the logo, the ports' shells and the button), its IoU and its
    regions matched the same way; and the bezel's grooves, their centers along a row clear of the inset, the logo and
    the pad (z 60), against the render's.
The view's scale was set from the case's outline, so the outline's IoU is near 1 by construction; the masks' IoU and
the matched features are the test. Dell's renders are not committed: sources.py fetches the manual and checks it.

The top view (Figure 4, xref 1675; added in #364's second resume, `top_view`) has its own scale, set from the case's
width (766 px: 4.974 px/mm), which puts the depth at 293.73 (Table 2: 293.0). The model is rendered from above with its
left side and rear face on Dell's, and compared:
  - the silhouette (gray < 235, holes filled; Dell's callout line left out of both): IoU 0.994;
  - what stands proud behind the rear, column by column: Dell's thumbscrews 7.24 at x 4.2-14.3 and the cover latch's
    tab 5.43 at x 26.7-35.0; the model's 7.04 at 3.4-14.1 (a cylinder seen from above; Dell's heads are rounded) and
    5.23 at 26.9-34.8;
  - the bezel's seam, a dark line across the top: 14.37 behind the front (341 columns, 0.5 px spread), against the
    model's BEZEL_T of 14.0 (est.; left as it is, since the model was frozen for the checks and the video);
  - a dark line from the bezel to the rear 34.3 from the left side (the cover's edge), not drawn in the model.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out" / "dell_views.json"
sys.path.insert(0, str(HERE.parents[2]))

S = (711 / 154.0 + 1497 / 324.3) / 2          # px per mm, 4.6165 (4.617 across, 4.616 up)
VIEWS = {
    # name: (xref in the manual, the case's outline in the image (left, right, top, bottom px), the mask, threshold)
    "back": (1380, (544, 1254, 30, 1526), "dark", 70),
    "front": (1254, (544, 1255, 31, 1528), "light", 90),
}
MIN_PX, MATCH_MM, AREA = 8, 3.0, (0.5, 2.0)
GROOVE_Z = 60.0
# Figure 4, the top view (xref 1675, #364 second resume): the case dark on white, the rear up, the left side (seen from
# the front) on the left; its own scale, set from the case's width
TOP_XREF, TOP_THR, SEAM_THR = 1675, 235, 45


def dell_image(xref):
    """Dell's render (RGB array), extracted from the manual that sources.py fetched and checked."""
    import pymupdf                                                       # noqa: PLC0415
    from . import sources as SRC                                         # noqa: PLC0415
    pdf = SRC.fetch("dell_manual")
    doc = pymupdf.open(str(pdf))
    pix = pymupdf.Pixmap(doc, xref)
    if pix.n - pix.alpha >= 4:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3]
    return a.copy()


def tower_as_shipped():
    """The tower with a cover in every slot (no slot is the card's), as Dell's figures show it."""
    from .. import dell_tower as DT                                      # noqa: PLC0415
    from ..catalog import SPEC                                           # noqa: PLC0415
    keep = DT.CARD_SLOT
    DT.CARD_SLOT = 99
    try:
        return DT.dell_tower(dict(SPEC["pc"]))
    finally:
        DT.CARD_SLOT = keep


def render(it, view, size):
    """Gray image (rows down from z = H, columns from the image's left) of the Item seen orthographically."""
    import pyvista as pv                                                 # noqa: PLC0415
    from .. import dell_tower as DT                                      # noqa: PLC0415
    from ..geom import COLORS                                            # noqa: PLC0415
    w, h = size
    pl = pv.Plotter(off_screen=True, window_size=(w, h))
    pl.set_background((0, 0, 0))
    pl.disable_anti_aliasing()
    for name, sh, col in it.bodies:
        vs, ts = sh.tessellate(0.02, 0.1)
        pts = np.array([(v.x, v.y, v.z) for v in vs], float)
        mesh = pv.PolyData(pts, np.hstack([np.full((len(ts), 1), 3), np.array(ts)]).ravel())
        hexc = COLORS.get(col, col if str(col).startswith("#") else "#808080")
        pl.add_mesh(mesh, color=hexc, lighting=False)
    cx, cz = DT.W / 2, DT.H / 2
    y = DT.D + 2000.0 if view == "back" else -2000.0
    pl.camera_position = [(cx, y, cz), (cx, DT.D / 2, cz), (0, 0, 1)]
    pl.enable_parallel_projection()
    pl.camera.parallel_scale = h / (2 * S)
    pl.renderer.ResetCameraClippingRange()
    img = pl.screenshot(return_img=True)
    pl.close()
    rgb = img[..., :3].astype(float)
    return rgb @ np.array([0.299, 0.587, 0.114])


def components(mask):
    from scipy import ndimage                                            # noqa: PLC0415
    lab, n = ndimage.label(mask, structure=np.ones((3, 3), int))
    out = []
    if n == 0:
        return out
    idx = np.arange(1, n + 1)
    areas = ndimage.sum(np.ones_like(lab), lab, idx)
    cents = ndimage.center_of_mass(np.ones_like(lab), lab, idx)
    slices = ndimage.find_objects(lab)
    for a, c, sl in zip(areas, cents, slices):
        if a >= MIN_PX:
            out.append(dict(area=float(a), c=(float(c[1]), float(c[0])),
                            bbox=(sl[1].start, sl[1].stop, sl[0].start, sl[0].stop)))
    return out


def match(photo, model):
    """Greedy one-to-one matching by centroid distance (<= MATCH_MM) with the area ratio within AREA."""
    pairs = []
    for i, p in enumerate(photo):
        for j, m in enumerate(model):
            d = float(np.hypot(p["c"][0] - m["c"][0], p["c"][1] - m["c"][1]))
            r = m["area"] / p["area"]
            if d <= MATCH_MM * S and AREA[0] <= r <= AREA[1]:
                pairs.append((d, i, j))
    pairs.sort()
    used_i, used_j, out = set(), set(), []
    for d, i, j in pairs:
        if i in used_i or j in used_j:
            continue
        used_i.add(i)
        used_j.add(j)
        out.append((i, j, d))
    return out


def stats(v):
    v = np.asarray(v, float)
    if not len(v):
        return {}
    return dict(n=int(len(v)), median=round(float(np.median(v)), 3), rms=round(float(np.sqrt((v ** 2).mean())), 3),
                p95=round(float(np.percentile(v, 95)), 3), max=round(float(v.max()), 3))


def run_centers(row, thr):
    """Centers of the runs below thr along a row (px)."""
    m = row < thr
    out, k = [], 0
    while k < len(m):
        if m[k]:
            j = k
            while j < len(m) and m[j]:
                j += 1
            if j - k >= 3:
                out.append((k + j - 1) / 2)
            k = j
        else:
            k += 1
    return out


def annotations(img):
    """Dell's blue callout lines and numbers (and a pixel round them): left out of both masks."""
    from scipy import ndimage                                            # noqa: PLC0415
    r, g, b = (img[..., k].astype(int) for k in range(3))
    return ndimage.binary_dilation((b - r > 40) & (b > 120), iterations=1)


def feature_block(pm, mm_, big=4000):
    """Match the masks' connected regions; residuals of the matched small ones, the large ones' edges apart."""
    cp, cm = components(pm), components(mm_)
    mt = match(cp, cm)
    small = [(i, j, d) for (i, j, d) in mt if cp[i]["area"] <= big]
    out = dict(photo=sum(1 for c in cp if c["area"] <= big), render=sum(1 for c in cm if c["area"] <= big),
               matched=len(small), residual_px=stats([d for (_, _, d) in small]),
               residual_mm=stats([d / S for (_, _, d) in small]),
               size_mm=stats([abs((cp[i]["bbox"][k + 1] - cp[i]["bbox"][k]) - (cm[j]["bbox"][k + 1] - cm[j]["bbox"][k])) / S
                              for (i, j, _) in small for k in (0, 2)]))
    large = []
    for (i, j, d) in mt:
        if cp[i]["area"] > big:
            bp, bm = cp[i]["bbox"], cm[j]["bbox"]
            large.append(dict(area_px=int(cp[i]["area"]), area_ratio=round(cm[j]["area"] / cp[i]["area"], 3),
                              centroid_mm=round(d / S, 2), edges_mm=[round((bm[k] - bp[k]) / S, 2) for k in range(4)]))
    out["large"] = dict(photo=sum(1 for c in cp if c["area"] > big), render=sum(1 for c in cm if c["area"] > big),
                        matched=large)
    used = {i for (i, _, _) in mt}
    out["unmatched"] = [c for k, c in enumerate(cp) if c["area"] <= big and k not in used]
    return out


def longest_run(v):
    """(start, end) px of the longest run of True in a 1-D mask (end exclusive), or None."""
    best, k = None, 0
    while k < len(v):
        if v[k]:
            j = k
            while j < len(v) and v[j]:
                j += 1
            if best is None or j - k > best[1] - best[0]:
                best = (k, j)
            k = j
        else:
            k += 1
    return best


def iou(a, b):
    u = float((a | b).sum())
    return round(float((a & b).sum()) / u, 4) if u else None


def bbox_mm(mask):
    ys, xs = np.nonzero(mask)
    return (xs.min() / S, (xs.max() + 1) / S, ys.min() / S, (ys.max() + 1) / S) if len(xs) else None


def render_top(it, size, s, left_px, rear_px):
    """Silhouette (rows down from the image's top) of the Item seen from above at s px/mm: the left side (x = 0) on
    column boundary left_px, the rear face (y = D) on row boundary rear_px."""
    import pyvista as pv                                                 # noqa: PLC0415
    from .. import dell_tower as DT                                      # noqa: PLC0415
    w, h = size
    pl = pv.Plotter(off_screen=True, window_size=(w, h))
    pl.set_background((1.0, 1.0, 1.0))
    pl.disable_anti_aliasing()
    for name, sh, col in it.bodies:
        vs, ts = sh.tessellate(0.02, 0.1)
        pts = np.array([(v.x, v.y, v.z) for v in vs], float)
        mesh = pv.PolyData(pts, np.hstack([np.full((len(ts), 1), 3), np.array(ts)]).ravel())
        pl.add_mesh(mesh, color=(0.2, 0.2, 0.2), lighting=False)
    xc, yc = (w / 2 - left_px) / s, DT.D - (h / 2 - rear_px) / s
    pl.camera_position = [(xc, yc, DT.H + 2000.0), (xc, yc, DT.H / 2), (0, 1, 0)]
    pl.enable_parallel_projection()
    pl.camera.parallel_scale = h / (2 * s)
    pl.renderer.ResetCameraClippingRange()
    img = pl.screenshot(return_img=True)
    pl.close()
    return img[..., :3].astype(float).mean(axis=2) < 128


def top_view(it):
    """Figure 4: the case's outline and depth at the width's scale, the silhouette's IoU, what stands proud behind the
    rear (the thumbscrews, the padlock ring, the cover latch's tab) column by column, and the bezel's seam."""
    from scipy import ndimage                                            # noqa: PLC0415
    from .. import dell_tower as DT                                      # noqa: PLC0415
    img = dell_image(TOP_XREF)
    ph = img.astype(float) @ np.array([0.299, 0.587, 0.114])
    ign = annotations(img)
    sil = (ph < TOP_THR) & ~ign
    runs = [longest_run(sil[r]) for r in range(sil.shape[0])]
    wide = max((b - a) for (a, b) in (x for x in runs if x))
    body = [r for r, x in enumerate(runs) if x and x[1] - x[0] >= 0.95 * wide]
    rear, front = body[0], body[-1] + 1                                  # row boundaries
    L = int(np.median([runs[r][0] for r in body]))
    R = int(np.median([runs[r][1] for r in body]))                       # column boundary (exclusive)
    s = (R - L) / DT.W
    res = dict(xref=TOP_XREF, mask=f"gray < {TOP_THR}, holes filled; Dell's callout line left out of both",
               outline_px=dict(left=L, right=R, rear=rear, front=front), scale_px_per_mm=round(s, 4),
               depth_mm=round((front - rear) / s, 2), depth_table_mm=DT.D)
    c0, c1, r1 = L - 12, R + 12, front + 12
    ph_c = ndimage.binary_fill_holes(sil[:r1, c0:c1])
    md = ndimage.binary_fill_holes(render_top(it, (c1 - c0, r1), s, L - c0, rear)) & ~ign[:r1, c0:c1]
    res["silhouette_iou"] = iou(ph_c, md)
    prof = []                                                            # proud behind the rear, per column
    for c in range(0, int(60 * s)):
        cc = L - c0 + c
        a, b = np.nonzero(ph_c[:rear, cc])[0], np.nonzero(md[:rear, cc])[0]
        prof.append((c / s, (rear - a.min()) / s if len(a) else 0.0, (rear - b.min()) / s if len(b) else 0.0))
    prof = np.array(prof)

    def spans(k):
        on, out, x0 = prof[:, k] > 1.0, [], None
        for i, v in enumerate(on):
            if v and x0 is None:
                x0 = i
            if (not v or i == len(on) - 1) and x0 is not None:
                i1 = i if not v else i + 1
                out.append(dict(x_mm=[round(prof[x0, 0], 1), round(prof[i1 - 1, 0] + 1 / s, 1)],
                                proud_max_mm=round(float(prof[x0:i1, k].max()), 2)))
                x0 = None
        return out
    res["proud_behind_rear"] = dict(dell=spans(1), model=spans(2),
                                    residual_mm=stats(np.abs(prof[:, 2] - prof[:, 1])[(prof[:, 1] > 1) | (prof[:, 2] > 1)]))
    band = ph[int(front - 25 * s):int(front - 6 * s), int(L + 20 * s):int(R - 10 * s)]     # clear of the side strip
    seam = [np.nonzero(band[:, k] < SEAM_THR)[0] for k in range(band.shape[1])]
    seam = [v.mean() for v in seam if 0 < len(v) <= 8]
    if seam:
        row = int(front - 25 * s) + float(np.median(seam)) + 0.5
        res["bezel_seam"] = dict(columns=len(seam), depth_mm=round((front - row) / s, 2),
                                 spread_px=round(float(np.percentile(seam, 90) - np.percentile(seam, 10)), 1),
                                 model_bezel_t=DT.BEZEL_T)
    x4 = int(4 * s)                                                      # clear of the side's dark rounded edge
    mid = ph[int(rear + 60 * s):int(front - 60 * s), L + x4:int(L + 60 * s)]   # a seam running front to back
    cols = (mid < SEAM_THR).mean(axis=0)
    lines, k = [], 0
    while k < len(cols):
        if cols[k] > 0.5:
            j = k
            while j < len(cols) and cols[j] > 0.5:
                j += 1
            lines.append(dict(x_mm=round((x4 + (k + j - 1) / 2 + 0.5) / s, 2), width_px=j - k,
                              share_of_rows=round(float(cols[k:j].max()), 2)))
            k = j
        else:
            k += 1
    res["seams_front_to_back"] = dict(lines=lines, note="dark lines from the bezel to the rear, x from the left side; "
                                      "not drawn in the model")
    ov = np.zeros(ph_c.shape + (3,), np.uint8)
    ov[..., 0] = np.where(ph_c, 255, 0)
    ov[..., 1] = np.where(md, 255, 0)
    ov[..., 2] = (ph[:r1, c0:c1] / 2).astype(np.uint8)
    return res, ov


def main():
    from PIL import Image                                                # noqa: PLC0415
    from .. import dell_tower as DT                                      # noqa: PLC0415
    it = tower_as_shipped()
    res = dict(scale_px_per_mm=round(S, 4), match=dict(min_px=MIN_PX, within_mm=MATCH_MM, area_ratio=AREA),
               note="Dell's callout lines and numbers are left out of both masks")
    for view, (xref, (L, R, T, B), kind, thr) in VIEWS.items():
        img = dell_image(xref)[T:B + 1, L:R + 1]
        ph = img.astype(float) @ np.array([0.299, 0.587, 0.114])
        md = render(it, view, (R - L + 1, B - T + 1))
        ign = annotations(img)
        r = dict(xref=xref, outline_px=[L, R, T, B], ignored_px=int(ign.sum()))
        if view == "back":
            pm, mm_ = (ph < thr) & ~ign, (md < thr) & ~ign
            fb = feature_block(pm, mm_)
            r.update(mask=f"gray < {thr}", iou=iou(pm, mm_), features={k: v for k, v in fb.items() if k != "unmatched"})
            r["unmatched_photo_openings"] = [dict(x_mm=round(DT.W - c["c"][0] / S, 1), z_mm=round(DT.H - c["c"][1] / S, 1),
                                                  area_mm2=round(c["area"] / S ** 2, 1))
                                             for c in sorted(fb["unmatched"], key=lambda c: -c["area"])[:20]]
            ov_p, ov_m = pm, mm_
        else:
            def roi(x0, x1, z0, z1):
                c0, c1 = int(round(x0 * S)), int(round(x1 * S))
                r0, r1 = int(round((DT.H - z1) * S)), int(round((DT.H - z0) * S))
                return slice(r0, r1), slice(c0, c1)
            io0, io1, iz0, iz1 = DT.FRONT_IO
            sl = roi(io0 - 3.0, io1 + 3.0, iz0 - 3.0, iz1 + 3.0)
            lp, lm = (ph[sl] > thr) & ~ign[sl], (md[sl] > thr) & ~ign[sl]
            edges = {}
            ep, em = (ph[sl] > 60) & ~ign[sl], (md[sl] > 60) & ~ign[sl]   # edges at 60: the panel darkens to 80 at its foot
            for name, (mp_, mr_), span in (("left/right", (ep, em), io1 - io0), ("top/bottom", (ep.T, em.T), iz1 - iz0)):
                d0, d1 = [], []                     # per row (column) clear of the ports: the light run's two ends
                for k in range(mp_.shape[0]):
                    a, b = longest_run(mp_[k]), longest_run(mr_[k])
                    if a and b and min(a[1] - a[0], b[1] - b[0]) > 0.8 * span * S:
                        d0.append((b[0] - a[0]) / S)
                        d1.append((b[1] - a[1]) / S)
                e0, e1 = name.split("/")
                edges[e0], edges[e1] = stats(d0), stats(d1)
            inset = dict(mask=f"gray > {thr}", iou=iou(lp, lm), edges_at="gray > 60, rows and columns clear of the ports",
                         edges_render_minus_photo_mm=edges)
            si = roi(io0 + 0.6, io1 - 0.6, iz0 + 0.6, iz1 - 0.6)                 # inside the inset: its dark openings
            dp, dm = (ph[si] < 70) & ~ign[si], (md[si] < 70) & ~ign[si]
            fb = feature_block(dp, dm)
            inset["openings"] = dict(iou=iou(dp, dm), **{k: v for k, v in fb.items() if k not in ("unmatched", "large")})
            r["io_inset"] = inset
            g0, g1, gz0, gz1 = DT.LOGO
            sl = roi(g0 - 5.0, g1 + 5.0, gz0 - 5.0, gz1 + 5.0)
            lp, lm = (ph[sl] > 140) & ~ign[sl], (md[sl] > 140) & ~ign[sl]
            bp, bm = bbox_mm(lp), bbox_mm(lm)
            r["logo"] = dict(mask="gray > 140", iou_letters_vs_block=iou(lp, lm),
                             edges_mm=dict(zip(("left", "right", "top", "bottom"), [round(bm[k] - bp[k], 2) for k in range(4)])))
            row = int(round((DT.H - GROOVE_Z) * S))
            gp, gm = run_centers(ph[row], 20), run_centers(md[row], 30)
            pairs = []
            for x in gp:
                if gm:
                    j = int(np.argmin([abs(x - y) for y in gm]))
                    if abs(x - gm[j]) <= 2.0 * S:
                        pairs.append((x, gm[j]))
            gr = dict(photo_runs=len(gp), render_runs=len(gm), matched=len(pairs),
                      residual_mm=stats([abs(a - b) / S for a, b in pairs]),
                      model=dict(first_center=DT.GROOVES["x0"], pitch=DT.GROOVES["pitch"]))
            if len(pairs) >= 3:
                k = np.round((np.array([b for _, b in pairs]) / S - DT.GROOVES["x0"]) / DT.GROOVES["pitch"])
                pitch, x0 = np.polyfit(k, np.array([a for a, _ in pairs]) / S, 1)
                gr["photo_fit"] = dict(first_center=round(float(x0), 3), pitch=round(float(pitch), 4))
            r["grooves_at_z60"] = gr
            ov_p, ov_m = (ph > thr) & ~ign, (md > thr) & ~ign
        res[view] = r
        ov = np.zeros(ph.shape + (3,), np.uint8)
        ov[..., 0] = np.where(ov_p, 255, 0)
        ov[..., 1] = np.where(ov_m, 255, 0)
        ov[..., 2] = (ph / 2).astype(np.uint8)
        Image.fromarray(ov).save(f"/tmp/dell_views_{view}.png")
    res["top"], ov = top_view(it)
    Image.fromarray(ov).save("/tmp/dell_views_top.png")
    OUT.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1)[:6000])


if __name__ == "__main__":
    main()
