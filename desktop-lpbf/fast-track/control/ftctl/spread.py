"""The check of each fresh spread in the layer camera's frame: bumps and bare patches (issue 490; every-step video
chapter 7, "the camera's frame of each layer: look for bumps and bare patches"; reliability causes R2 and F3).

What each defect looks like under the ring light at a low angle (the LEDS output lights it for the frame):
- **powder** is a fine speckle: grains of 20-63 um, a few to a pixel at Config.spread.px_mm, so each pixel is a
  little brighter or darker than its neighbors, the same everywhere;
- **a bump** (a curled edge or a part standing proud of the layer, spatter on the blade's path) throws a glint on
  the side facing the light and a shadow behind it: a few pixels far brighter or darker than any powder pixel;
- **a bare patch** (a short dose, a streak dragged by a nick in the blade, the plate or the last layer showing) is
  smooth: the speckle is gone, so its local texture is far under the powder's.

The check (numpy only):
1. the bed's outline from the scan field's area (Config.scan_field.area: a circle or the T3's rectangle), less a ring
   of SpreadCheck.edge_mm (the well's edge and the blade's run-out), placed by SpreadCheck.center_px;
2. the lighting's slow fall-off taken out: a quadratic surface fitted to the bed (twice, the second time without the
   outliers), and the frame divided by it;
3. bare: pixels whose local texture (the standard deviation over a 0.7 mm square) is under bare_texture x the bed's
   median texture;
4. bumps: away from the bare patches, pixels of the 3 x 3-smoothed frame off its median by more than bump_sigma
   robust standard deviations (1.4826 x the median absolute deviation);
5. the areas in mm2 against bump_max_mm2 and bare_max_mm2.

The pass marks are estimates: set them from the first builds' frames (a clean spread's areas, and a spread with a
dose cut short on purpose). synthetic_frame() draws a spread for the simulation and the tests.
"""
from __future__ import annotations

import math
from typing import Optional, Tuple

import numpy as np


def _box(a: np.ndarray, r: int) -> np.ndarray:
    """Mean over a (2r+1) x (2r+1) square, the edges padded with the nearest value (an integral image)."""
    if r <= 0:
        return a.astype(np.float64)
    p = np.pad(a.astype(np.float64), r + 1, mode="edge")
    c = p.cumsum(0).cumsum(1)
    n = 2 * r + 1
    s = c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]
    return s[:a.shape[0], :a.shape[1]] / (n * n)


def bed_mask(shape: Tuple[int, int], px_mm: float, area, center_px=None, edge_mm: float = 0.0) -> np.ndarray:
    """True on the bed, edge_mm inside its outline. area: ('circle', d) about the origin or ('rect', x0, x1, y0, y1) in
    machine mm; center_px: (row, col) of the origin; None puts the area's center at the frame's center. Machine +X
    runs along the columns and +Y up the rows."""
    h, w = shape
    if area[0] == "circle":
        ax, ay = 0.0, 0.0
    else:
        ax, ay = (area[1] + area[2]) / 2.0, (area[3] + area[4]) / 2.0
    if center_px is None:           # the area's center at the frame's center
        r0 = (h - 1) / 2.0 + ay / px_mm
        c0 = (w - 1) / 2.0 - ax / px_mm
    else:
        r0, c0 = center_px
    rows, cols = np.mgrid[0:h, 0:w]
    x = (cols - c0) * px_mm
    y = (r0 - rows) * px_mm
    if area[0] == "circle":
        return x * x + y * y <= (area[1] / 2.0 - edge_mm) ** 2
    x0, x1, y0, y1 = area[1:5]
    return (x >= x0 + edge_mm) & (x <= x1 - edge_mm) & (y >= y0 + edge_mm) & (y <= y1 - edge_mm)


