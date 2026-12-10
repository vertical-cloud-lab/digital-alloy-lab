"""Plate-scale map of one layer spread from a doser line (issue #347): where the heap in front of the cord runs out.

The line's mass per mm along the blade, M(y), is the heap the cord pushes across the plate. Each mm of travel the
layer takes c(x, y) per mm of width, where c is rho*t over a part (the gap there settles at t/phi) and phi*rho*t over
loose powder. Along the blade the heap mixes as a diffusion with D_y (mm^2 per mm of travel, measured by the DEM
heap push, heap_push.py). The heap is lost past the cord's ends (|y| > 28.5 mm on FT-1T3). Where M reaches zero the rest of
that column is short-fed. The layer laid where fed is the strip DEM's (spread_cord.py): its solid-equivalent thickness,
packing and coverage.

    /tmp/venv/bin/python desktop-lpbf/analysis/doser-line/plate_map.py [--line L2_micro_line] [--D 0.05]
Writes out/plate_map_<tag>.json and .png.
"""
import argparse
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
RHO = 2.68e-3            # g/mm3 -> 2.68 mg/mm3
PHI = 0.50
LINE_HALF = 26.0     # the line covers |y| <= 26 (52 mm; the Ø11 tube's reach between MK-27's nozzle and collector)


def bed_ft1t3(dx=0.5, dy=0.5):
    """Part mask on FT-1T3's 112 x 51 plate: three 104 x 13 mm blanks, centered, at y = -16, 0, +16 (4 mm webs)."""
    x = np.arange(-56 + dx / 2, 56, dx)
    y = np.arange(-25.5 + dy / 2, 25.5, dy)
    X, Y = np.meshgrid(x, y, indexing="ij")
    part = np.zeros_like(X, bool)
    for yc in (-16.0, 0.0, 16.0):
        part |= (np.abs(X) <= 52.0) & (np.abs(Y - yc) <= 6.5)
    return x, y, part


def bed_disc(d, frac=0.3, dx=0.5, dy=0.5):
    r = d / 2
    x = np.arange(-r + dx / 2, r, dx)
    y = np.arange(-r + dy / 2, r, dy)
    X, Y = np.meshgrid(x, y, indexing="ij")
    on = X ** 2 + Y ** 2 <= r * r
    part = on & (X ** 2 + Y ** 2 <= (r * math.sqrt(frac)) ** 2)
    return x, y, part, on


def spread(M0_y, ygrid_line, x, y, part, on, t_um, D, y_half_blade, dyl=0.25):
    """March the heap along x. M0_y: mg/mm on ygrid_line. Returns the fed mask, the heap at the end, spill."""
    t = t_um * 1e-3
    yl = np.arange(-y_half_blade, y_half_blade + 1e-9, dyl)
    M = np.interp(yl, ygrid_line, M0_y, left=0.0, right=0.0)
    total0 = M.sum() * dyl
    dx = x[1] - x[0]
    fed = np.zeros((len(x), len(y)), bool)
    # demand per mm of travel per mm of width on the line grid, column by column
    lam = D * dx / dyl ** 2
    nsub = max(1, int(math.ceil(lam / 0.4)))
    spill = 0.0
    consumed = 0.0
    for i in range(len(x)):
        c_y = np.where(part[i], RHO * 1e3 * t, PHI * RHO * 1e3 * t) * on[i]     # mg per mm2
        c = np.interp(yl, y, c_y, left=0.0, right=0.0)
        # explicit diffusion substeps with absorbing ends (the cord's ends)
        for _ in range(nsub):
            Mn = M.copy()
            Mn[1:-1] += lam / nsub * (M[2:] - 2 * M[1:-1] + M[:-2])
            Mn[0] += lam / nsub * (M[1] - M[0]) - lam / nsub * M[0]
            Mn[-1] += lam / nsub * (M[-2] - M[-1]) - lam / nsub * M[-1]
            spill += (lam / nsub) * (M[0] + M[-1]) * dyl
            M = np.maximum(Mn, 0.0)
        take = np.minimum(M, c * dx)
        ok = take >= c * dx * 0.999
        M = M - take
        consumed += take.sum() * dyl
        fed[i] = np.interp(y, yl, ok.astype(float)) > 0.5
    return fed, M, dict(total0_mg=float(total0), end_heap_mg=float(M.sum() * dyl), spill_mg=float(spill),
                        consumed_mg=float(consumed))


