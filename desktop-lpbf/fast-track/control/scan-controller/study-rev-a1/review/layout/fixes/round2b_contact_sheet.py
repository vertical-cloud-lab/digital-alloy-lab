#!/usr/bin/env python3
"""One small picture per via that round 2b moved, round 2 above and round 2b below, for a check by eye.

    python3 round2b_contact_sheet.py <round2 dump.json> <round2b dump.json> <out prefix>

The dumps come from ../scripts/dump_board.py. Vias are paired by net and nearest position. Writes
<out prefix>-1.png and <out prefix>-2.png (14 vias each). Top layer red, In2 yellow, bottom blue; pads pale with their
net; the moved via has a white ring, and its old place is a dashed circle in the lower picture.
"""
import json
import math
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

a, b = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
key = lambda v: (v["net"], round(v["pos"][0], 3), round(v["pos"][1], 3))
ka, kb = {key(v): v for v in a["vias"]}, {key(v): v for v in b["vias"]}
gone, new = [ka[k] for k in ka if k not in kb], [kb[k] for k in kb if k not in ka]
pairs = []
for v in gone:
    c = min((w for w in new if w["net"] == v["net"]), key=lambda w: math.dist(w["pos"], v["pos"]))
    new.remove(c)
    pairs.append((v, c))
pairs.sort(key=lambda p: (p[0]["pos"][1], p[0]["pos"][0]))
print(len(pairs), "moved vias; left unpaired:", len(new))
COL = {"F.Cu": "#c83434", "In2.Cu": "#c2a000", "B.Cu": "#3465a4"}
H = 2.2


def draw(ax, board, cx, cy, mark, old=None):
    ax.set_facecolor("#111418")
    for layer in ("B.Cu", "In2.Cu", "F.Cu"):
        for t in board["tracks"]:
            if t["layer"] != layer:
                continue
            (x1, y1), (x2, y2) = t["start"], t["end"]
            if max(x1, x2) < cx - H - 1 or min(x1, x2) > cx + H + 1 or max(y1, y2) < cy - H - 1 or min(y1, y2) > cy + H + 1:
                continue
            ax.plot([x1, x2], [y1, y2], color=COL[layer], lw=t["width"] * 30, solid_capstyle="round", alpha=0.85,
                    zorder={"B.Cu": 2, "In2.Cu": 3, "F.Cu": 4}[layer])
    for f in board["footprints"]:
        for p in f["pads"]:
            if not p["num"] or "F.Cu" not in p["layers"]:
                continue
            x0, y0, x1, y1 = p["bbox"]
            if x1 < cx - H or x0 > cx + H or y1 < cy - H or y0 > cy + H:
                continue
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#e6c9a0", ec="none", alpha=0.9, zorder=5))
            ax.text((x0 + x1) / 2, (y0 + y1) / 2, f"{f['ref']}.{p['num']}\n{p['net'][:9]}", fontsize=4.2, ha="center",
                    va="center", zorder=8, clip_on=True)
    for v in board["vias"]:
        x, y = v["pos"]
        if abs(x - cx) > H + 1 or abs(y - cy) > H + 1:
            continue
        hit = math.dist(v["pos"], mark) < 1e-3
        ax.add_patch(Circle((x, y), v["dia"] / 2, fc="#d8d8d8", ec="white" if hit else "#555555", lw=1.6 if hit else 0.4, zorder=6))
        ax.add_patch(Circle((x, y), v["drill"] / 2, fc="#111418", ec="none", zorder=7))
    if old:
        ax.add_patch(Circle(old, 0.3, fc="none", ec="white", lw=0.8, ls="--", zorder=9))
    ax.set_xlim(cx - H, cx + H)
    ax.set_ylim(cy + H, cy - H)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])


for part in range(2):
    chunk = pairs[part * 14:(part + 1) * 14]
    fig, axes = plt.subplots(4, 7, figsize=(21, 12.6))
    for i, (v, w) in enumerate(chunk):
        r, c = (i // 7) * 2, i % 7
        cx, cy = (v["pos"][0] + w["pos"][0]) / 2, (v["pos"][1] + w["pos"][1]) / 2
        draw(axes[r][c], a, cx, cy, v["pos"])
        draw(axes[r + 1][c], b, cx, cy, w["pos"], old=v["pos"])
        axes[r][c].set_title(f"{v['net']}  ({v['pos'][0]:.2f}, {v['pos'][1]:.2f})  round 2", fontsize=8)
        axes[r + 1][c].set_title(f"round 2b: moved {math.dist(v['pos'], w['pos']):.2f} mm", fontsize=8)
    for i in range(len(chunk), 14):
        axes[(i // 7) * 2][i % 7].axis("off")
        axes[(i // 7) * 2 + 1][i % 7].axis("off")
    fig.suptitle(f"The vias round 2b moved, {part * 14 + 1} to {part * 14 + len(chunk)} of {len(pairs)}: round 2 above, round 2b below "
                 "(4.4 mm squares; top layer red, In2 yellow, bottom blue; white ring = the via; dashed = where it was)", fontsize=11)
    fig.tight_layout()
    fig.savefig(f"{sys.argv[3]}-{part + 1}.png", dpi=100)
    plt.close(fig)