def segs_mask(shape: Tuple[int, int], px_mm: float, area, segs, margin_mm: float = 0.5, center_px=None) -> np.ndarray:
    """True within margin_mm of any of the vectors segs ((n, 4): x0, y0, x1, y1 in machine mm), in the frame
    bed_mask() lays out. For a layer picked up after a hold (PR 689): what was melted before its list was cut."""
    h, w = shape
    out = np.zeros((h, w), bool)
    segs = np.asarray(segs, float).reshape(-1, 4)
    if not len(segs):
        return out
    if area[0] == "circle":
        ax, ay = 0.0, 0.0
    else:
        ax, ay = (area[1] + area[2]) / 2.0, (area[3] + area[4]) / 2.0
    if center_px is None:
        r0 = (h - 1) / 2.0 + ay / px_mm
        c0 = (w - 1) / 2.0 - ax / px_mm
    else:
        r0, c0 = center_px
    L = np.hypot(segs[:, 2] - segs[:, 0], segs[:, 3] - segs[:, 1])
    n = np.maximum(np.ceil(L / (0.5 * px_mm)).astype(int), 1) + 1      # points a vector, half a pixel apart
    i = np.repeat(np.arange(len(segs)), n)
    first = np.cumsum(n) - n
    f = (np.arange(n.sum()) - first[i]) / (n[i] - 1)
    x = segs[i, 0] + f * (segs[i, 2] - segs[i, 0])
    y = segs[i, 1] + f * (segs[i, 3] - segs[i, 1])
    cols = np.rint(c0 + x / px_mm).astype(int)
    rows = np.rint(r0 - y / px_mm).astype(int)
    ok = (rows >= 0) & (rows < h) & (cols >= 0) & (cols < w)
    out[rows[ok], cols[ok]] = True
    r = int(math.ceil(margin_mm / px_mm))
    return _box(out.astype(float), r) > 0 if r > 0 else out


def frame_shape(area, px_mm: float, margin_mm: float = 3.0) -> Tuple[int, int]:
    if area[0] == "circle":
        w = h = area[1] + 2 * margin_mm
    else:
        w, h = area[2] - area[1] + 2 * margin_mm, area[4] - area[3] + 2 * margin_mm
    return int(math.ceil(h / px_mm)), int(math.ceil(w / px_mm))


def _flatten(img: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """The frame over a quadratic fit of itself on the bed, less 1 (the lighting's fall-off out)."""
    h, w = img.shape
    rows, cols = np.nonzero(mask)
    step = max(1, len(rows) // 20000)
    rr, cc = rows[::step], cols[::step]
    v = img[rr, cc].astype(np.float64)

    def design(r, c):
        y, x = (r - h / 2.0) / h, (c - w / 2.0) / w
        return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], axis=1)

    A = design(rr.astype(float), cc.astype(float))
    keep = np.ones(len(v), bool)
    for _ in range(2):
        coef, *_ = np.linalg.lstsq(A[keep], v[keep], rcond=None)
        res = v - A @ coef
        mad = np.median(np.abs(res[keep] - np.median(res[keep]))) * 1.4826 or 1e-9
        keep = np.abs(res) < 3.0 * mad
    R, C = np.mgrid[0:h, 0:w]
    fit = (design(R.ravel().astype(float), C.ravel().astype(float)) @ coef).reshape(h, w)
    fit = np.where(np.abs(fit) < 1e-6, 1e-6, fit)
    return img / fit - 1.0


