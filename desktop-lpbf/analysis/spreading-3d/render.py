"""Animations and side-by-side views of s3d.py runs (issue 502): particles colored by diameter.

    python render.py anim OUT.gif CASE_DIR[:label] [CASE_DIR[:label] ...] --layer 0 [--window 5] [--every 1]
    python render.py tops OUT.png CASE_DIR[:label] [...] --layer 9

anim: one panel per case, stacked, all at the same stroke frame. Each panel is a cabinet (oblique) projection of the
strip: x along the stroke, the strip's width receding up and to the right, z up. The camera follows the tool over a
--window mm stretch, from the land behind the plate to the overflow slot. The plate, the land and the slot are drawn
from meta.json. Frames come from frames/f_<layer>_<i>.npz (s3d.py --frame-layers).

tops: the plate seen from above after a layer's stroke (layer_<k>.npz), one row per case. The color is the diameter
of the top particle at each spot, and gray is bare plate.
"""
import argparse
import glob
import json
import math
import os

import numpy as np

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, Normalize  # noqa: E402

# sequential blue ramp (dataviz reference palette, steps 200 -> 700): small particles light, large dark
RAMP = ["#9dc8f7", "#84b9f3", "#6aabf1", "#519ced", "#338ced", "#257de0", "#2370cd", "#1b64be", "#1757ac",
        "#0f4a96", "#0e3d7e"]
CMAP = LinearSegmentedColormap.from_list("size", RAMP)
INK, INK2, WALL, WALL2, BG = "#191919", "#666666", "#b8b8b8", "#8c8c8c", "#ffffff"
OB = 0.45            # cabinet projection: depth (y) shifts a point by OB*y right and OB*y up
FAM_DOSE = 48


def load_meta(cdir):
    return json.load(open(os.path.join(cdir, "meta.json")))


def frames(cdir, layer):
    return sorted(glob.glob(os.path.join(cdir, "frames", f"f_{layer:02d}_*.npz")))


def project(x, y, z):
    return x + OB * y, z + OB * y


def draw_bed(ax, meta, k, x0, x1, top_mm):
    """Land, piston gaps, plate and slots, as faces of the cabinet projection (mm)."""
    g = meta["geometry"]
    W = meta["W"] * 1e3
    dz = meta["dz"] * 1e3
    zp = -(k + 1) * dz                                   # the plate's top during layer k's stroke
    depth = 0.35
    segs = []                                            # (xa, xb, z_top, color)
    lands = [g.get("xl_land"), g.get("xr_land")]
    for L in lands:
        if L:
            segs.append((L[0] * 1e3, L[1] * 1e3, 0.0, WALL))
    for key in ("xl_ovf", "xr_ovf"):
        s = g.get(key)
        if s:
            segs.append((s[0] * 1e3, s[1] * 1e3, -depth, WALL2))
    if g.get("chamber"):
        a, b = g["chamber"]
        segs.append((a * 1e3, b * 1e3, -depth, WALL2))
    xm = g.get("x_min", x0 * 1e-3) * 1e3
    if g.get("xl_ovf"):
        segs.append((xm - 5, g["xl_ovf"][0] * 1e3, 0.0, WALL))
    elif g.get("chamber"):
        segs.append((xm - 5, g["chamber"][0] * 1e3, 0.0, WALL))
    xM = g.get("x_max", x1 * 1e-3) * 1e3
    if g.get("xr_ovf"):
        segs.append((g["xr_ovf"][1] * 1e3, xM + 5, 0.0, WALL))
    segs.append((0.0, meta["Lp"] * 1e3, zp, "#d9d9d9"))  # the plate
    for xa, xb, zt, col in segs:
        xa, xb = max(xa, x0 - 2), min(xb, x1 + 2)
        if xb <= xa:
            continue
        # top face (a parallelogram receding in y) and front face
        P = [project(xa, 0, zt), project(xb, 0, zt), project(xb, W, zt), project(xa, W, zt)]
        ax.add_patch(plt.Polygon(P, closed=True, fc=col, ec="none", zorder=0))
        F = [project(xa, 0, zt), project(xb, 0, zt), project(xb, 0, zt - depth), project(xa, 0, zt - depth)]
        ax.add_patch(plt.Polygon(F, closed=True, fc=WALL2, ec="none", zorder=0.5))


