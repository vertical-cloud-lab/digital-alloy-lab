"""Dell Pro Tower QCT1250: the model rendered against Dell's front and back views (#363, PR 364, child 6).

    xvfb-run -a python -m vendor.electronics.fit.dell_views     # from desktop-lpbf/cad -> fit/out/dell_views.json
                                                                # overlays in /tmp/dell_views_<view>.png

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
    OUT.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1)[:6000])


if __name__ == "__main__":
    main()
