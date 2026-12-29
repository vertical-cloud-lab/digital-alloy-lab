#!/usr/bin/env python3
"""Can a net reach a pad at all? Which pads of a net lie in the same copper region as a given pad.

    python3 reach_check.py BOARD.kicad_pcb PAD NET [NET ...] [--json out.json]
    python3 reach_check.py round2b.kicad_pcb J3.2 CHASSIS CHASSIS_E

A rule area that forbids tracks on every copper layer (an isolation barrier, an edge keep-out, a notch) is a wall no
route can cross, since a track would have to pass through it on some layer and vias are no way around it. This
takes the board outline, removes every such area, and splits what is left into regions. It then reports the region
the pad is in, and which pads of each named net are in it. A new part that must join that pad to one of those nets
can only be placed and routed if the net has a pad in the same region (or the walls change).

Other copper is not a wall here (a route can go around it), so "same region" is necessary, not sufficient.
Needs KiCad's pcbnew module and shapely.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import pcbnew
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

MM = pcbnew.ToMM


def polys(sps):
    """SHAPE_POLY_SET -> list of shapely polygons (outlines with holes)."""
    out = []
    for i in range(sps.OutlineCount()):
        o = sps.Outline(i)
        shell = [(MM(o.CPoint(k).x), MM(o.CPoint(k).y)) for k in range(o.PointCount())]
        holes = []
        for h in range(sps.HoleCount(i)):
            hh = sps.Hole(i, h)
            holes.append([(MM(hh.CPoint(k).x), MM(hh.CPoint(k).y)) for k in range(hh.PointCount())])
        if len(shell) >= 3:
            out.append(Polygon(shell, holes))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("board")
    ap.add_argument("pad", help="REF.NUMBER, for example J3.2")
    ap.add_argument("nets", nargs="+")
    ap.add_argument("--json")
    a = ap.parse_args(argv)

    b = pcbnew.LoadBoard(a.board)
    outline = pcbnew.SHAPE_POLY_SET()
    if not b.GetBoardPolygonOutlines(outline):
        sys.exit("could not build the board outline")
    board = unary_union(polys(outline))

    copper = [l for l in b.GetEnabledLayers().CuStack()]
    walls, wall_names = [], []
    for z in b.Zones():
        if not (z.GetIsRuleArea() and z.GetDoNotAllowTracks()):
            continue
        if not all(z.GetLayerSet().Contains(l) for l in copper):
            continue                                   # a route could pass on another layer
        walls.append(unary_union(polys(z.Outline())))
        wall_names.append(z.GetZoneName() or "(unnamed rule area)")
    free = board.difference(unary_union(walls)) if walls else board
    regions = list(getattr(free, "geoms", [free]))

    def region_of(pt):
        p = Point(pt)
        for i, r in enumerate(regions):
            if r.buffer(1e-6).contains(p):
                return i
        return None

    ref, num = a.pad.split(".", 1)
    fp = b.FindFootprintByReference(ref)
    if fp is None:
        sys.exit(f"no part {ref}")
    target = [p for p in fp.Pads() if p.GetNumber() == num]
    if not target:
        sys.exit(f"{ref} has no pad {num}")
    tp = target[0].GetPosition()
    tpt = (MM(tp.x), MM(tp.y))
    treg = region_of(tpt)

    res = dict(board=os.path.basename(a.board), pad=a.pad, pad_xy=[round(v, 2) for v in tpt],
               walls=sorted(set(wall_names)), regions=len(regions), pad_region=treg,
               pad_region_bbox=[round(v, 2) for v in regions[treg].bounds] if treg is not None else None, nets={})
    for net in a.nets:
        rows = []
        for f in b.GetFootprints():
            for p in f.Pads():
                if p.GetNetname() != net:
                    continue
                q = p.GetPosition()
                xy = (MM(q.x), MM(q.y))
                rows.append(dict(pad=f"{f.GetReference()}.{p.GetNumber()}", xy=[round(v, 2) for v in xy],
                                 region=region_of(xy)))
        same = sorted({r["pad"] for r in rows if r["region"] == treg and treg is not None})
        res["nets"][net] = dict(pads=len(rows), in_pad_region=same,
                                regions={str(k): sorted({r["pad"] for r in rows if r["region"] == k})
                                         for k in sorted({r["region"] for r in rows}, key=lambda v: (v is None, v))})
    print(f"{a.pad} at {res['pad_xy']}: region {treg} of {len(regions)} "
          f"(bounding box {res['pad_region_bbox']}); walls: {', '.join(res['walls'])}")
    for net, v in res["nets"].items():
        print(f"  {net}: {v['pads']} pads; in {a.pad}'s region: {', '.join(v['in_pad_region']) or 'none'}; "
              f"by region: {v['regions']}")
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)
    return 0 if all(v["in_pad_region"] for v in res["nets"].values()) else 1


if __name__ == "__main__":
    sys.exit(main())