def draw_tool(ax, meta, xt_mm, zl_mm):
    """The tool's outline at its front face (y = 0) and back face (y = W), in gray."""
    t = meta["tool"]
    W = meta["W"] * 1e3
    kw = dict(fc="#4d4d4d", ec="#262626", lw=0.6, alpha=0.55, zorder=5)
    # the back face (y = W) filled, behind the particles; the front face (y = 0) as an outline over them
    for yy, front in ((W, False), (0.0, True)):
        kw.update(fc="none" if front else "#9a9a9a", ec="#262626", lw=1.0 if front else 0.4,
                  alpha=0.9 if front else 1.0, zorder=5 if front else 1)
        if t in ("cord", "roller"):
            R = 1.5 if t == "cord" else meta.get("roller_r", 5e-3) * 1e3
            cx, cz = project(xt_mm, yy, zl_mm + R)
            ax.add_patch(plt.Circle((cx, cz), R, **kw))
            if t == "cord":                                # the clamp above the cord's center line
                x0, z0 = project(xt_mm - 2.0, yy, zl_mm + 1.5)
                ax.add_patch(plt.Rectangle((x0, z0), 4.0, 6.0, **kw))
        elif t in ("steel", "rubber"):
            th = 1.0 if t == "steel" else 2.0
            x0, z0 = project(xt_mm - th, yy, zl_mm)
            ax.add_patch(plt.Rectangle((x0, z0), th, 6.0, **kw))
        elif t == "brush":
            x0, z0 = project(xt_mm - 0.33, yy, zl_mm)
            ax.add_patch(plt.Rectangle((x0, z0), 0.36, 3.0, **kw))
            x0, z0 = project(xt_mm - 0.6, yy, zl_mm + 3.0)
            ax.add_patch(plt.Rectangle((x0, z0), 0.75, 3.0, **kw))


def draw_particles(ax, s, x0, x1, px_per_mm, norm):
    x, y, z, r = s["x"] * 1e3, s["y"] * 1e3, s["z"] * 1e3, s["r"] * 1e3
    sel = (x + r > x0 - 0.5) & (x - r < x1 + 0.5) & (z > -2.5)
    x, y, z, r = x[sel], y[sel], z[sel], r[sel]
    o = np.argsort(-y + 1e-3 * z)                        # far side first; lower first at equal depth
    X, Z = project(x[o], y[o], z[o])
    size = (2 * r[o] * px_per_mm * 72.0 / 100.0) ** 2    # marker diameter in points (dpi 100)
    ax.scatter(X, Z, s=size, c=2 * r[o] * 1e3, cmap=CMAP, norm=norm, linewidths=0.15, edgecolors="#0e3d7e",
               zorder=2)


def parse_cases(items):
    out = []
    for it in items:
        if ":" in it and not os.path.isdir(it):
            d, lab = it.split(":", 1)
        else:
            d, lab = it, os.path.basename(it.rstrip("/"))
        out.append((d, lab))
    return out


