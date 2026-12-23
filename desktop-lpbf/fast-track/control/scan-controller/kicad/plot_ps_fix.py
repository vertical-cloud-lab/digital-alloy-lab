"""Before/after picture of the PS1/PS2 collision fix (issue 551, JLCPCB hold of 2026-12-21).

    python3 plot_ps_fix.py <board before> <board after> out/ps_collision_fix.png

Draws pads, courtyards, the isolation keep-outs and F.Cu tracks around PS1 and PS2, with each module's real body
(Mornsun datasheet: pins 0.90 mm from one face) in red and the body the old footprint assumed as a dashed outline.
"""
import sys

import matplotlib
import pcbnew

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

MM = pcbnew.ToMM
VIEWS = {"PS1": (55.0, 74.0, 40.0, 60.0), "PS2": (103.5, 122.5, 38.0, 58.0)}
MOVED = {"C18", "C19", "C33", "D7"}


def draw(ax, board, ref, title):
    x0, x1, y0, y1 = VIEWS[ref]
    for z in board.Zones():
        if z.GetIsRuleArea():
            o = z.Outline()
            for i in range(o.OutlineCount()):
                ol = o.Outline(i)
                pts = [(MM(ol.CPoint(k).x), MM(ol.CPoint(k).y)) for k in range(ol.PointCount())]
                ax.add_patch(Polygon(pts, closed=True, fc="#9aa0a6", ec="none", alpha=0.25, zorder=0))
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            ax.add_patch(plt.Circle((MM(p.x), MM(p.y)), 0.3, fc="#5f6368", ec="none", zorder=4))
        elif t.GetLayer() == pcbnew.F_Cu:
            s, e = t.GetStart(), t.GetEnd()
            ax.plot([MM(s.x), MM(e.x)], [MM(s.y), MM(e.y)], color="#c5221f", alpha=0.35,
                    lw=MM(t.GetWidth()) * 9, solid_capstyle="round", zorder=1)
    for f in board.GetFootprints():
        bb = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
        cx0, cy0, cx1, cy1 = MM(bb.GetX()), MM(bb.GetY()), MM(bb.GetRight()), MM(bb.GetBottom())
        if cx1 < x0 or cx0 > x1 or cy1 < y0 or cy0 > y1:
            continue
        r = f.GetReference()
        moved = r in MOVED
        ax.add_patch(Rectangle((cx0, cy0), cx1 - cx0, cy1 - cy0, fc="none",
                               ec="#1a73e8" if moved else "#80868b", lw=1.6 if moved else 0.6, zorder=2))
        for p in f.Pads():
            b = p.GetBoundingBox()
            ax.add_patch(Rectangle((MM(b.GetX()), MM(b.GetY())), MM(b.GetWidth()), MM(b.GetHeight()),
                                   fc="#e8a317", ec="none", zorder=3))
        if not r.startswith("PS"):
            px, py = MM(f.GetPosition().x), MM(f.GetPosition().y)
            ax.text(px, cy0 - 0.25, r, ha="center", va="bottom", fontsize=11, zorder=6, clip_on=True,
                    color="#1a73e8" if moved else "#3c4043", fontweight="bold" if moved else "normal")
    f = board.FindFootprintByReference(ref)
    px, py = MM(f.GetPosition().x), MM(f.GetPosition().y)
    ax.add_patch(Rectangle((px - 3.0, py - 5.8), 6.0, 11.6, fc="none", ec="#3c4043", ls="--", lw=1.2, zorder=5))
    ax.add_patch(Rectangle((px - 0.9, py - 5.8), 6.0, 11.6, fc="#d93025", ec="#d93025", alpha=0.28, lw=1.5, zorder=5))
    ax.text(px + 2.1, py - 6.3, ref, ha="center", va="bottom", fontsize=12, fontweight="bold", color="#d93025",
            zorder=6)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=13)
    ax.tick_params(labelsize=9)


def main(before, after, out):
    b0, b1 = pcbnew.LoadBoard(before), pcbnew.LoadBoard(after)
    fig, axs = plt.subplots(2, 2, figsize=(13, 13))
    draw(axs[0, 0], b0, "PS1", "Ordered board: PS1's body sits on C18 and C19")
    draw(axs[0, 1], b0, "PS2", "Ordered board: PS2's body sits on C33")
    draw(axs[1, 0], b1, "PS1", "Fixed: C18 right, C19 turned, D7 down")
    draw(axs[1, 1], b1, "PS2", "Fixed: C33 above the module")
    handles = [Rectangle((0, 0), 1, 1, fc="#d93025", alpha=0.28, ec="#d93025", label="real module body (datasheet)"),
               Rectangle((0, 0), 1, 1, fc="none", ec="#3c4043", ls="--", label="body the old footprint assumed"),
               Rectangle((0, 0), 1, 1, fc="none", ec="#1a73e8", lw=1.6, label="moved part (courtyard)"),
               Rectangle((0, 0), 1, 1, fc="#e8a317", label="pads"),
               Rectangle((0, 0), 1, 1, fc="#9aa0a6", alpha=0.25, label="isolation keep-out")]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=11, frameon=False)
    fig.suptitle("Scan controller: PS1 and PS2 collision fix (mm, KiCad board frame)", fontsize=15)
    fig.tight_layout(rect=(0, 0.06, 1, 0.97))
    fig.savefig(out, dpi=110)
    print("wrote", out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