def load_line(name):
    z = np.load(os.path.join("/tmp/doserline", name, "line_profile.npz"))
    e, mg = z["edges"], z["mg"]
    yc = 0.5 * (e[:-1] + e[1:])
    # the steady stretch: the line's first and last 4 mm are the start-up and run-out; center the 52 mm on the middle
    return yc, mg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--line", default=None, help="a doser_dem.py line case; default: a uniform line")
    ap.add_argument("--profile", default=None, help="npz with y_mm and mg_per_mm (a line profile saved elsewhere)")
    ap.add_argument("--D", type=float, default=0.05, help="lateral heap diffusivity, mm^2 per mm of travel")
    ap.add_argument("--dose", type=float, default=1.3)
    ap.add_argument("--t", type=float, default=40.0)
    ap.add_argument("--tag", default=None)
    ap.add_argument("--window", choices=["start", "end"], default="start",
                    help="for a line_figures.py profile: the line's first 52 mm (primed run) or its last (from empty)")
    a = ap.parse_args()
    x, y, part = bed_ft1t3()
    on = np.ones_like(part)
    need = (RHO * 1e3 * a.t * 1e-3 * (part.sum() + PHI * (~part).sum()) * (x[1] - x[0]) * (y[1] - y[0]))   # mg
    half = 28.5
    if a.profile:
        z = np.load(a.profile)
        yl, ml = z["y_mm"], z["mg_per_mm"]
        if "y_start" in z.files:
            # a line_figures.py profile, in the twin's deck coordinates: the line's first powder at y_start, its last
            # near y_stop. Take one 52 mm line from it (from the start for a primed run, whose start-up is the real
            # line's; the last 52 mm with the run-out for a run from an empty tube) and put it on y -26..+26.
            y0, y1 = float(z["y_start"]), float(z["y_stop"])
            yl = LINE_HALF - (y0 - yl) if a.window == "start" else (yl - y1) - LINE_HALF
    elif a.line:
        yl, ml = load_line(a.line)
        # center the plate on the line's middle, scale to the dose asked for
        ymid = 0.5 * (yl[ml > 0.3 * ml.max()].min() + yl[ml > 0.3 * ml.max()].max())
        yl = yl - ymid
    else:
        yl = np.linspace(-LINE_HALF, LINE_HALF, 209)
        ml = np.ones_like(yl)
    sel = np.abs(yl) <= LINE_HALF
    scale = need * a.dose / (np.trapezoid(ml[sel], yl[sel]) if sel.sum() > 1 else 1.0)
    ml = ml * scale
    fed, M_end, st = spread(ml, yl, x, y, part, on, a.t, a.D, half)
    res = dict(line=a.line or a.profile or "uniform", D=a.D, dose=a.dose, t_um=a.t, need_mg=float(need),
               fed_fraction=float(fed.mean()), fed_part_fraction=float(fed[part].mean()),
               short_area_mm2=float((~fed).sum() * (x[1] - x[0]) * (y[1] - y[0])), **st)
    src = a.line or (os.path.basename(a.profile).replace("_profile.npz", "") if a.profile else "uniform")
    tag = a.tag or f"{src}_D{a.D:g}_dose{a.dose:g}_t{a.t:g}"
    os.makedirs(OUT, exist_ok=True)
    json.dump(res, open(os.path.join(OUT, f"plate_map_{tag}.json"), "w"), indent=1)
    np.savez(os.path.join(OUT, f"plate_map_{tag}.npz"), x=x, y=y, fed=fed, part=part, yl=yl, ml=ml)
    print(json.dumps(res))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.6), gridspec_kw=dict(width_ratios=[1, 2.2]))
    sh = np.abs(yl) <= 30.0
    ax[0].plot(ml[sh], yl[sh], color="#4C78A8")
    ax[0].axhline(LINE_HALF, color="#4C78A8", lw=0.6, ls=":")
    ax[0].axhline(-LINE_HALF, color="#4C78A8", lw=0.6, ls=":")
    ax[0].set_ylim(-30, 30)
    ax[0].axhline(25.5, color="0.6", lw=0.8)
    ax[0].axhline(-25.5, color="0.6", lw=0.8)
    ax[0].set_xlabel("line (mg/mm)")
    ax[0].set_ylabel("y along the blade (mm)")
    ax[0].set_title("the line", fontsize=10)
    img = np.where(fed, np.where(part, 2, 1), 0).T
    ax[1].imshow(img, origin="lower", extent=(x[0], x[-1], y[0], y[-1]), cmap=matplotlib.colors.ListedColormap(
        ["#E45756", "#c9ced4", "#54A24B"]), vmin=0, vmax=2, aspect="equal")
    ax[1].set_xlabel("x along the stroke (mm)")
    ax[1].set_title(f"fed (green over blanks, gray elsewhere) and short (red): {100 * res['fed_part_fraction']:.1f} % "
                    f"of the blanks fed; dose {a.dose:g}, D_y {a.D:g} mm²/mm", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, f"plate_map_{tag}.png"), dpi=140)


if __name__ == "__main__":
    main()
