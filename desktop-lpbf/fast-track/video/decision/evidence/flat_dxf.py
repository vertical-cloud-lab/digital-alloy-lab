"""The flat redesign's laser-cut layers, drawn from flat/out/dxf/ at one scale (PR 294's decision video).

Every DXF the flat study exported is read with ezdxf, its cut loops flattened to 0.1 mm, and the parts packed in
shelves on a 1920 x 900 picture at one common scale, so their sizes compare. Bend lines (layer BEND) are dashed.
Outlines only: many profiles are separate lines and arcs, not closed loops, so nothing is filled. No text is drawn on the picture (the slide's chips
carry it).

    /tmp/venv/bin/python evidence/flat_dxf.py      # -> evidence/flat-dxf-layers.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import ezdxf
from ezdxf import path as zpath
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import theme as T  # noqa: E402

DXF = HERE.parents[2] / "flat" / "out" / "dxf"
OUT = HERE / "flat-dxf-layers.png"
W, H = 1760, 820              # drawn area inside the 1920 x 900 picture
GAP = 14.0                    # px between parts


def loops(fn: Path):
    doc = ezdxf.readfile(fn)
    cut, bend = [], []
    for e in doc.modelspace():
        if e.dxftype() not in ("LWPOLYLINE", "POLYLINE", "LINE", "ARC", "CIRCLE", "SPLINE", "ELLIPSE"):
            continue
        try:
            p = zpath.make_path(e)
        except Exception:
            continue
        pts = np.array([(v.x, v.y) for v in p.flattening(0.1)])
        if len(pts) < 2:
            continue
        (bend if e.dxf.layer.upper().startswith("BEND") else cut).append(pts)
    return cut, bend


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.path import Path as MPath
    from matplotlib.patches import PathPatch

    parts = []
    for fn in sorted(DXF.glob("*.dxf")):
        cut, bend = loops(fn)
        if not cut:
            continue
        allp = np.vstack(cut)
        lo, hi = allp.min(0), allp.max(0)
        parts.append(dict(name=fn.stem, cut=[c - lo for c in cut], bend=[b - lo for b in bend], size=hi - lo))
    # largest first, then shelf-pack at a scale found by bisection
    parts.sort(key=lambda p: -p["size"][1] * 1000 - p["size"][0])

    def pack(s):
        x = y = shelf = 0.0
        pos = []
        for p in parts:
            w, h = p["size"] * s
            if x + w > W:
                x, y, shelf = 0.0, y + shelf + GAP, 0.0
            pos.append((x, y))
            x += w + GAP
            shelf = max(shelf, h)
        return pos, y + shelf

    lo_s, hi_s = 0.01, 10.0
    for _ in range(60):
        mid = (lo_s + hi_s) / 2
        _, tot = pack(mid)
        lo_s, hi_s = (mid, hi_s) if tot <= H else (lo_s, mid)
    s = lo_s
    pos, tot = pack(s)

    fig = plt.figure(figsize=(1920 / 100, 900 / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1920)
    ax.set_ylim(900, 0)
    ax.axis("off")
    ox, oy = (1920 - W) / 2, (900 - tot) / 2
    for p, (x, y) in zip(parts, pos):
        h = p["size"][1] * s
        verts, codes = [], []
        def area(c):
            x, y = c[:, 0], c[:, 1]
            return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
        big = max(range(len(p["cut"])), key=lambda i: abs(area(p["cut"][i])))
        cuts = []
        for i, c in enumerate(p["cut"]):      # outer loop one way, holes the other (matplotlib fills non-zero)
            a = area(c)
            cuts.append(c if (a >= 0) == (i == big) else c[::-1])
        for c in cuts:
            q = np.column_stack([ox + x + c[:, 0] * s, oy + y + h - c[:, 1] * s])
            verts.extend(q.tolist())
            codes.extend([MPath.MOVETO] + [MPath.LINETO] * (len(q) - 1))
        ax.add_patch(PathPatch(MPath(verts, codes), facecolor="none", edgecolor=T.ACCENT, lw=2.0, fill=False))
        for b in p["bend"]:
            ax.plot(ox + x + b[:, 0] * s, oy + y + h - b[:, 1] * s, color=T.ORANGE, lw=2.0, ls=(0, (4, 3)))
    fig.savefig(OUT, dpi=100, facecolor=T.SURFACE)
    print(f"{OUT}: {len(parts)} layers, scale {s:.3f} px/mm ({1 / s:.2f} mm/px)")


if __name__ == "__main__":
    main()
