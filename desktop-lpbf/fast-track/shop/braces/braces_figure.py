"""Decision 18's braces in three views, from the same numbers as the checks: out/braces.png.

    python braces_figure.py      (after braces_cad.py; about a minute, most of it reading the Wiegmann's STEP)

A, the front portal seen from the front: the front diagonal on its two 14014 pivots, as it goes on the list (it runs up
   to the left post), and as first drawn from g4b (dashed), which meets the lid switch on the box's front wall.
B, the back portal seen from the front: g5m's back diagonal, just over the lid, and g5c's one change, a 30-2570 knee at
   the back right in place of the 120 mm pivoted knee.
C, a section through the lid's left end, seen from the left: the lid at 0, 21 (needed), 23 and 24.5 degrees (MK-10c's
   hasp stop) under the back diagonal.
The frame's numbers are frame_beam_model.py's (read from cad/ft_model.py); the diagonals' pins are braces_cad.py's; the
box and lid are the maker's STEP placed by shop/box-feet/feet_geom.py (braces_cad.wiegmann()).
"""
import json
import math
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402
from scipy.spatial import ConvexHull  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import frame_beam_model as F  # noqa: E402

BLUE, ORANGE = "#257de0", "#f47230"          # categorical slots 1 and 2 (validated: dataviz palette, light)
INK, INK2, GRID = "#191919", "#666666", "#d9d9d9"
FRAME_FILL, BOX_FILL = "#e6e6e6", "#f3f3f3"

CAD = json.load(open(HERE / "out" / "braces_cad.json"))
G5, G5M, G5C = (CAD[f"four_post_braced_front_g5{v}"] for v in ("", "m", "c"))
SWITCH = dict(x=(116.5, 147.5), y=(-138.0, -107.4), z=(38.7, 143.7))      # the lid switch (S5), as the model draws it
HINGE = (190.55, 146.85)                                                   # the Wiegmann lid's hinge axis (y, z)
UX, HP, H = F.UX, F.HP, F.H
ZB_BEAM = F.Z_BEAM - H                                                     # the cross-beams' bottom face
Z_FOOT = F.ZB + F.FOOT_T