def anim(out, cases, layer, window, every, fps, width_px=1100):
    metas = [load_meta(d) for d, _ in cases]
    fl = [frames(d, layer) for d, _ in cases]
    n = min(len(f) for f in fl)
    if n == 0:
        raise SystemExit("no frames for layer %d" % layer)
    W = max(m["W"] for m in metas) * 1e3
    win_h = 2.2 + OB * W
    panel_h = win_h / (window + OB * W) * width_px
    fig_h = len(cases) * panel_h + 60
    fig = plt.figure(figsize=(width_px / 100, fig_h / 100), dpi=100)
    norm = Normalize(20, 70)
    axes = [fig.add_axes([0.0, 1 - (i + 1) * panel_h / fig_h, 1.0, panel_h / fig_h]) for i in range(len(cases))]
    from matplotlib.animation import FuncAnimation, PillowWriter

    def draw(i):
        for ax, (d, lab), m, f in zip(axes, cases, metas, fl):
            ax.clear()
            s = np.load(f[min(i, len(f) - 1)])
            xt = float(s["tool"][0]) * 1e3 if "tool" in s.files else 0.0
            zl = float(s["tool"][1]) * 1e3 if "tool" in s.files else 0.0
            x0 = xt - 0.70 * window
            x1 = x0 + window
            ax.set_xlim(x0, x1 + OB * W)
            ax.set_ylim(-0.45, win_h - 0.45)
            ax.set_aspect("equal")
            ax.axis("off")
            draw_bed(ax, m, layer, x0, x1, win_h)
            px_per_mm = width_px / (window + OB * W)
            draw_particles(ax, s, x0, x1, px_per_mm, norm)
            draw_tool(ax, m, xt, zl)
            t_ms = (i + 1) * m["frame_dt"] * 1e3
            ax.text(0.005, 0.97, f"{lab}", transform=ax.transAxes, va="top", fontsize=11, color=INK,
                    fontweight="bold")
            ax.text(0.005, 0.80, f"layer {layer + 1}, {m['dz'] * 1e6:.0f} µm, {m['v'] * 1e3:.0f} mm/s; "
                    f"tool at x = {xt:.1f} mm (plate 0–{m['Lp'] * 1e3:.0f} mm)", transform=ax.transAxes, va="top",
                    fontsize=8.5, color=INK2)
        return []

    anim_ = FuncAnimation(fig, draw, frames=range(0, n, every), blit=False)
    anim_.save(out, writer=PillowWriter(fps=fps), dpi=100)
    plt.close(fig)
    print("wrote", out, n // every, "frames")


def tops(out, cases, layer, px=5e-6, fresh=False):
    """Top views of the measured zone after layer `layer`: the diameter of the topmost particle per pixel. fresh: color
    only the particles laid in this layer (its dose); older powder on top shows light gray, bare plate dark gray."""
    rows = len(cases)
    fig, axes = plt.subplots(rows, 1, figsize=(11, 1.15 * rows + 1.3), squeeze=False)
    norm = Normalize(20, 70)
    for ax, (d, lab) in zip(axes[:, 0], cases):
        m = load_meta(d)
        p = os.path.join(d, f"layer_{layer:02d}.npz")
        if not os.path.exists(p):
            ax.set_axis_off()
            ax.text(0.01, 0.5, f"{lab}: layer {layer + 1} not run yet", transform=ax.transAxes)
            continue
        s = np.load(p)
        x, y, z, r = (s[k].astype(float) for k in ("x", "y", "z", "r"))
        fam = s["family"].astype(int)
        Lp, W = m["Lp"], m["W"]
        edge = min(1e-3, 0.15 * Lp)
        x0, x1 = edge, Lp - edge
        nx, ny = int((x1 - x0) / px), int(W / px)
        hm = np.full((ny, nx), -np.inf)
        dm = np.full((ny, nx), np.nan)
        xs = x0 + (np.arange(nx) + 0.5) * px
        ys = (np.arange(ny) + 0.5) * px
        sel = (x + r > x0) & (x - r < x1) & ~((fam == 60) & (np.abs(2 * r - 30e-6) < 1e-7))
        for xi, yi, zi, ri, fi in zip(x[sel], y[sel], z[sel], r[sel], fam[sel]):
            ix0, ix1 = max(0, int((xi - ri - x0) / px)), min(nx, int((xi + ri - x0) / px) + 2)
            iy0, iy1 = max(0, int((yi - ri) / px)), min(ny, int((yi + ri) / px) + 2)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            dx = xs[ix0:ix1][None, :] - xi
            dy = ys[iy0:iy1][:, None] - yi
            h2 = ri * ri - dx * dx - dy * dy
            top = np.where(h2 > 0, zi + np.sqrt(np.maximum(h2, 0)), -np.inf)
            blk = hm[iy0:iy1, ix0:ix1]
            upd = top > blk
            blk[upd] = top[upd]
            dm[iy0:iy1, ix0:ix1][upd] = 2 * ri * 1e6 if (not fresh or fi == layer) else -1.0
        img = np.ma.masked_invalid(np.where(dm < 0, np.nan, dm))
        ax.set_facecolor("#9e9e9e")
        if fresh:
            old = np.ma.masked_where(~(dm < 0), np.ones_like(dm))
            ax.imshow(old, cmap=LinearSegmentedColormap.from_list("old", ["#dcdcdc", "#dcdcdc"]), origin="lower",
                      extent=(x0 * 1e3, x1 * 1e3, 0, W * 1e3), interpolation="nearest", aspect="equal")
            cov = float(np.mean(dm > 0))
            lab = f"{lab}: this layer's powder is on top over {cov:.0%} of the plate"
        ax.imshow(img, cmap=CMAP, norm=norm, origin="lower", extent=(x0 * 1e3, x1 * 1e3, 0, W * 1e3),
                  interpolation="nearest", aspect="equal")
        ax.set_yticks([])
        ax.tick_params(colors=INK2, labelsize=8)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_title(lab, loc="left", fontsize=9.5, color=INK, pad=3)
    axes[-1, 0].set_xlabel("x along the stroke (mm)", fontsize=9, color=INK2)
    cax = fig.add_axes([0.55, 0.06, 0.4, 0.014])
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=CMAP), cax=cax, orientation="horizontal")
    cb.set_label("diameter of the top particle (µm); " + ("light gray: older powder on top; dark gray: bare plate"
                 if fresh else "gray: bare"), fontsize=8, color=INK2)
    cb.ax.tick_params(labelsize=7, colors=INK2)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(out, dpi=130)
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["anim", "tops"])
    ap.add_argument("out")
    ap.add_argument("cases", nargs="+")
    ap.add_argument("--layer", type=int, default=0)
    ap.add_argument("--fresh", action="store_true", help="tops: color only this layer's powder")
    ap.add_argument("--window", type=float, default=5.0, help="mm of strip in view (anim)")
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--fps", type=int, default=12)
    a = ap.parse_args()
    cs = parse_cases(a.cases)
    if a.cmd == "anim":
        anim(a.out, cs, a.layer, a.window, a.every, a.fps)
    else:
        tops(a.out, cs, a.layer, fresh=a.fresh)
