#!/usr/bin/env python3
"""Measure the real Hammond 1590D casting from the vector geometry of Hammond's dimensioned drawing.

Hammond's STEP could not be downloaded from the runner (https://www.hammfg.com/files/parts/stp/1590D.stp answers 403
with a Cloudflare JavaScript check), but the drawing PDF (https://www.hammfg.com/files/parts/pdf/1590D.pdf) downloads,
and its views are vector projections of Hammond's own solid model. This script reads the line segments of three views
and scales them with the drawing's stated dimensions:

- INSIDE BOX (looking into the open box): three closed contours of the cavity, walked along the drawn edges:
  "rim" (z = 52.0, the top of the body), "fillet_top" (where the drafted walls and bosses meet the floor fillet,
  z = 3.48) and "floor" (the fillet's tangent line on the floor, z = 2.5);
- SECTION A-A (across the width, 29 mm off center, so it cuts plain wall): the long walls' two faces, the lid;
- SECTION B-B (along the length, through the center line): the end walls' two faces.

The PDF's coordinates are quantized to 0.06 pt, which is 0.057 mm at the drawing's scale, so a single edge is good to
about +-0.06 mm; the stated dimensions (100.11, 111.61, 115.00, 178.00, 110.00 ...) anchor the scale.

    python casting_from_drawing.py            # writes casting.json and casting_contours.png next to this file

The PDF is kept under /tmp/vendor3d/hammond/ (never in the repo). Run with CadQuery's venv (pymupdf, numpy, shapely,
matplotlib).
"""
from __future__ import annotations

import collections
import json
import math
import pathlib
import sys
import urllib.request

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
PDF_URL = "https://www.hammfg.com/files/parts/pdf/1590D.pdf"
PDF = pathlib.Path("/tmp/vendor3d/hammond/pdf_1590D.pdf")
Q = 0.03                                    # pt: vertex merge tolerance (the PDF's grid is 0.06 pt)


def segments():
    import pymupdf                                                           # noqa: PLC0415
    if not PDF.exists():
        PDF.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(PDF_URL, headers={"User-Agent": "Mozilla/5.0"})
        PDF.write_bytes(urllib.request.urlopen(req, timeout=60).read())       # noqa: S310
    page = pymupdf.open(str(PDF))[0]
    M = page.rotation_matrix
    out = []
    for d in page.get_drawings():
        for it in d["items"]:
            if it[0] == "l":
                a = pymupdf.Point(it[1].x, it[1].y) * M
                b = pymupdf.Point(it[2].x, it[2].y) * M
                out.append((a.x, a.y, b.x, b.y))
    return np.array(out, float)


def in_box(L, x0, y0, x1, y1):
    m = (np.minimum(L[:, 0], L[:, 2]) >= x0) & (np.maximum(L[:, 0], L[:, 2]) <= x1) & \
        (np.minimum(L[:, 1], L[:, 3]) >= y0) & (np.maximum(L[:, 1], L[:, 3]) <= y1)
    return L[m]


def graph(L):
    key = lambda x, y: (round(x / Q), round(y / Q))                           # noqa: E731
    pos, adj = {}, collections.defaultdict(set)
    for a, b, c, d in L:
        k1, k2 = key(a, b), key(c, d)
        if k1 == k2:
            continue
        pos[k1], pos[k2] = (a, b), (c, d)
        adj[k1].add(k2)
        adj[k2].add(k1)
    return pos, adj


def walk(pos, adj, start, nxt, max_steps=5000):
    """Follow the drawn edges from start toward nxt, always taking the smoothest continuation, until the loop closes."""
    path = [start, nxt]
    while len(path) < max_steps:
        p, c = path[-2], path[-1]
        v0 = np.subtract(pos[c], pos[p])
        best, best_turn = None, 1e9
        for n in adj[c]:
            if n == p:
                continue
            v1 = np.subtract(pos[n], pos[c])
            turn = abs(math.atan2(v0[0] * v1[1] - v0[1] * v1[0], float(np.dot(v0, v1))))
            if turn < best_turn:
                best, best_turn = n, turn
        if best is None or best_turn > math.radians(75):
            break
        if best == path[0]:
            path.append(best)
            break
        path.append(best)
    return np.array([pos[k] for k in path])


def nearest_vertex(pos, x, y):
    ks = list(pos)
    P = np.array([pos[k] for k in ks])
    i = int(np.argmin(np.hypot(P[:, 0] - x, P[:, 1] - y)))
    return ks[i]