def bar(ax, p, q, w=30.0, ext=0.0, **kw):
    """A w-wide member between points p and q (x, z), extended ext beyond each."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    u = (q - p) / np.linalg.norm(q - p)
    n = np.array([-u[1], u[0]]) * w / 2
    a, b = p - u * ext, q + u * ext
    ax.add_patch(Polygon([a + n, b + n, b - n, a - n], closed=True, **kw))


def brace(ax, pins, color, ls="-", lw=1.4, fill=True):
    """A square-cut diagonal between its 14014 pins: the profile stops 22.5 mm short of each pin."""
    (xa, _, za), (xb, _, zb) = pins
    p, q = np.array([xa, za]), np.array([xb, zb])
    u = (q - p) / np.linalg.norm(q - p)
    bar(ax, p + 22.5 * u, q - 22.5 * u, fc=color if fill else "none", ec=color, lw=lw, ls=ls,
        alpha=0.9 if fill else 1.0, zorder=4)
    for c in (p, q):
        ax.add_patch(plt.Circle(c, 9.0, fc="white", ec=color, lw=lw, ls=ls, zorder=5))


def frame(ax, back):
    z0 = F.Z_RT if back else Z_FOOT
    for x in UX:
        ax.add_patch(Rectangle((x - HP, z0), 2 * HP, F.Z_TOP - z0, fc=FRAME_FILL, ec=INK2, lw=0.8, zorder=2))
    ax.add_patch(Rectangle((UX[0] + HP, ZB_BEAM), UX[1] - UX[0] - 2 * HP, 2 * H, fc=FRAME_FILL, ec=INK2, lw=0.8,
                           zorder=2))


def knee_support(ax, x0, s, L, **kw):
    kf = (L - 30.0) / math.sqrt(2)
    bar(ax, (x0, ZB_BEAM - kf), (x0 + s * kf, ZB_BEAM), w=30.0, ext=10.0, **kw)


def knee_pivot(ax, x0, s, **kw):
    L = 120.0
    bar(ax, (x0 + s * 22.5, ZB_BEAM - L + 22.5), (x0 + s * (L - 22.5), ZB_BEAM - 22.5), w=30.0, ext=-22.5 + 30.5, **kw)


def hull2(v, i, j):
    pts = v[:, [i, j]]
    return pts[ConvexHull(pts).vertices]


def main():
    import braces_cad as BC                                  # noqa: PLC0415  (imports cad/ft_model: slow, so here)
    body, names, lid_mesh = BC.wiegmann()
    lid0 = lid_mesh(0.0)[0]

    fig, axs = plt.subplots(1, 3, figsize=(16.5, 7.2), gridspec_kw=dict(width_ratios=[1.0, 1.0, 0.72]))
    for ax in axs:
        ax.set_aspect("equal")
        ax.grid(True, color=GRID, lw=0.5)
        ax.set_axisbelow(True)
        for s in ax.spines.values():
            s.set_color(GRID)
        ax.tick_params(colors=INK2, labelsize=8)

    # A: the front portal
    ax = axs[0]
    frame(ax, back=False)
    for x0, s in ((UX[0] + HP, 1), (UX[1] - HP, -1)):
        knee_support(ax, x0, s, 160.0, fc=FRAME_FILL, ec=INK2, lw=0.8, zorder=2)
    for i, (v, f) in body.items():
        if names.get(i, "") in ("tub", "feet", "hinge") or v[:, 1].min() < -60:
            ax.add_patch(Polygon(hull2(v, 0, 2), closed=True, fc=BOX_FILL, ec="#b3b3b3", lw=0.6, zorder=1))
    ax.add_patch(Polygon(hull2(lid0, 0, 2), closed=True, fc=BOX_FILL, ec="#b3b3b3", lw=0.6, zorder=1))
    sx, sz = SWITCH["x"], SWITCH["z"]
    ax.add_patch(Rectangle((sx[0], sz[0]), sx[1] - sx[0], sz[1] - sz[0], fc="white", ec=INK, lw=1.0, hatch="////",
                           zorder=3))
    ax.annotate("lid switch (S5) on the\nbox's front wall", (sx[1], sz[1] - 10), (175, 265), fontsize=8, color=INK,
                arrowprops=dict(arrowstyle="-", color=INK, lw=0.6))
    brace(ax, G5["diagonals"][0]["pins"], INK2, ls=(0, (4, 3)), fill=False, lw=1.0)
    brace(ax, G5M["diagonals"][0]["pins"], BLUE)
    ax.text(-200, 110, "front diagonal, 487.6 mm (g5m and g5c)", fontsize=8.5, color=INK, rotation=-36.2,
            rotation_mode="anchor", ha="left", va="bottom")
    ax.annotate("as first drawn (g5): meets the\nlid switch, 1,074 mm³ in common", (125, 80), (-150, -262),
                fontsize=8, color=INK2, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    ax.set_title("A. Front portal, seen from the front", fontsize=10, color=INK, loc="left")

    # B: the back portal
    ax = axs[1]
    frame(ax, back=True)
    knee_pivot(ax, UX[0] + HP, 1, fc=FRAME_FILL, ec=INK2, lw=0.8, zorder=2)
    knee_pivot(ax, UX[1] - HP, -1, fc="none", ec=INK2, lw=0.8, ls=(0, (3, 2)), zorder=2)
    knee_support(ax, UX[1] - HP, -1, 320.0, fc=ORANGE, ec=ORANGE, lw=1.0, alpha=0.9, zorder=4)
    for i, (v, f) in body.items():
        ax.add_patch(Polygon(hull2(v, 0, 2), closed=True, fc=BOX_FILL, ec="#b3b3b3", lw=0.6, zorder=1))
    ax.add_patch(Polygon(hull2(lid0, 0, 2), closed=True, fc=BOX_FILL, ec="#b3b3b3", lw=0.6, zorder=1))
    brace(ax, G5M["diagonals"][1]["pins"], BLUE)
    ax.text(-200, 228, "back diagonal, 388.9 mm (g5m only)", fontsize=8.5, color=INK, rotation=7.7,
            rotation_mode="anchor")
    ax.annotate("g5c: 80/20 30-2570 here\n(the 120 mm pivoted knee\ncomes out)", (120, 330), (40, 20), fontsize=8,
                color=INK, arrowprops=dict(arrowstyle="-", color=INK, lw=0.6))
    ax.annotate("lid top, 168", (-150, 168), (-150, 95), fontsize=8, color=INK2,
                arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    ax.annotate("MK-09's plate, x = -81.5:\na left 30-2570 would\ntouch it", (-81.5, ZB_BEAM), (-160, 262),
                fontsize=8, color=INK2, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    ax.set_title("B. Back portal, seen from the front", fontsize=10, color=INK, loc="left")

    # C: section at the lid's left end, seen from the left (y to the right is toward the back)
    ax = axs[2]
    xs = -213.2
    for i, (v, f) in body.items():
        if names.get(i, "") in ("tub",):
            ax.add_patch(Polygon(hull2(v, 1, 2), closed=True, fc=BOX_FILL, ec="#b3b3b3", lw=0.6, zorder=1))
    for x_, yp in ((UX[0], F.YF), (UX[0], F.RY[1])):
        z0 = Z_FOOT if yp < 0 else F.Z_RT
        ax.add_patch(Rectangle((yp - HP, z0), 2 * HP, F.Z_TOP - z0, fc=FRAME_FILL, ec=INK2, lw=0.8, zorder=0.5))
    (xa, _, za), (xb, _, zb) = G5M["diagonals"][1]["pins"]
    zc = za + (xs - xa) * (zb - za) / (xb - xa)
    hz = 15.0 / math.cos(math.atan2(zb - za, xb - xa))
    ax.add_patch(Rectangle((F.RY[1] - 15, zc - hz), 30, 2 * hz, fc=BLUE, ec=BLUE, zorder=4))
    ax.text(235, 262, "back diagonal\n(section at the\nlid's left end)", fontsize=8, color=INK, ha="right",
            va="bottom")
    (xa, _, za), (xb, _, zb) = G5M["diagonals"][0]["pins"]
    zc2 = za + (xs - xa) * (zb - za) / (xb - xa)
    hz2 = 15.0 / math.cos(math.atan2(zb - za, xb - xa))
    ax.add_patch(Rectangle((F.YF - 15, zc2 - hz2), 30, 2 * hz2, fc=BLUE, ec=BLUE, zorder=4))
    ax.text(F.YF + 20, zc2 - 5, "front diagonal", fontsize=8, color=INK)
    for deg, ls, lab, at in ((0.0, "-", "closed", None), (21.0, (0, (4, 2)), "21°, needed", (-195, 215)),
                             (23.0, "-", "23°: meets the back diagonal", (-195, 318)),
                             (24.5, (0, (1, 2)), "24.5°: MK-10c's hasp stop today", (-195, 298))):
        v = lid_mesh(deg)[0]
        pts = hull2(v, 1, 2)
        c_ = INK if deg in (0.0, 23.0) else INK2
        ax.add_patch(Polygon(pts, closed=True, fc="none", ec=c_, lw=0.9, ls=ls, zorder=3))
        tip = pts[np.argmax(pts[:, 1])]
        if at is None:
            ax.text(-80, 172, lab, fontsize=7.5, color=c_, ha="left", va="bottom")
        else:
            ax.annotate(lab, tip, at, fontsize=7.5, color=c_, ha="left", va="center",
                        arrowprops=dict(arrowstyle="-", color=c_, lw=0.5))
    ax.plot(*HINGE, marker="o", ms=4, color=INK, zorder=5)
    ax.text(HINGE[0] + 8, HINGE[1] - 14, "hinge", fontsize=7.5, color=INK2)
    ax.set_xlim(-200, 240)
    ax.set_ylim(-60, 345)
    ax.set_title("C. Section at the lid's left end, from the left", fontsize=10, color=INK, loc="left")
    ax.set_xlabel("y, mm (front to back)", fontsize=8, color=INK2)

    for ax in axs[:2]:
        ax.set_xlim(-340, 290)
        ax.set_ylim(-280, 520)
        ax.set_xlabel("x, mm (left to right)", fontsize=8, color=INK2)
    axs[0].set_ylabel("z, mm above the powder plane", fontsize=8, color=INK2)
    handles = [Rectangle((0, 0), 1, 1, fc=BLUE, ec=BLUE), Rectangle((0, 0), 1, 1, fc=ORANGE, ec=ORANGE),
               Rectangle((0, 0), 1, 1, fc=FRAME_FILL, ec=INK2), Rectangle((0, 0), 1, 1, fc=BOX_FILL, ec="#b3b3b3")]
    fig.legend(handles, ["decision 18's diagonals on 14014 pivots (on the list: g5m)",
                         "g5c's change: a 30-2570 knee, back right (recommended, with no back diagonal)",
                         "frame as drawn (g3)", "Wiegmann box and lid (maker's STEP)"],
               loc="lower center", ncol=4, fontsize=8.5, frameon=False, labelcolor=INK)
    fig.suptitle("Decision 18: the portal braces (shop/braces)", fontsize=12, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.05, 1, 0.97))
    fig.savefig(HERE / "out" / "braces.png", dpi=130)
    print("out/braces.png")


if __name__ == "__main__":
    main()