def check(img: np.ndarray, cfg, area, center_px=None, skip: Optional[np.ndarray] = None) -> dict:
    """The frame of a fresh spread against the pass marks. cfg: Config.spread. Returns the areas (mm2), the pixel
    counts, ok (both under their marks) and what failed.

    skip (segs_mask): pixels left out of the bed. A layer picked up after a hold is spread again at the same height
    (PR 689), and the part of it melted before the cut then lies about 25 um under the blade, less than a grain of
    the 20-63 um powder: the blade leaves it bare, and it is smooth metal in the frame. That is not a short dose."""
    img = np.asarray(img, dtype=np.float64)
    if img.ndim == 3:                                   # RGB: the luma
        img = img @ np.array([0.299, 0.587, 0.114])[: img.shape[2]]
    px = cfg.px_mm
    mask = bed_mask(img.shape, px, area, cfg.center_px if center_px is None else center_px, cfg.edge_mm)
    skipped = 0
    if skip is not None:
        skipped = int((mask & skip).sum())
        mask = mask & ~skip
    n_bed = int(mask.sum())
    if n_bed < 100 and skipped:                         # all of it was melted before the cut: nothing to judge
        return dict(bump_mm2=0.0, bare_mm2=0.0, bed_mm2=round(n_bed * px * px, 1), sigma=0.0, texture=0.0,
                    skipped_mm2=round(skipped * px * px, 1), fails=[], ok=True)
    if n_bed < 100:
        raise ValueError(f"spread check: the bed covers {n_bed} pixels of the {img.shape} frame: set "
                         "Config.spread.px_mm and center_px from a frame of the bare plate")
    d = _flatten(img, mask)
    r_tex = max(1, int(round(0.35 / px)))               # a 0.7 mm square
    m = _box(d, r_tex)
    tex = np.sqrt(np.maximum(_box(d * d, r_tex) - m * m, 0.0))
    tex_med = float(np.median(tex[mask])) or 1e-9
    bare = mask & (tex < cfg.bare_texture * tex_med)
    d3 = _box(d, 1)
    med = float(np.median(d3[mask]))
    sig = float(np.median(np.abs(d3[mask] - med))) * 1.4826 or 1e-9
    near_bare = _box(bare.astype(float), r_tex + 1) > 0
    bumps = mask & ~near_bare & (np.abs(d3 - med) > cfg.bump_sigma * sig)
    a_px = px * px
    out = dict(bump_mm2=round(float(bumps.sum()) * a_px, 4), bare_mm2=round(float(bare.sum()) * a_px, 4),
               bed_mm2=round(n_bed * a_px, 1), sigma=round(sig, 5), texture=round(tex_med, 5))
    if skip is not None:
        out["skipped_mm2"] = round(skipped * a_px, 1)
    fails = []
    if out["bump_mm2"] > cfg.bump_max_mm2:
        fails.append("bumps")
    if out["bare_mm2"] > cfg.bare_max_mm2:
        fails.append("bare")
    out["fails"] = fails
    out["ok"] = not fails
    if bumps.any():
        r, c = np.nonzero(bumps)
        out["bump_at_px"] = (int(np.median(r)), int(np.median(c)))
    if bare.any():
        r, c = np.nonzero(bare)
        out["bare_at_px"] = (int(np.median(r)), int(np.median(c)))
    return out


def synthetic_frame(area, cfg, defect: Optional[str] = None, seed: int = 0, margin_mm: float = 3.0,
                    melted=None) -> np.ndarray:
    """A frame of a fresh spread at cfg.px_mm for the simulation: powder speckle (12 % a pixel, estimate) under a ring
    light that falls off 15 % to the edge, the well's top around it. defect 'bump': a curled edge 2 x 0.4 mm, its glint
    and its shadow; 'bare': a smooth patch 3 mm across, brighter than the powder. melted ((n, 4) vectors in machine
    mm): a layer spread again at the same height after its list was cut, where the blade leaves what was melted
    bare (check()'s note): smooth and bright along those vectors."""
    rng = np.random.default_rng(seed)
    px = cfg.px_mm
    h, w = frame_shape(area, px, margin_mm)
    mask = bed_mask((h, w), px, area, None, 0.0)
    rows, cols = np.mgrid[0:h, 0:w]
    yn, xn = (rows - h / 2.0) / (h / 2.0), (cols - w / 2.0) / (w / 2.0)
    illum = 1.0 - 0.15 * (xn * xn + yn * yn) / 2.0 + 0.04 * xn
    img = np.where(mask, 0.5 * illum * (1.0 + 0.12 * rng.standard_normal((h, w))), 0.2 * illum)
    if melted is not None and len(melted):
        solid = segs_mask((h, w), px, area, melted, margin_mm=0.1) & mask
        img = np.where(solid, 0.7 * illum * (1.0 + 0.01 * rng.standard_normal((h, w))), img)
    if defect is not None:
        inner = bed_mask((h, w), px, area, None, 4.0)
        rr, cc = np.nonzero(inner)
        i = rng.integers(len(rr))
        r0, c0 = rr[i], cc[i]
        dy, dx = (rows - r0) * px, (cols - c0) * px
        if defect == "bump":
            ridge = (np.abs(dx) <= 1.0) & (np.abs(dy) <= 0.2)
            img = np.where(ridge & (dy < 0), 0.95, img)                 # the glint on the lit side
            img = np.where(ridge & (dy >= 0), 0.05, img)                # and its shadow
            shadow = (np.abs(dx) <= 1.0) & (dy > 0.2) & (dy <= 0.5)
            img = np.where(shadow, 0.08, img)
        elif defect == "bare":
            patch = dx * dx + dy * dy <= 1.5 ** 2
            img = np.where(patch, 0.7 * illum * (1.0 + 0.01 * rng.standard_normal((h, w))), img)
        else:
            raise ValueError(f"defect {defect!r}: 'bump' or 'bare'")
    return np.clip(img, 0.0, 1.0).astype(np.float32)
