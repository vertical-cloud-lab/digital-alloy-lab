#!/usr/bin/env python3
"""Rubber-duck section 2 (PR 294): the scanned beam against every opening of the Ø100 window stack, with each galvo
pivoting on its own mirror.

The CAD's check (cad/ft_model.py beam_need_r, process/optics_t3.py) gives both galvos one telecentricity k. The issue
451 tracer (analysis/optics/back-reflection/sim/beamline.py, used read-only here) puts galvo 1 (X) 29.88 mm further up
the beam than galvo 2 (Y), so k1 = k2 - 29.88/F. The T3 blanks' long axis is x, on galvo 1. This script traces the
chief rays with beamline.py through the window and slide, counts the beam to 2w (w = TH0 * height above focus, the
CAD's rule) and reports each opening's margin in mm:

  - level head, full trace, and the paraxial one-k (the CAD's convention) and two-k models for comparison;
  - the head tilted about the bed and/or a 2 deg wedge window (first-order shifts of the footprint toward -y);
  - the blanks trimmed in x; the unmade cover-slide holder (MK-02d/e) re-centered or opened; the O40 bed.

Openings from process/out/ft1t3-optics.md section 2 and cad/ft_model.py P['win_t3'] (branch
claude/desktop-lpbf-fast-track, 0605bf17). Run from anywhere:

  python window_cone.py            # writes out/window_cone.json next to this file
  BR_SIM=<dir of beamline.py> python window_cone.py
"""
import json
import math
import os
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
SIM = pathlib.Path(os.environ.get("BR_SIM", HERE.parents[2] / "analysis" / "optics" / "back-reflection" / "sim"))
sys.path.insert(0, str(SIM))
import beamline as B  # noqa: E402

OPEN = [  # name, z0, z1 (mm above focus), diameter, center (x, y)
    ("cover-slide holder under the slide", 125.5, 130.0, 92.0, (0.0, -3.0)),
    ("cover-slide holder over the slide", 131.0, 142.1, 92.0, (0.0, -3.0)),
    ("MK-02c inner clamp ring", 142.1, 148.1, 90.0, (0.0, -6.5)),
    ("door bore", 148.1, 150.0, 94.0, (0.0, -6.5)),
    ("MK-02a window ring ledge", 150.0, 152.0, 90.0, (0.0, -6.5)),
    ("window clear aperture (#29-606)", 152.0, 157.0, 90.0, (0.0, -6.5)),
    ("MK-02b flange bore", 157.5, 163.5, 88.0, (0.0, -10.0)),
    ("MK-02b spigot", 163.5, 166.5, 88.0, (0.0, -10.0)),
    ("beam tube", 166.5, 285.1, 88.0, (0.0, -10.0)),
    ("lens collar", 285.1, 294.1, 80.0, (0.0, -10.0)),
]
Z_WIN = 152.025          # window's lower face (beamline WIN_Z)
LENS_AXIS = (0.0, -30.0)  # the lens axis about the plate's center


def outline(xh=52.0, y0=-14.0, y1=31.0):
    """Edge points of a rectangle (the T3 blanks: x -52..52, y -14..31 about the plate's center, ft_model T3)."""
    xs, ys = np.linspace(-xh, xh, 27), np.linspace(y0, y1, 10)
    X, Y = np.meshgrid(xs, ys)
    p = np.c_[X.ravel(), Y.ravel()]
    e = (np.isclose(p[:, 0], xs.min()) | np.isclose(p[:, 0], xs.max()) |
         np.isclose(p[:, 1], ys.min()) | np.isclose(p[:, 1], ys.max()))
    return p[e]


FIELDS = {
    "blanks": outline(),
    "plate": outline(56.0, -17.0, 34.0),   # the whole 112 x 51 plate: a bound, not scanned
    "bed40": np.c_[20 * np.cos(np.linspace(0, 2 * math.pi, 73)[:-1]), 20 * np.sin(np.linspace(0, 2 * math.pi, 73)[:-1])],
}


def rays_full(k2, xy):
    """beamline.py's chief rays to the field points xy; returns z -> (n, 2) positions, and the landing error."""
    cfg = B.Config(k2=k2)
    phi1, phi2 = B.solve_galvos(cfg, xy)
    p, d = B.input_ray(cfg)
    p = np.broadcast_to(p, phi1.shape + (3,)).copy()
    d = np.broadcast_to(d, p.shape).copy()
    p, d = B.to_lens(cfg, p, d, phi1, phi2)
    pp, dd = B.lens_in(cfg, p, d)
    segs, zprev = [], 1e9
    for nm, z, c, n, nb, na, R in B.plates(cfg)[::-1]:   # going down: window faces, then slide faces
        segs.append((z, zprev, pp.copy(), dd.copy()))
        t = B.hit_plane(pp, dd, np.array([c[0], c[1], z]), n)
        pp = pp + t[..., None] * dd
        dd, _ = B.refract(dd, np.broadcast_to(n, dd.shape), na, nb)
        zprev = z
    segs.append((-1e9, zprev, pp.copy(), dd.copy()))

    def at(zq):
        for z0, z1, p_, d_ in segs:
            if z0 - 1e-9 <= zq <= z1 + 1e-9:
                t = (zq - p_[:, 2]) / d_[:, 2]
                return p_[:, :2] + t[:, None] * d_[:, :2]
        raise ValueError(zq)
    return at, float(np.abs(at(0.0) - xy).max())


def rays_paraxial(k1, k2, xy):
    """Separable paraxial model, one k per axis (optics_t3's convention when k1 = k2); glass at t/n."""
    ax = np.array(LENS_AXIS)

    def at(z):
        h = z
        if z > 130.0:
            h -= min(z - 130.0, 1.0) * (1 - 1 / B.N_FS)
        if z > Z_WIN:
            h -= min(z - Z_WIN, 5.0) * (1 - 1 / B.N_FS)
        return ax + (xy - ax) * np.array([1 - k1 * h / B.F, 1 - k2 * h / B.F])
    return at


