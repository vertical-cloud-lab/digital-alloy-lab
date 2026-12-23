#!/usr/bin/env python3
"""renders/cable_route.png: the top unit's camera cable, seen from the side and from the operator (#147).

Each solid is tessellated and its triangles drawn flat in the view's plane, so a part shows as its outline filled: the
machine (furnace, lid, cabinet) in grays, the top unit's printed and bought parts in their colors, and the cable's
center line (cable.route()) colored by stretch, with each stretch's length. The front view also shows the lid at the
angle where it comes nearest the top unit (lid_swing in housings.py), as a see-through gray.

    python cable_views.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
import numpy as np                                    # noqa: E402
from matplotlib.collections import PolyCollection     # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "viz3d"))
import cable as C                                     # noqa: E402
import housings as H                                  # noqa: E402
import model as MD                                    # noqa: E402

INK, INK2 = "#1f2328", "#59636e"
STRETCH_COL = {"in the pod": "#257de0", "along the rod": "#f47230", "rod to box": "#00b894", "in the box": "#f2a600"}
MACHINE = {"furnace_body": "#c9cdd2", "hood": "#b9bec4", "hood_window": "#30363d", "hood_knob": "#30363d",
           "hood_hinge": "#9aa1a9", "cabinet": "#a9bde3", "platform": "#d5d8dc"}


def tris(shape, tol=0.6) -> np.ndarray:
    vs, fs = shape.tessellate(tol, 0.4)
    v = np.array([[p.x, p.y, p.z] for p in vs])
    return v[np.array(fs)]


def draw(ax, shape, axes, color, alpha=1.0, z=1, lw=0.0):
    t = tris(shape)[:, :, axes]
    ax.add_collection(PolyCollection(t, facecolors=color, edgecolors=color if lw else "none", linewidths=lw,
                                     alpha=alpha, zorder=z, antialiased=False))


def hull(pts: np.ndarray) -> np.ndarray:
    """Convex hull of 2-D points (Andrew's monotone chain), counter-clockwise."""
    pts = sorted(map(tuple, np.round(pts, 3)))
    if len(pts) < 3:
        return np.array(pts)

    def half(ps):
        h = []
        for q in ps:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        return h
    lo, hi = half(pts), half(pts[::-1])
    return np.array(lo[:-1] + hi[:-1])


def main(out=HERE / "renders" / "cable_route.png"):
    g = H.top_geometry(MD)
    pl = H.placements(MD)["top"]
    P = [p for p in H.all_pieces(with_context=False) if p.unit == "top"]
    mparts = {p.name: p.shape for p in MD.hood_parts() + MD.furnace_parts() + MD.frame_parts() if p.name in MACHINE}
    res = C.budget(C.route(g))
    lid = H.lid_swing(H.all_pieces(with_context=False), MD)
    worst = min(lid, key=lambda a: lid[a]["gap_mm"])
    hinge = np.asarray(MD.HINGE, float)

    fig, axs = plt.subplots(1, 2, figsize=(16, 8.2), gridspec_kw=dict(width_ratios=[1.08, 1.0]))
    views = [(axs[0], (1, 2), "From the side (the operator is on the left)", (-330, 340), "front to back (mm)"),
             (axs[1], (0, 2), "From the operator", (-330, 250), "left to right (mm)")]
    for ax, axes, title, xlim, xl in views:
        depth = 1 if axes == (0, 2) else 0                    # the view's depth axis: y from the front, x from the side
        sign = -1.0 if axes == (0, 2) else 1.0                # draw the far things first
        order = sorted(mparts, key=lambda n: sign * float(np.mean(tris(mparts[n], 4.0)[:, :, depth])))
        for k, n in enumerate(order):
            draw(ax, mparts[n], list(axes), MACHINE[n], 1.0, 1 + 0.01 * k)
        if axes == (0, 2):                                    # the lid at its nearest to the top unit: its outline
            s = mparts["hood"].rotate(H.cq.Vector(*hinge), H.cq.Vector(*(hinge + np.array([0, -1.0, 0]))),
                                      float(worst))
            hp = hull(tris(s, 2.0)[:, :, list(axes)].reshape(-1, 2))
            ax.fill(hp[:, 0], hp[:, 1], facecolor="#6e7781", alpha=0.16, edgecolor="#57606a", lw=1.2, ls="--",
                    zorder=3)
        tp = sorted(P, key=lambda p: sign * float(np.mean(tris(H.moved(p.shape, pl), 4.0)[:, :, depth])))
        for k, p in enumerate(tp):
            if p.name == "camera_cable":
                continue
            s = H.moved(p.shape, pl)
            col = matplotlib.colors.to_hex(p.color)
            draw(ax, s, list(axes), col, 1.0, 4 + 0.01 * k)
        # the cable, by stretch
        for name, pts in C.route(g):
            q = np.array(pts)[:, list(axes)]
            ax.plot(q[:, 0], q[:, 1], color=STRETCH_COL[name], lw=3.2, zorder=8, solid_capstyle="round",
                    solid_joinstyle="round", label=f"{name}: {res['stretches_mm'][name]:.0f} mm")
        ax.set_xlim(*xlim)
        ax.set_ylim(1290, 1830)
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=13, color=INK, loc="left")
        ax.set_xlabel(xl, color=INK2)
        ax.tick_params(colors=INK2, labelsize=9)
        for sp in ax.spines.values():
            sp.set_color("#d0d7de")
        ax.grid(color="#eaeef2", lw=0.6, zorder=0)
    axs[0].set_ylabel("height off the floor (mm)", color=INK2)
    W = lambda p: g["base"] + p  # noqa: E731
    ann = dict(fontsize=10, color=INK, zorder=10)
    axs[0].annotate("lid window", xy=(g["window"][1], g["window"][2]), xytext=(-300, 1400), arrowprops=dict(
        arrowstyle="-", color=INK2, lw=0.8), **ann)
    axs[0].annotate("camera pod", xy=(g["board"][1], g["board"][2] + 10), xytext=(-310, 1760), arrowprops=dict(
        arrowstyle="-", color=INK2, lw=0.8), **ann)
    axs[0].annotate("cabinet top, 1603", xy=(330, H.M["cabinet_top"]), xytext=(215, 1570), **ann)
    axs[0].annotate("Pi + 5 in screen", xy=(195, 1660), xytext=(230, 1800), arrowprops=dict(
        arrowstyle="-", color=INK2, lw=0.8), **ann)
    axs[1].annotate(f"the lid {worst}° open:\nnearest the top unit, {lid[worst]['gap_mm']:.0f} mm",
                    xy=(-250, 1600), xytext=(-320, 1760), **ann)
    leg = axs[0].legend(loc="lower right", fontsize=10, frameon=True, title="camera cable", title_fontsize=10)
    leg.get_frame().set_edgecolor("#d0d7de")
    verdict = (f"Route {res['center_line_mm']:.0f} mm + {res['aim_slack_mm']:.0f} mm slack for aiming = "
               f"{res['needed_mm']:.0f} mm, of the 500 mm cable's {res['usable_mm']:.0f} mm between its plugs: "
               + (f"{res['spare_mm']:.0f} mm to spare" if res["reaches"] else f"{-res['spare_mm']:.0f} mm short"))
    fig.suptitle("Top unit: the camera cable from the Pi on the screen's back to the pod, Raspberry Pi's 500 mm cable",
                 x=0.01, ha="left", fontsize=15, color=INK, weight="bold")
    fig.text(0.01, 0.905, verdict, fontsize=12, color=INK)
    fig.tight_layout(rect=(0, 0.01, 1, 0.9))
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, dpi=110, facecolor="white")
    print(out, verdict)


if __name__ == "__main__":
    main()
