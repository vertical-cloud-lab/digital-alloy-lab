"""Context map: where DIII-D's printed metal parts sit, on one schematic poloidal cross-section.

Nine catalog rows are printed parts that went into DIII-D. They sit at different toroidal angles; this map projects them
onto one poloidal plane. What the sources state about position, and what is our estimate:

- HFS lower-hybrid launcher: on the center post behind the protection tiles, top of the launcher at the midplane, within
  a 3 x 3 tile area (tiles about 12.5 cm) [diii-d-hfs-lhcd-grcop84-launcher-module S1, S3].
- Reflectometer horn antennas: set into a graphite tile on the HFS wall; the extended pair sits behind the thicker
  tiles fitted for the launcher [diii-d-grcop84-reflectometer-horn-antennas S1]. Height on the wall: est.
- Helicon antenna (and the printed stripline at each end): on the outer wall just above the midplane
  [diii-d-helicon-am-inconel-stripline-inner-conductor S1]; R about 2.27 m (arXiv 2606.22141). Poloidal extent: est.
- LLAMA head: in the primary vacuum below the midplane, camera views 77 cm below it
  [diii-d-llama-am-inconel-septum-and-shutter S1].
- DiMES (four rows of printed samples, one of them the W capillary porous structure at the strike point) and the
  printed tile pair: lower divertor floor. R = 1.485 m for DiMES and the tile row radius are est., as in
  build_context.py.

The vessel outline and the plasma shape are schematic (est.), not DIII-D drawings or an equilibrium.

    python context/build_diiid_map.py      (any Python with matplotlib)
writes context/diii-d-map.png
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent

# light-mode roles (dataviz reference palette); the three hues validate all-pairs, and every mark is direct-labeled
SURFACE, TEXT, TEXT2, RULE = "#ffffff", "#191919", "#666666", "#9c9c9c"
W, GRCOP, INCONEL = "#257de0", "#f47230", "#00b894"   # slots 1-3: tungsten, GRCop-84, Inconel
MARK = {W: "s", GRCOP: "^", INCONEL: "o"}              # secondary encoding, so identity is never color alone

# schematic first-wall outline (R, Z) in m, est.
WALL = [(1.016, -1.12), (1.016, 1.10), (1.06, 1.22), (1.16, 1.31), (1.32, 1.36), (1.52, 1.36), (1.70, 1.26),
        (1.92, 1.05), (2.12, 0.78), (2.27, 0.48), (2.35, 0.20), (2.37, 0.0), (2.35, -0.20), (2.27, -0.48),
        (2.12, -0.78), (1.95, -1.00), (1.78, -1.17), (1.66, -1.25), (1.14, -1.25)]
FLOOR_Z = -1.25
R_DIMES, R_TILES = 1.485, 1.32          # est.
XPT = (1.36, -1.00)                     # schematic X-point


def bezier(p0, p1, p2, p3, n=60):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = map(np.asarray, (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def separatrix():
    """Upper half: a D shape; lower half: two curves meeting at the X-point; legs to the floor (schematic)."""
    r0, a, kap, dlt = 1.665, 0.615, 1.52, 0.35
    th = np.linspace(0, np.pi, 120)
    upper = np.c_[r0 + a * np.cos(th + dlt * np.sin(th)), kap * a * np.sin(th)]     # outer midplane -> inner midplane
    rin, rout = upper[-1, 0], upper[0, 0]
    out_leg = np.array([R_DIMES, FLOOR_Z])          # outer strike point on DiMES
    in_leg = np.array([1.075, -1.18])              # inner strike point on the inner corner
    x = np.array(XPT)
    d_in = (out_leg - x) / np.linalg.norm(out_leg - x)   # the inner-lower branch continues into the outer leg
    d_out = (x - in_leg) / np.linalg.norm(x - in_leg)    # the outer-lower branch continues into the inner leg
    lower_in = bezier((rin, 0.0), (rin, -0.35), x - 0.35 * d_in, x)      # control points keep both curves convex
    lower_out = bezier(x, x + 0.40 * d_out, (rout, -0.25), (rout, 0.0))
    lcfs = np.vstack([upper, lower_in, lower_out])
    legs = [np.vstack([x, out_leg]), np.vstack([x, in_leg])]
    return lcfs, legs


def wall_point_at_z(z, side):
    """R of the outline at height z on the outboard ('out') side, by linear interpolation of the outer arc."""
    pts = [p for p in WALL if p[0] > 1.6] if side == "out" else None
    pts = sorted(pts, key=lambda p: p[1])
    zs, rs = [p[1] for p in pts], [p[0] for p in pts]
    return float(np.interp(z, zs, rs))


def callout(ax, xy, text_xy, title, sub, color, ha):
    ax.annotate("", xy=xy, xytext=text_xy, arrowprops=dict(arrowstyle="-", color=RULE, lw=0.9,
                                                            shrinkA=0, shrinkB=3))
    dx = -0.05 if ha == "right" else 0.05
    ax.plot([text_xy[0]], [text_xy[1]], marker=MARK[color], ms=9, color=color, mec=SURFACE, mew=1.5, zorder=6)
    ax.text(text_xy[0] + dx, text_xy[1] + 0.035, title, ha=ha, va="bottom", fontsize=10.5, color=TEXT,
            fontweight="bold")
    ax.text(text_xy[0] + dx, text_xy[1] + 0.02, sub, ha=ha, va="top", fontsize=9, color=TEXT2, linespacing=1.35)


def main():
    fig, ax = plt.subplots(figsize=(11.0, 9.0), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    ax.set_aspect("equal")
    ax.set_xlim(-0.45, 3.75)
    ax.set_ylim(-1.86, 1.55)
    ax.axis("off")

    lcfs, legs = separatrix()
    ax.add_patch(Polygon(lcfs, closed=True, facecolor="#f2f2f2", edgecolor=RULE, lw=1.2, zorder=1))
    for leg in legs:
        ax.plot(leg[:, 0], leg[:, 1], color=RULE, lw=1.2, zorder=1)
    ax.add_patch(Polygon(WALL, closed=True, facecolor="none", edgecolor="#7a7a7a", lw=2.4, zorder=2,
                         joinstyle="round"))
    ax.plot([1.03, 2.42], [0, 0], ls=(0, (4, 3)), color=RULE, lw=0.8, zorder=0)
    ax.text(2.45, 0.0, "midplane", ha="left", va="center", fontsize=8.5, color=TEXT2)
    ax.text(1.69, 0.30, "plasma", ha="center", va="center", fontsize=10, color=TEXT2, style="italic")
    ax.text(1.69, 0.17, "(lower single null)", ha="center", va="center", fontsize=8.5, color=TEXT2)
    ax.text(1.016 - 0.03, 1.02, "center post\n(HFS)", ha="right", va="center", fontsize=8.5, color=TEXT2)
    ax.text(2.40, 0.86, "outer wall\n(LFS)", ha="left", va="center", fontsize=8.5, color=TEXT2)

    # parts, drawn as thick marks on the wall (positions as in the module docstring)
    lw_part = 6.5
    ax.plot([1.026, 1.026], [-0.375, 0.0], color=GRCOP, lw=lw_part, solid_capstyle="butt", zorder=4)   # LHCD
    ax.add_patch(Rectangle((1.020, 0.10), 0.05, 0.10, facecolor=GRCOP, edgecolor=SURFACE, lw=1.2, zorder=4))  # horns
    zh = np.linspace(0.05, 0.28, 20)
    ax.plot([wall_point_at_z(z, "out") - 0.012 for z in zh], zh, color=INCONEL, lw=lw_part,
            solid_capstyle="butt", zorder=4)                                                          # helicon
    zl = -0.77
    rl = wall_point_at_z(zl, "out")
    ax.add_patch(Rectangle((rl - 0.11, zl - 0.035), 0.11, 0.07, facecolor=INCONEL, edgecolor=SURFACE, lw=1.2,
                           zorder=4))                                                                 # LLAMA
    ax.plot([R_TILES - 0.07, R_TILES + 0.07], [FLOOR_Z + 0.012] * 2, color=W, lw=lw_part,
            solid_capstyle="butt", zorder=4)                                                          # tiles
    ax.add_patch(Rectangle((R_DIMES - 0.024, FLOOR_Z - 0.02), 0.048, 0.035, facecolor=W, edgecolor=SURFACE,
                           lw=1.2, zorder=5))                                                         # DiMES

    callout(ax, (1.07, 0.15), (0.80, 0.62), "Reflectometer horn antennas",
            "two pairs, GRCop-84\nin DIII-D since 2022", GRCOP, "right")
    callout(ax, (1.03, -0.19), (0.80, -0.30), "HFS lower-hybrid launcher",
            "8 GRCop-84 modules, top at the midplane\ninstalled 2024", GRCOP, "right")
    callout(ax, (R_TILES - 0.03, FLOOR_Z + 0.02), (0.80, -1.50), "Printed tungsten tile pair",
            "EB-PBF W, lower divertor\n74 H-mode discharges, 2026", W, "right")
    callout(ax, (R_DIMES + 0.01, FLOOR_Z - 0.02), (1.95, -1.55), "DiMES sample head (4 catalog rows)",
            "6 mm buttons of LPBF W, LPBF W-10Ta and EB-PBF W,\n"
            "and a W capillary structure holding lithium,\nexposed at the strike point", W, "left")
    callout(ax, (wall_point_at_z(0.17, "out") - 0.02, 0.17), (2.62, 0.52), "Helicon antenna striplines",
            "printed Inconel inner conductor, one at\neach end of the 30-module antenna; since 2020",
            INCONEL, "left")
    callout(ax, (rl - 0.11, zl), (2.62, -0.62), "LLAMA camera head",
            "printed Inconel septum and shutter\nviews 77 cm below the midplane; since 2019", INCONEL, "left")

    # legend (material), scale bar, title, note
    lx, ly = -0.40, 1.42
    for i, (c, lab) in enumerate([(W, "Tungsten (W, W-10Ta)"), (GRCOP, "GRCop-84 (Cu-Cr-Nb)"),
                                  (INCONEL, "Inconel")]):
        ax.plot([lx + 0.04], [ly - 0.13 * i], marker=MARK[c], ms=9, color=c, mec=SURFACE, mew=1.5)
        ax.text(lx + 0.12, ly - 0.13 * i, lab, ha="left", va="center", fontsize=9.5, color=TEXT)
    ax.text(lx, ly + 0.11, "Printed alloy", ha="left", va="bottom", fontsize=9.5, color=TEXT2)
    sb_x, sb_y = 2.95, -1.20
    ax.plot([sb_x, sb_x + 0.5], [sb_y, sb_y], color=TEXT, lw=2)
    for xx in (sb_x, sb_x + 0.5):
        ax.plot([xx, xx], [sb_y - 0.025, sb_y + 0.025], color=TEXT, lw=1.2)
    ax.text(sb_x + 0.25, sb_y - 0.05, "0.5 m", ha="center", va="top", fontsize=9, color=TEXT)
    fig.text(0.04, 0.965, "Where DIII-D's printed metal parts sit", ha="left", va="top", fontsize=15, color=TEXT,
             fontweight="bold")
    fig.text(0.04, 0.93, "Nine catalog rows, drawn on one poloidal cross-section (schematic)", ha="left", va="top",
             fontsize=10.5, color=TEXT2)
    fig.text(0.04, 0.035, "The parts sit at different toroidal angles. Vessel, plasma and the positions not stated "
             "in the sources are estimates, not DIII-D drawings.", ha="left", va="bottom", fontsize=8.5, color=TEXT2)
    out = HERE / "diii-d-map.png"
    fig.savefig(out, facecolor=SURFACE)
    print("wrote", out)


if __name__ == "__main__":
    main()