def margins(at, tilt_deg=0.0, wedge_deg=0.0, openings=OPEN):
    """Margin (mm) of each opening: radius minus the farthest chief ray plus 2w, at both ends of its z range.
    Head tilt turned about the bed: the footprint at height z moves -z tan(tilt) in y. Wedge (thick edge +y):
    deviation (n-1) * wedge toward +y below the window, so the footprint moves -min(z, Z_WIN) tan(dev)."""
    tt = math.tan(math.radians(tilt_deg))
    td = math.tan(math.radians((B.N_FS - 1) * wedge_deg))
    out = {}
    for nm, z0, z1, D, c in openings:
        worst = 1e9
        for z in (z0, z1):
            q = at(z).copy()
            q[:, 1] += -z * tt - min(z, Z_WIN) * td
            need = np.hypot(q[:, 0] - c[0], q[:, 1] - c[1]).max() + 2 * B.TH0 * z
            worst = min(worst, D / 2 - need)
        out[nm] = round(float(worst), 2)
    return out


def worst(m):
    k = min(m, key=m.get)
    return k, m[k]


def crossover(field, lo=0.5, hi=0.9):
    for _ in range(18):
        mid = (lo + hi) / 2
        at, _ = rays_full(mid, FIELDS[field])
        lo, hi = (mid, hi) if worst(margins(at))[1] < 0 else (lo, mid)
    return round(hi, 3)


def main():
    res = dict(level={}, tilt={}, trim={}, holder={}, crossover={})
    print("Level head (beam to 2w). Full two-pivot trace / paraxial two-k / paraxial one-k (the CAD's convention):")
    for fld in ("blanks", "plate", "bed40"):
        xy = FIELDS[fld]
        for k2 in (0.50, 0.55, 0.58, 0.60, 0.62, 0.65, 0.72, 0.81, 0.86):
            at, err = rays_full(k2, xy)
            m = margins(at)
            m2 = margins(rays_paraxial(k2 - B.MIR_SEP / B.F, k2, xy))
            m1 = margins(rays_paraxial(k2, k2, xy))
            res["level"][f"{fld} k2 {k2}"] = dict(k1=round(k2 - B.MIR_SEP / B.F, 3), trace_err_mm=err, full=m,
                                                  two_k=m2, one_k=m1)
            print(f"  {fld:6s} k2 {k2:.2f} (k1 {k2 - B.MIR_SEP / B.F:.3f}): {worst(m)[0]} {worst(m)[1]:+.2f} | "
                  f"two-k {worst(m2)[1]:+.2f} | one-k {worst(m1)[1]:+.2f}")
    for fld in ("blanks", "plate"):
        res["crossover"][fld] = crossover(fld)
        print(f"  {fld}: every opening clears from k2 = {res['crossover'][fld]}")
    print("Head tilt (about the bed) and wedge:")
    for fld in ("blanks", "bed40"):
        for k2 in (0.58, 0.60, 0.62, 0.65, 0.72, 0.86):
            at, _ = rays_full(k2, FIELDS[fld])
            for tau, wd in ((0, 0), (1, 0), (1.5, 0), (2, 0), (1, 2), (0, 2), (-1, 0)):
                m = margins(at, tau, wd)
                res["tilt"][f"{fld} k2 {k2} tilt {tau} wedge {wd}"] = m
                print(f"  {fld:6s} k2 {k2:.2f} tilt {tau:+.1f} wedge {wd}: {worst(m)[0]} {worst(m)[1]:+.2f}")
    print("Blanks trimmed in x:")
    for k2 in (0.58, 0.60, 0.62):
        for xh in (52, 50, 48):
            at, _ = rays_full(k2, outline(xh))
            for tau in (0, 1, 1.5, 2):
                m = margins(at, tau)
                res["trim"][f"k2 {k2} x +-{xh} tilt {tau}"] = m
                print(f"  k2 {k2:.2f} x +-{xh} tilt {tau}: {worst(m)[0]} {worst(m)[1]:+.2f}")
    print("Cover-slide holder (MK-02d/e, not yet made) re-centered or opened, blanks x +-52:")
    for k2 in (0.58, 0.60, 0.62):
        at, _ = rays_full(k2, FIELDS["blanks"])
        for tau in (0, 1, 1.5, 2):
            for cy in (-3.0, -5.0, -6.5):
                for D in (92.0, 94.0):
                    hold = [(nm, z0, z1, D, (0.0, cy)) for nm, z0, z1, _, _ in OPEN[:2]]
                    h = min(margins(at, tau, 0, hold).values())
                    res["holder"][f"k2 {k2} tilt {tau} center y {cy} D {D}"] = h
            print(f"  k2 {k2:.2f} tilt {tau}: Ø94 at (0, -5): {res['holder'][f'k2 {k2} tilt {tau} center y -5.0 D 94.0']:+.2f}"
                  f"; Ø92 at (0, -3): {res['holder'][f'k2 {k2} tilt {tau} center y -3.0 D 92.0']:+.2f}")
    # power past a knife edge at the 2w-rule margin m (mm), at MK-02b's bore
    w = B.TH0 * 157.5
    res["clip_at_flange_W_400"] = {m: round(0.5 * math.erfc(math.sqrt(2) * (2 * w + m) / w) * 400, 3)
                                   for m in (-0.5, -0.84, -1.0, -1.78)}
    print("Clipped at MK-02b's bore, W at 400 W, by margin:", res["clip_at_flange_W_400"])
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "window_cone.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
