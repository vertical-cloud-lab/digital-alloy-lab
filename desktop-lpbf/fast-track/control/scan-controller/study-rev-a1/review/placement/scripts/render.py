#!/usr/bin/env python3
"""Draw a window of a board with chosen nets highlighted, for looking at a placement finding.

    python3 render.py BOARD.kicad_pcb out.png --window X0 Y0 X1 Y1 [--nets +5V GND] [--title "..."] [--mark C4 C5]
                      [--ghost moves.json]

Parts are drawn as their courtyards with the reference inside, pads as filled shapes, tracks by layer. Nets named
with --nets get a strong color each and everything else stays gray, so the copper that carries one current can be
followed by eye. --ghost draws the proposed positions from a moves file (see move_check.py) as dashed outlines.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Polygon  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kicad_board import Board  # noqa: E402

# categorical colors, color-blind safe (Okabe-Ito), in the order nets are named
NET_COLORS = ["#D55E00", "#0072B2", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#000000"]
LAYER_STYLE = {"F.Cu": ("-", 1.0), "In1.Cu": (":", 0.7), "In2.Cu": ("--", 0.8), "B.Cu": ("-.", 0.8)}


def draw(board, window, nets=(), mark=(), title="", out="out.png", ghost=None, scale=14.0, legend=True):
    x0, y0, x1, y1 = window
    w, h = x1 - x0, y1 - y0
    fig, ax = plt.subplots(figsize=(max(4.0, w / 25.4 * scale / 5), max(3.0, h / 25.4 * scale / 5)), dpi=170)
    color = {n: NET_COLORS[i % len(NET_COLORS)] for i, n in enumerate(nets)}
    lw_per_mm = fig.get_figwidth() * 72 / w * 0.80

    def inside(x, y, m=3.0):
        return x0 - m <= x <= x1 + m and y0 - m <= y <= y1 + m

    for t in board.tracks:
        if not (inside(*t["a"]) or inside(*t["b"])):
            continue
        c = color.get(t["net"])
        ls, al = LAYER_STYLE.get(t["layer"], ("-", 0.6))
        ax.plot([t["a"][0], t["b"][0]], [t["a"][1], t["b"][1]], color=c or "#b8b8b8", lw=max(0.4, t["w"] * lw_per_mm),
                ls=ls if c else "-", alpha=(al if c else 0.55), solid_capstyle="round", zorder=3 if c else 1)
    for v in board.vias:
        if inside(v["x"], v["y"]):
            c = color.get(v["net"])
            ax.add_patch(Circle((v["x"], v["y"]), v["dia"] / 2, fc="white", ec=c or "#9a9a9a", lw=0.9, zorder=4))
    for p in board.parts.values():
        if not inside(p.x, p.y, 8.0):
            continue
        for o in p.court:
            ax.add_patch(Polygon(o, closed=True, fill=False, ec="#444444" if not p.dnp else "#aaaaaa", lw=0.6,
                                 ls="-" if not p.dnp else ":", zorder=5))
        for q in p.pads:
            c = color.get(q.net)
            ax.add_patch(Polygon(q.poly, closed=True, fc=c or "#d9d9d9", ec="#666666", lw=0.3, alpha=0.95 if c else 0.8, zorder=2))
        if inside(p.x, p.y, 0.0):
            cx = (p.bbox[0] + p.bbox[2]) / 2
            cy = (p.bbox[1] + p.bbox[3]) / 2
            big = p.ref in mark
            ax.text(cx, cy, p.ref + (" (not fitted)" if p.dnp and (p.bbox[2] - p.bbox[0]) > 6 else ""), ha="center", va="center",
                    fontsize=7.5 if big else 5.5, color="#000000" if big else "#333333", weight="bold" if big else "normal", zorder=7,
                    bbox=dict(fc="white", ec="none", alpha=0.65, pad=0.4))
    if ghost:
        for ref, g in ghost.items():
            for o in g.get("court", []):
                ax.add_patch(Polygon(o, closed=True, fill=False, ec="#009E73", lw=1.4, ls="--", zorder=8))
            for poly, net in g.get("pads", []):
                ax.add_patch(Polygon(poly, closed=True, fc=color.get(net, "#009E73"), ec="#009E73", lw=0.8, alpha=0.6, zorder=8))
            ax.text(g["x"], g["y"], ref, ha="center", va="center", fontsize=6.5, color="#00664b", weight="bold", zorder=9,
                    bbox=dict(fc="white", ec="none", alpha=0.7, pad=0.3))
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)            # KiCad's y runs down
    ax.set_aspect("equal")
    ax.set_xlabel("x, mm")
    ax.set_ylabel("y, mm")
    ax.tick_params(labelsize=6)
    if title:
        ax.set_title(title, fontsize=8)
    if legend and nets:
        from matplotlib.lines import Line2D
        hs = [Line2D([0], [0], color=color[n], lw=3, label=n) for n in nets]
        hs += [Line2D([0], [0], color="#555555", lw=1.5, ls=ls, label=f"{l} (highlighted nets)") for l, (ls, _) in LAYER_STYLE.items()
               if l in board.layers]
        ax.legend(handles=hs, fontsize=5.5, loc="upper left", bbox_to_anchor=(1.01, 1.0), frameon=False)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("board")
    ap.add_argument("out")
    ap.add_argument("--window", nargs=4, type=float, required=True)
    ap.add_argument("--nets", nargs="*", default=[])
    ap.add_argument("--mark", nargs="*", default=[])
    ap.add_argument("--title", default="")
    ap.add_argument("--ghost")
    a = ap.parse_args()
    b = Board.load(a.board)
    ghost = json.load(open(a.ghost)) if a.ghost else None
    draw(b, a.window, a.nets, a.mark, a.title, a.out, ghost)


if __name__ == "__main__":
    main()
