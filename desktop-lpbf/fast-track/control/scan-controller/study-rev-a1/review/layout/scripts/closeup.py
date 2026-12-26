#!/usr/bin/env python3
"""Close-up pictures of a board region from dump_board.py's JSON, one panel per board, for side-by-side comparison.

    python3 closeup.py out.png "title" cx cy half_width [half_height] --boards a.json:"rev A" b.json:"round 2"
                       [--layers F.Cu,In2.Cu,B.Cu] [--mark x,y[,label] ...] [--nets NET1,NET2] [--nofill]

Copper is drawn per layer in the colors below, vias as rings with their holes, pads with number and net. Nets given
with --nets are drawn in full color and everything else is dimmed.
"""
import argparse
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PatchCollection
from matplotlib.patches import Circle, Polygon as MPoly, Rectangle, FancyBboxPatch

COL = {"F.Cu": "#c83434", "In1.Cu": "#7f9f3f", "In2.Cu": "#c2a000", "B.Cu": "#3465a4"}
ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("title")
ap.add_argument("cx", type=float); ap.add_argument("cy", type=float); ap.add_argument("hw", type=float)
ap.add_argument("hh", type=float, nargs="?")
ap.add_argument("--boards", nargs="+", required=True)
ap.add_argument("--layers", default="F.Cu,In2.Cu,B.Cu")
ap.add_argument("--mark", nargs="*", default=[])
ap.add_argument("--nets", default="")
ap.add_argument("--nofill", action="store_true")
ap.add_argument("--labels", default="pads", help="pads | refs | none")
A = ap.parse_args()
hh = A.hh or A.hw
x0, x1, y0, y1 = A.cx - A.hw, A.cx + A.hw, A.cy - hh, A.cy + hh
layers = A.layers.split(",")
hi = set(n for n in A.nets.split(",") if n)


def inside(x, y, m=2.0):
    return x0 - m <= x <= x1 + m and y0 - m <= y <= y1 + m


fig, axes = plt.subplots(1, len(A.boards), figsize=(7.2 * len(A.boards), 7.2 * hh / A.hw + 0.6), squeeze=False)
for ax, spec in zip(axes[0], A.boards):
    path, label = spec.split(":", 1)
    B = json.load(open(path))
    ax.set_facecolor("#10151a")
    if not A.nofill:
        for z in B["zones"]:
            for l in layers[::-1]:
                for poly in z["filled"].get(l, []):
                    xs = [p[0] for p in poly["outer"]]
                    ys = [p[1] for p in poly["outer"]]
                    if max(xs) < x0 or min(xs) > x1 or max(ys) < y0 or min(ys) > y1:
                        continue
                    ax.add_patch(MPoly(poly["outer"], closed=True, facecolor=COL[l], edgecolor="none", alpha=0.16, zorder=1))
    for l in layers[::-1]:
        segs, widths, cols = [], [], []
        for t in B["tracks"]:
            if t["layer"] != l or not (inside(*t["start"]) or inside(*t["end"])):
                continue
            segs.append([t["start"], t["end"]])
            widths.append(t["width"])
            dim = hi and t["net"] not in hi
            cols.append((*matplotlib.colors.to_rgb(COL[l]), 0.25 if dim else 0.9))
        # line widths in data units: convert mm to points for this axes later
        ax._pending = getattr(ax, "_pending", []) + [(segs, widths, cols, 3 + layers[::-1].index(l))]
    pads_txt = []
    for f in B["footprints"]:
        if not inside(*f["pos"], m=30):
            continue
        for p in f["pads"]:
            if not inside(*p["pos"], m=3):
                continue
            if "F.Cu" not in p["layers"] and "B.Cu" not in p["layers"]:
                continue
            bb = p["bbox"]
            tht = p["drill"][0] > 0
            col = "#d9a441" if tht else ("#e07a7a" if "F.Cu" in p["layers"] else "#7aa2e0")
            dim = hi and p["net"] not in hi
            ax.add_patch(FancyBboxPatch((bb[0], bb[1]), bb[2] - bb[0], bb[3] - bb[1], boxstyle="round,pad=0,rounding_size=%.3f" % (0.2 * min(bb[2] - bb[0], bb[3] - bb[1])),
                                        facecolor=col, edgecolor="none", alpha=0.35 if dim else 0.85, zorder=8))
            if tht:
                ax.add_patch(Circle(p["pos"], p["drill"][0] / 2, facecolor="#10151a", edgecolor="none", zorder=9))
            if A.labels == "pads" and inside(*p["pos"], m=0):
                pads_txt.append((p["pos"], f'{p["num"]}\n{p["net"][:12]}'))
        if A.labels in ("pads", "refs") and inside(*f["pos"], m=0):
            ax.text(f["pos"][0], f["pos"][1], f["ref"], color="white", fontsize=8, ha="center", va="center", zorder=20,
                    fontweight="bold", bbox=dict(facecolor="black", alpha=0.45, edgecolor="none", pad=0.6))
    for v in B["vias"]:
        if not inside(*v["pos"], m=1):
            continue
        dim = hi and v["net"] not in hi
        ax.add_patch(Circle(v["pos"], v["dia"] / 2, facecolor="#e8e8e8", edgecolor="none", alpha=0.35 if dim else 0.95, zorder=12))
        ax.add_patch(Circle(v["pos"], v["drill"] / 2, facecolor="#10151a", edgecolor="none", zorder=13))
    for pos, txt in pads_txt:
        ax.text(pos[0], pos[1], txt, color="black", fontsize=4.6, ha="center", va="center", zorder=15, linespacing=0.9)
    for m in A.mark:
        f = m.split(",")
        mx, my = float(f[0]), float(f[1])
        ax.add_patch(Circle((mx, my), 0.06 * A.hw + 0.25, facecolor="none", edgecolor="#39ff14", linewidth=1.6, zorder=30))
        if len(f) > 2:
            ax.text(mx, my - (0.06 * A.hw + 0.35), f[2], color="#39ff14", fontsize=8, ha="center", va="bottom", zorder=31, fontweight="bold")
    ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.set_aspect("equal")
    ax.set_title(label, fontsize=11)
    ax.tick_params(labelsize=7)
    ax.set_xlabel("x (mm)", fontsize=8); ax.set_ylabel("y (mm)", fontsize=8)
fig.suptitle(A.title, fontsize=12)
fig.tight_layout()
fig.canvas.draw()
for ax in axes[0]:
    # mm -> points for line widths
    p0 = ax.transData.transform((0, 0)); p1 = ax.transData.transform((1, 0))
    pts_per_mm = abs(p1[0] - p0[0]) * 72.0 / fig.dpi
    for segs, widths, cols, zo in getattr(ax, "_pending", []):
        if segs:
            lc = LineCollection(segs, linewidths=[w * pts_per_mm for w in widths], colors=cols, capstyle="round", zorder=zo)
            ax.add_collection(lc)
handles = [plt.Line2D([0], [0], color=COL[l], lw=3, label=l) for l in layers] + [
    plt.Line2D([0], [0], marker="o", color="none", markerfacecolor="#e8e8e8", markersize=7, label="via"),
    plt.Line2D([0], [0], marker="s", color="none", markerfacecolor="#e07a7a", markersize=7, label="SMD pad"),
    plt.Line2D([0], [0], marker="s", color="none", markerfacecolor="#d9a441", markersize=7, label="through-hole pad")]
fig.legend(handles=handles, loc="lower center", ncol=len(handles), fontsize=7, frameon=False)
fig.subplots_adjust(bottom=0.09)
fig.savefig(A.out, dpi=150)
print("wrote", A.out)