def contour_from(pos, adj, y_line, x_mid):
    """The closed contour that contains the long horizontal edge at y = y_line (pt), started at mid-length."""
    cands = [k for k in pos if abs(pos[k][1] - y_line) < 0.045]
    left = max((k for k in cands if pos[k][0] < x_mid), key=lambda k: pos[k][0])
    right = min((k for k in cands if pos[k][0] > x_mid and k in adj[left]), key=lambda k: pos[k][0], default=None)
    if right is None:
        right = min((k for k in adj[left]), key=lambda k: abs(pos[k][1] - y_line) - 1e-3 * pos[k][0])
    return walk(pos, adj, left, right)


def fit_line(pts):
    """Least-squares y = a + b z through (z, y) points."""
    z, y = np.array(pts, float).T
    b, a = np.polyfit(z, y, 1)
    return float(a), float(b)


def main():
    from shapely.geometry import Polygon                                      # noqa: PLC0415
    L = segments()

    # ---- INSIDE BOX view ---------------------------------------------------------------------------------------
    V = in_box(L, 300, 245, 510, 385)
    pos, adj = graph(V)
    # the six tap-drill circles give the view's center and scale: the screws are on 178.00 x 110.00
    holes = {}
    for name, (x, y) in dict(tl=(311.26, 259.47), tr=(498.14, 259.47), bl=(311.26, 374.94), br=(498.14, 374.94),
                             tm=(404.70, 259.47), bm=(404.70, 374.94)).items():
        P = np.array([pos[k] for k in pos if 1.2 < math.hypot(pos[k][0] - x, pos[k][1] - y) < 1.55])
        holes[name] = P.mean(0) if len(P) >= 8 else np.array([x, y])
    cx = (holes["tl"][0] + holes["tr"][0] + holes["bl"][0] + holes["br"][0]) / 4
    cy = (holes["tl"][1] + holes["tr"][1] + holes["bl"][1] + holes["br"][1]) / 4
    kx = 178.0 / ((holes["tr"][0] + holes["br"][0]) / 2 - (holes["tl"][0] + holes["bl"][0]) / 2)
    ky = 110.0 / ((holes["bl"][1] + holes["br"][1]) / 2 - (holes["tl"][1] + holes["tr"][1]) / 2)
    K = (kx + ky) / 2

    def mm(P):                                   # view pt -> box mm; the view's top edge is taken as the front (-y)
        return np.c_[(P[:, 0] - cx) * K, (P[:, 1] - cy) * K]

    contours = {}
    for name, y_line in (("rim", 256.80), ("fillet_top", 258.60), ("floor", 259.62)):
        P = contour_from(pos, adj, y_line, 360.0)
        closed = bool(np.hypot(*(P[0] - P[-1])) < 1e-6)
        contours[name] = dict(pts=mm(P), closed=closed, n=len(P))
    polys = {k: Polygon(v["pts"]) for k, v in contours.items()}

    # ---- SECTION A-A: long walls (x -> height, y -> across) --------------------------------------------------------
    A = in_box(L, 326, 70, 394, 204)
    x_bot, x_top = A[:, [0, 2]].max(), A[:, [0, 2]].min()
    ka = 56.0 / (x_bot - x_top)
    yc = (A[:, [1, 3]].min() + A[:, [1, 3]].max()) / 2
    kw = 119.5 / (A[:, [1, 3]].max() - A[:, [1, 3]].min())
    long_lines = []
    for a, b, c, d in A:
        if math.hypot(c - a, d - b) * ka > 40:
            z1, z2 = (x_bot - a) * ka, (x_bot - c) * ka
            y1, y2 = abs(b - yc) * kw, abs(d - yc) * kw
            if abs(z1 - z2) > 40:
                long_lines.append(sorted([(z1, y1), (z2, y2)]))
    outs = [ln for ln in long_lines if ln[1][1] > 59.0]
    ins = [ln for ln in long_lines if 57.0 < ln[1][1] < 58.0]
    boss = [ln for ln in long_lines if 51.0 < ln[1][1] < 52.5]

    def avg(lines):
        return [[float(np.mean([ln[i][0] for ln in lines])), float(np.mean([ln[i][1] for ln in lines]))] for i in (0, 1)]

    wall_out, wall_in, boss_face = avg(outs), avg(ins), avg(boss)
    horiz = sorted({round((x_bot - a) * ka, 2) for a, b, c, d in A if abs(a - c) < 0.01 and abs(d - b) * kw > 60})

    # ---- SECTION B-B: end walls (x -> along the length, y -> height) ---------------------------------------------
    B = in_box(L, 50, 262, 262, 330)
    raw = []
    for a, b, c, d in B:
        if abs(b - d) * ka > 40:                                 # the four drafted wall edges, floor to rim
            raw.append(sorted([(b, a), (d, c)]))                 # (page y, page x), rim end first (smaller page y)
    y_rim = min(r[0][0] for r in raw)
    xs_rim = sorted(r[0][1] for r in raw)
    xc = (xs_rim[0] + xs_rim[-1]) / 2                            # the outside faces at the rim are 187.75 apart
    kl = 187.75 / (xs_rim[-1] - xs_rim[0])
    kb = kl
    end_lines = [sorted([(52.0 - (r[0][0] - y_rim) * kl, abs(r[0][1] - xc) * kl),
                         (52.0 - (r[1][0] - y_rim) * kl, abs(r[1][1] - xc) * kl)]) for r in raw]
    e_out = avg([ln for ln in end_lines if ln[1][1] > 93.0])
    e_in = avg([ln for ln in end_lines if 91.0 < ln[1][1] < 92.5])

    def slope(ln):
        return (ln[1][1] - ln[0][1]) / (ln[1][0] - ln[0][0])

    def at(ln, z):
        return ln[0][1] + (z - ln[0][0]) * slope(ln)

    # ---- the contours' own numbers --------------------------------------------------------------------------------
    def extent(name):
        P = contours[name]["pts"]
        return float(P[:, 0].max() - P[:, 0].min()), float(P[:, 1].max() - P[:, 1].min())

    def boss_profile(name, sx, sy, half=9.0):
        """Points of a contour near the screw at (sx, sy), relative to the screw axis."""
        P = contours[name]["pts"]
        m = (np.abs(P[:, 0] - sx) < half) & (np.abs(P[:, 1] - sy) < half)
        return P[m] - [sx, sy]

    bosses = {}
    for nm, (sx, sy) in dict(front_mid=(0.0, -55.0), back_mid=(0.0, 55.0), front_left=(-89.0, -55.0),
                             front_right=(89.0, -55.0), back_left=(-89.0, 55.0), back_right=(89.0, 55.0)).items():
        row = {}
        for lvl in ("rim", "fillet_top", "floor"):
            R = boss_profile(lvl, sx, sy)
            if not len(R):
                continue
            inward_y = R[:, 1] * (-1 if sy > 0 else 1)          # how far the contour reaches into the box across y
            inward_x = R[:, 0] * (-1 if sx > 0 else 1)
            row[lvl] = dict(reach_y=round(float(inward_y.max()), 3),
                            reach_x=round(float(inward_x.max()), 3) if sx else None,
                            half_width_x_at_axis=round(float(np.abs(R[np.abs(R[:, 1]) < 0.35][:, 0]).max()), 3)
                            if (not sx and (np.abs(R[:, 1]) < 0.35).any()) else None)
        bosses[nm] = row

    z_ft = round(float(wall_in[0][0]), 2)                       # where the drafted wall meets the floor fillet
    draft_y = slope(wall_in)
    out = dict(
        source="Hammond 1590D dimensioned drawing, " + PDF_URL + " (vector geometry scaled by its stated dimensions; "
               "Hammond's STEP was not reachable from the runner)",
        scale_mm_per_pt=dict(inside_box=round(K, 5), x=round(kx, 5), y=round(ky, 5), section_aa_height=round(ka, 5),
                             section_aa_width=round(kw, 5), section_bb_height=round(kb, 5),
                             section_bb_length=round(kl, 5), grid_mm=round(0.06 * K, 3)),
        heights=dict(bottom=0.0, floor_top=2.5, fillet_top=z_ft, rim=52.0, lid_lip_bottom=round(56.0 - 5.9, 2),
                     lid_inside_face=53.5, lid_top=56.0, section_aa_horizontal_edges_z=horiz,
                     note="the body is 52.0 tall; the lid is 4.0 thick at its edge, its plate is 2.5 thick (inside "
                          "face at 53.5: the drawing's 51.00 inside height), and its lip hangs 1.9 below the rim to "
                          "z = 50.1 (the drawing's 5.90)"),
        long_wall_out_half_mm=[[round(v, 3) for v in p] for p in wall_out],
        long_wall_in_half_mm=[[round(v, 3) for v in p] for p in wall_in],
        long_wall_thickness_mm=dict(rim=round(at(wall_out, 52.0) - at(wall_in, 52.0), 3),
                                    z18=round(at(wall_out, 18.35) - at(wall_in, 18.35), 3),
                                    fillet_top=round(at(wall_out, z_ft) - at(wall_in, z_ft), 3)),
        long_wall_draft_deg=dict(inside=round(math.degrees(math.atan(slope(wall_in))), 2),
                                 outside=round(math.degrees(math.atan(slope(wall_out))), 2)),
        mid_boss_face_half_mm=[[round(v, 3) for v in p] for p in boss_face],
        mid_boss_draft_deg=round(math.degrees(math.atan(slope(boss_face))), 2) if boss_face else None,
        end_wall_out_half_mm=[[round(v, 3) for v in p] for p in e_out],
        end_wall_in_half_mm=[[round(v, 3) for v in p] for p in e_in],
        end_wall_thickness_mm=dict(rim=round(at(e_out, 52.0) - at(e_in, 52.0), 3),
                                   z14=round(at(e_out, 14.3) - at(e_in, 14.3), 3)),
        end_wall_draft_deg=dict(inside=round(math.degrees(math.atan(slope(e_in))), 2),
                                outside=round(math.degrees(math.atan(slope(e_out))), 2)),
        contours={k: dict(z=dict(rim=52.0, fillet_top=z_ft, floor=2.5)[k], closed=v["closed"], n=v["n"],
                          extent_xy=[round(e, 3) for e in extent(k)], area_mm2=round(polys[k].area, 1),
                          xy=[[round(float(a), 3), round(float(b), 3)] for a, b in v["pts"]])
                  for k, v in contours.items()},
        bosses=bosses,
        draft_per_mm=round(draft_y, 5),
        # keys the access script reads
        screws=[(-89.0, -55.0), (89.0, -55.0), (-89.0, 55.0), (89.0, 55.0), (0.0, -55.0), (0.0, 55.0)],
        floor_z=2.5, rim_z=52.0,
        in_half_w_floor=round(at(wall_in, 2.5), 3), in_half_w_rim=round(at(wall_in, 52.0), 3),
        out_half_w_rim=round(at(wall_out, 52.0), 3), out_half_w_bottom=round(at(wall_out, 0.0), 3),
        in_half_l_floor=round(at(e_in, 2.5), 3), in_half_l_rim=round(at(e_in, 52.0), 3),
        out_half_l_rim=round(at(e_out, 52.0), 3), out_half_l_bottom=round(at(e_out, 0.0), 3),
        lid_plate=2.5,
    )
    # the draft check: growing the fillet-top contour by draft x height should land on the rim contour
    grown = polys["fillet_top"].buffer((52.0 - z_ft) * draft_y, join_style=1)
    out["draft_check"] = dict(
        what="fillet-top contour grown by (52.0 - z) x the long walls' inside draft, compared with the rim contour",
        hausdorff_mm=round(float(grown.exterior.hausdorff_distance(polys["rim"].exterior)), 3),
        area_grown_mm2=round(grown.area, 1), area_rim_mm2=round(polys["rim"].area, 1))
    (HERE / "casting.json").write_text(json.dumps(out, indent=1) + "\n")

    import matplotlib                                                         # noqa: PLC0415
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt                                           # noqa: PLC0415
    fig, axs = plt.subplots(1, 3, figsize=(16, 5.6), gridspec_kw=dict(width_ratios=[1.9, 1, 1]))
    col = dict(rim="#1f77b4", fillet_top="#d62728", floor="#7f7f7f")
    lab = dict(rim="rim, z = 52.0", fillet_top="walls and bosses meet the floor fillet, z = %.2f" % z_ft,
               floor="fillet's tangent on the floor, z = 2.5")
    for ax, (x0, x1, y0, y1, ttl) in zip(axs, [(-96, 96, -62, 62, "1590D cavity contours from Hammond's drawing (mm)"),
                                                (-10, 10, -60, -46, "front-middle boss"),
                                                (-93, -77, -60, -46, "front-left corner boss")]):
        for k, v in contours.items():
            ax.plot(v["pts"][:, 0], v["pts"][:, 1], "-", color=col[k], lw=1.1, label=lab[k])
        for sx, sy in out["screws"]:
            ax.plot(sx, sy, "k+", ms=7)
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1, y0)
        ax.set_aspect("equal")
        ax.grid(True, lw=0.3)
        ax.set_title(ttl, fontsize=10)
    axs[0].legend(fontsize=7, loc="center")
    fig.tight_layout()
    fig.savefig(HERE / "casting_contours.png", dpi=110)
    print(json.dumps({k: v for k, v in out.items() if k not in ("contours",)}, indent=1))
    for k, v in out["contours"].items():
        print(k, v["closed"], v["n"], v["extent_xy"], v["area_mm2"])


if __name__ == "__main__":
    sys.exit(main())
