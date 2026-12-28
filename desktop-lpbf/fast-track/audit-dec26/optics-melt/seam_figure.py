"""Figure for finding F2: where the inward rule ends hatch vectors on the three T3 flat bars, summed over all layers.

Run:  python seam_figure.py   (writes img/inward-seam-t3.png; needs matplotlib)
"""
from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle

import inward_seam as S

HERE = pathlib.Path(__file__).resolve().parent
RAMP = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]     # one hue, light to dark
TEXT, TEXT2, SURFACE = "#191919", "#666666", "#ffffff"


def specimen_outline(cy):
    """ASTM E8 sub-size flat specimen in plan: 100 long, grips 10 wide, reduced section 32 x 6, R6 fillets."""
    R, half_w, half_g, half_red, half_len = 6.0, 3.0, 5.0, 16.0, 50.0
    # the fillet runs from the reduced section's end to the grip's width
    dx = np.sqrt(R ** 2 - (R - (half_g - half_w)) ** 2)
    a = np.linspace(-np.pi / 2, -np.pi / 2 + np.arccos((R - (half_g - half_w)) / R), 20)
    fx, fy = half_red + R * np.cos(a) * 0 + R * np.sin(a + np.pi / 2), (half_w + R) + R * np.sin(a)
    top = np.r_[[-half_len], -(half_red + dx), -fx[::-1], fx, half_red + dx, [half_len]]
    ty = np.r_[[half_g], [half_g], fy[::-1], fy, [half_g], [half_g]]
    x = np.r_[top, top[::-1], top[0]]
    y = np.r_[ty, -ty[::-1], ty[0]]
    return x, y + cy


def main():
    path = S.FT / "process" / "out" / "build_t3_three_bars_11mm.npz"
    segs, kind, part, ptr, meta = S.load(path)
    feet = []
    for k in range(len(ptr) - 1):
        a, b = int(ptr[k]), int(ptr[k + 1])
        _, _, _, f, _ = S.turn(segs[a:b], kind[a:b])
        if len(f):
            feet.append(f)
    feet = np.vstack(feet)
    xe, ye = np.arange(-56, 57, 1.0), np.arange(-16, 34, 1.0)
    H, _, _ = np.histogram2d(feet[:, 0], feet[:, 1], bins=[xe, ye])
    H = np.ma.masked_equal(H.T, 0)

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": TEXT, "axes.labelcolor": TEXT2,
                         "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.edgecolor": "#cccccc"})
    fig, ax = plt.subplots(figsize=(10.5, 5.6), dpi=150, facecolor=SURFACE)
    cmap = LinearSegmentedColormap.from_list("blue_seq", RAMP)
    im = ax.pcolormesh(xe, ye, H, cmap=cmap, vmin=0, vmax=float(H.max()), linewidth=0, rasterized=True)
    for cy, name, n, share in ((-7.5, "bar 1", 13811, 65), (8.5, "bar 2", 8483, 41), (24.5, "bar 3", 6036, 29)):
        ax.add_patch(Rectangle((-52, cy - 6.5), 104, 13, fill=False, ec=TEXT2, lw=0.8))
        x, y = specimen_outline(cy)
        ax.plot(x, y, color=TEXT, lw=1.1)
        ax.text(54.5, cy, f"{name}\n{n:,} end pairs in the\nreduced section,\non {share} % of layers", va="center", ha="left",
                fontsize=8.5, color=TEXT)
    ax.plot([0], [-30], marker="+", ms=11, mew=1.6, color=TEXT)
    ax.text(2.5, -30, "lens axis: every layer's seam is a straight line through this point", va="center", fontsize=8.5,
            color=TEXT)
    ax.annotate("gray: the 104 x 13 mm blank\nblack: the machined specimen", xy=(-52, -14), xytext=(-55.5, -25),
                fontsize=8.5, color=TEXT2, va="center")
    ax.set_xlim(-57, 92)
    ax.set_ylim(-34, 33.5)
    ax.set_aspect("equal")
    ax.set_xticks(range(-50, 51, 25))
    ax.set_xlabel("x along the bars, mm (machine frame)", loc="left")
    ax.set_ylabel("y, mm")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_bounds(-57, 57)
    cb = fig.colorbar(im, ax=ax, orientation="horizontal", fraction=0.05, pad=0.13, aspect=45, shrink=0.62, anchor=(0.0, 0.5))
    cb.set_label("pairs of hatch-vector ends per mm², summed over the 366 layers (white: none)", color=TEXT2)
    cb.outline.set_visible(False)
    ax.set_title("With the hatch turned toward the lens axis, vector ends land inside the gauge sections\n"
                 "T3 three-bar build as the supervisor would run it; as planned every hatch end is in the stock machined off",
                 loc="left", fontsize=10.5, color=TEXT)
    (HERE / "img").mkdir(exist_ok=True)
    fig.savefig(HERE / "img" / "inward-seam-t3.png", bbox_inches="tight", facecolor=SURFACE)
    print("max cell", float(H.max()), "pairs/mm2; total feet", len(feet))


if __name__ == "__main__":
    main()
