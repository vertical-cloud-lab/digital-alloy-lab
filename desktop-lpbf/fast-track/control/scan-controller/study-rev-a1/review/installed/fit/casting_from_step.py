#!/usr/bin/env python3
"""Check A against Hammond's own solid model of the 1590D.

Hammond's site refuses the runner (HTTP 403, JavaScript check), but the Internet Archive holds Hammond's STEP/IGES
zip as Hammond published it: https://web.archive.org/web/20261111080130id_/https://www.hammfg.com/files/parts/stp/
1590D.zip?v=1697661992 (sha256 355dff63...2a3aaf; inside: 1590D.stp, an Autodesk Inventor 2014 export dated
2014-07-28, with the body, the lid and six screws). The file is kept under /tmp/vendor3d/hammond/ and never in the
repo; this script writes only numbers and a picture.

    python casting_from_step.py [/tmp/vendor3d/hammond/step_archive/x/1590D.stp]

It sections the body at the board's heights and elsewhere, repeats check A's clearances on the true section, and
compares that section with the contour measured from the drawing (casting.json). Writes casting_from_step.json and
board_in_casting_step.png.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import cadquery as cq
import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[3]
STEP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/vendor3d/hammond/step_archive/x/1590D.stp")
URL = ("https://web.archive.org/web/20261111080130id_/https://www.hammfg.com/files/parts/stp/1590D.zip"
       "?v=1697661992")
Z_BOT, T = 10.5, 1.6
X0, Y0 = -83.0, -55.12


def k2b(x, y):
    return x + X0, Y0 + (100.0 - y)


def wire_poly(w, n=6000):
    pts = [w.positionAt(t) for t in np.linspace(0.0, 1.0, n, endpoint=False)]
    return Polygon([(p.x, p.y) for p in pts])


def section(solid, z):
    """(outside polygon, cavity polygon, other inner loops) of a solid cut by the plane at height z."""
    pl = cq.Face.makePlane(400.0, 300.0, basePnt=(0, 0, z), dir=(0, 0, 1))
    faces = solid.intersect(pl).Faces()
    faces.sort(key=lambda f: -f.Area())
    f = faces[0]
    inner = sorted((wire_poly(w) for w in f.innerWires()), key=lambda p: -p.area)
    return wire_poly(f.outerWire()), (inner[0] if inner else None), inner[1:], len(faces)


def probe(solid, x, y, d=0.2):
    """z extents of the material on a thin vertical probe at (x, y)."""
    b = cq.Solid.makeBox(d, d, 80.0, pnt=cq.Vector(x - d / 2, y - d / 2, -10.0))
    out = []
    for s in solid.intersect(b).Solids():
        bb = s.BoundingBox()
        out.append([round(bb.zmin, 3), round(bb.zmax, 3)])
    return sorted(out)


def main():
    shp = cq.importers.importStep(str(STEP)).val()
    sol = sorted(shp.Solids(), key=lambda s: -s.Volume())
    # STEP frame: x along the length, y up with the rim at y = 0, z across. Box frame: z up from the outside bottom.
    def to_box(s):
        return s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90).translate(cq.Vector(0, 0, 52.0))
    body, lid = to_box(sol[0]), to_box(sol[1])
    bb, lb = body.BoundingBox(), lid.BoundingBox()
    screws = sorted([(round(to_box(s).Center().x, 2), round(to_box(s).Center().y, 2)) for s in sol[2:]])

    spec = json.loads((SC / "design" / "board_spec.json").read_text())["board"]
    nx, ny = k2b(spec["notch"]["cx"], spec["notch"]["cy"])
    board = box(X0, Y0, X0 + spec["w"], Y0 + spec["h"]).difference(Point(nx, ny).buffer(spec["notch"]["r"], resolution=128))
    ring = board.exterior
    samples = [ring.interpolate(d) for d in np.arange(0.0, ring.length, 0.05)]
    regions = {
        "notch_to_front_middle_boss": lambda p: abs(p.x) < 6.05 and Y0 + 1e-6 < p.y < Y0 + 6.5,
        "front_corners_to_corner_bosses": lambda p: abs(p.x) > 70 and p.y < -40,
        "front_edge_to_front_wall": lambda p: 7 < abs(p.x) < 70 and p.y < Y0 + 1e-6,
        "sides_to_end_walls": lambda p: abs(p.x) > 82.9 and -40 <= p.y <= 30,
        "back_corners_to_corner_bosses": lambda p: abs(p.x) > 70 and p.y > 30,
        "back_edge_to_back_middle_boss": lambda p: abs(p.x) < 12 and p.y > 44,
    }
    cast = json.loads((HERE / "casting.json").read_text())
    F = Polygon(cast["contours"]["fillet_top"]["xy"])
    z_ft, draft = cast["contours"]["fillet_top"]["z"], cast["draft_per_mm"]

    def clear(C, flip):
        B = affinity.scale(board, 1.0, -1.0, origin=(0, 0)) if flip else board
        S = [Point(p.x, -p.y) for p in samples] if flip else samples
        row = dict(inside=bool(B.within(C)))
        for rn, test in regions.items():
            d = [(C.exterior.distance(q), p) for p, q in zip(samples, S) if test(p)]
            m = min(d, key=lambda t: t[0])
            row[rn] = dict(mm=round(m[0], 3), at=[round(m[1].x, 2), round(m[1].y, 2)])
        return row

    out = dict(
        model="Hammond's 1590D solid model (1590D.stp in Hammond's STEP/IGES zip, Autodesk Inventor 2014 export, "
              "2014-07-28), read from the Internet Archive's copy: " + URL,
        solids=dict(n=len(sol), body_mm3=round(sol[0].Volume()), lid_mm3=round(sol[1].Volume()),
                    body_g_at_2p74=round(sol[0].Volume() * 2.74e-3), lid_g_at_2p74=round(sol[1].Volume() * 2.74e-3)),
        body_bbox=dict(x=[round(bb.xmin, 3), round(bb.xmax, 3)], y=[round(bb.ymin, 3), round(bb.ymax, 3)],
                       z=[round(bb.zmin, 3), round(bb.zmax, 3)]),
        lid_bbox=dict(x=[round(lb.xmin, 3), round(lb.xmax, 3)], y=[round(lb.ymin, 3), round(lb.ymax, 3)],
                      z=[round(lb.zmin, 3), round(lb.zmax, 3)]),
        lid_screws_xy=screws,
        probes=dict(floor_at_30_20=probe(body, 30.0, 20.0), floor_at_center=probe(body, 0.0, 0.0),
                    floor_at_m60_m25=probe(body, -60.0, -25.0), floor_at_standoff_78_m48=probe(body, 78.0, -48.12),
                    lid_at_30_20=probe(lid, 30.0, 20.0), lid_at_center=probe(lid, 0.0, 0.0),
                    lid_lip_at_0_m56p5=probe(lid, 30.0, -56.5), body_front_mid_boss_axis=probe(body, 0.0, -55.0)),
    )
    secs, polys = {}, {}
    for z in (2.45, 2.55, 3.5, 10.5, 12.1, 14.3, 18.35, 20.0, 30.0, 40.0, 41.0, 51.9):
        o, c, more, nf = section(body, z)
        polys[z] = (o, c)
        row = dict(faces=nf, other_inner_loops=len(more))
        if c is not None:
            ob, cb = o.bounds, c.bounds
            mid_o = LineString([(-46.0, -80), (-46.0, 0)]).intersection(o.exterior)
            mid_c = LineString([(-46.0, -80), (-46.0, 0)]).intersection(c.exterior)
            end_o = LineString([(0, 29.4), (120, 29.4)]).intersection(o.exterior)
            end_c = LineString([(0, 29.4), (120, 29.4)]).intersection(c.exterior)
            row.update(outside_xy=[round(ob[2] - ob[0], 3), round(ob[3] - ob[1], 3)],
                       cavity_xy=[round(cb[2] - cb[0], 3), round(cb[3] - cb[1], 3)],
                       front_wall_at_x_m46=dict(outside_y=round(mid_o.y, 3), inside_y=round(mid_c.y, 3),
                                                thickness=round(abs(mid_o.y - mid_c.y), 3)),
                       end_wall_at_y_29p4=dict(outside_x=round(end_o.x, 3), inside_x=round(end_c.x, 3),
                                               thickness=round(abs(end_o.x - end_c.x), 3)),
                       between_mid_bosses=round(LineString([(0, -80), (0, 80)]).intersection(c).length, 3))
        else:
            row.update(outside_xy=[round(o.bounds[2] - o.bounds[0], 3), round(o.bounds[3] - o.bounds[1], 3)],
                       inner_loops_bboxes=[[round(v, 2) for v in m.bounds] for m in more[:6]])
        secs[f"z{z:g}"] = row
    out["sections"] = secs

    sub = {}
    for zname, z in (("board_bottom_z10.5", 10.5), ("board_top_z12.1", 12.1)):
        C = polys[z][1]
        a, b = clear(C, False), clear(C, True)             # the board against either long wall: the casting is symmetric
        sub[zname] = dict(as_placed=a, mirrored_in_y=b)
        D = F.buffer((z - z_ft) * draft, join_style=1, resolution=32)
        sub[zname]["drawing_contour_vs_step_section"] = dict(
            hausdorff_mm=round(float(D.exterior.hausdorff_distance(C.exterior)), 3),
            area_drawing_mm2=round(D.area, 1), area_step_mm2=round(C.area, 1),
            mean_offset_mm=round((C.area - D.area) / C.exterior.length, 3))
    out["substrate"] = sub

    def max_shift(C):
        lo, hi = 0.0, 12.0
        for _ in range(40):
            mid = (lo + hi) / 2
            if affinity.translate(board, 0.0, mid).within(C):
                lo = mid
            else:
                hi = mid
        return round(lo, 2)

    out["slide_back_room_mm"] = {f"z{z:g}": max_shift(polys[z][1]) for z in (10.5, 12.1, 20.0, 30.0)}

    def flat_margin(x, z, r):
        C = polys[z][1]
        P = np.array(C.exterior.coords)
        front = P[(P[:, 1] < 0) & (np.abs(P[:, 0]) < 60) & (np.abs(P[:, 0]) > 20)]
        yw = float(np.median(front[:, 1]))
        off = P[(P[:, 1] > yw + 0.05) & (P[:, 1] < yw + 9.0)]
        return round(float(np.abs(off[:, 0] - x).min()) - r, 2)

    out["front_wall_hardware"] = [
        dict(what="PE stud M5, 10 mm tooth washer inside", x=-78.0, z=40.0, r=5.0, flat_wall_margin_mm=flat_margin(-78.0, 40.0, 5.0)),
        dict(what="PE stud M5, flange nut 11.8 mm inside", x=-78.0, z=40.0, r=5.9, flat_wall_margin_mm=flat_margin(-78.0, 40.0, 5.9)),
        dict(what="hood screw 1, M3 tapped hole", x=7.3, z=41.0, r=1.25, flat_wall_margin_mm=flat_margin(7.3, 41.0, 1.25)),
        dict(what="hood screw 1, M3 nut inside", x=7.3, z=41.0, r=3.2, flat_wall_margin_mm=flat_margin(7.3, 41.0, 3.2)),
        dict(what="J3 cutout's edge nearest the front-middle boss", x=6.7, z=10.5, r=0.0, flat_wall_margin_mm=flat_margin(6.7, 10.5, 0.0)),
    ]
    # standoffs against the flat floor (the section just above the floor shows where the fillets and bosses start)
    floorC = polys[2.55][1]
    hexr = 5.5 / math.sqrt(3)
    out["standoffs"] = [dict(ref=h["ref"], hex_corner_to_floor_fillet_mm=round(
        floorC.exterior.distance(Point(*k2b(h["x"], h["y"]))) - hexr, 2)) for h in spec["holes"]]
    (HERE / "casting_from_step.json").write_text(json.dumps(out, indent=1) + "\n")

    import matplotlib                                                       # noqa: PLC0415
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt                                         # noqa: PLC0415
    fig, axs = plt.subplots(1, 3, figsize=(17, 6.2), gridspec_kw=dict(width_ratios=[2.1, 1, 1]))
    O, C = polys[10.5]
    D = F.buffer((10.5 - z_ft) * draft, join_style=1, resolution=32)
    for ax, (x0, x1, y0, y1, ttl) in zip(axs, [
            (-96, 96, -64, 62, "Board in Hammond's 1590D solid model, section at z = 10.5 (mm)"),
            (-11, 11, -60, -46, "front-middle boss and the R6 notch"),
            (-93, -76, -60, -44, "front-left corner boss")]):
        ax.fill(*O.exterior.xy, color="#b9bec5", lw=0)
        ax.fill(*C.exterior.xy, color="white", lw=0)
        ax.plot(*O.exterior.xy, color="#444444", lw=0.8)
        ax.plot(*C.exterior.xy, color="#444444", lw=1.0, label="casting, section of Hammond's STEP at z = 10.5")
        ax.plot(*D.exterior.xy, color="#c0392b", lw=0.8, ls="--", label="cavity measured from the drawing (casting.json)")
        ax.fill(*board.exterior.xy, color="#2e7d32", alpha=0.35, lw=0)
        ax.plot(*board.exterior.xy, color="#1b5e20", lw=1.2, label="board outline")
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1, y0)
        ax.set_aspect("equal")
        ax.grid(True, lw=0.3)
        ax.set_title(ttl, fontsize=10)
    a = sub["board_bottom_z10.5"]["as_placed"]
    axs[1].annotate("%.2f mm" % a["notch_to_front_middle_boss"]["mm"], a["notch_to_front_middle_boss"]["at"],
                    xytext=(2.0, -47.2), fontsize=9, arrowprops=dict(arrowstyle="->", lw=0.8))
    axs[2].annotate("%.2f mm" % a["front_corners_to_corner_bosses"]["mm"],
                    [-abs(a["front_corners_to_corner_bosses"]["at"][0]), a["front_corners_to_corner_bosses"]["at"][1]],
                    xytext=(-82.5, -47.5), fontsize=9, arrowprops=dict(arrowstyle="->", lw=0.8))
    axs[0].legend(fontsize=7, loc="center")
    fig.tight_layout()
    fig.savefig(HERE / "board_in_casting_step.png", dpi=110)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
