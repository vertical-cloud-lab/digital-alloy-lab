#!/usr/bin/env python3
"""Plant a placement fault in a COPY of a KiCad board, to show the placement check catches it.

    python3 -I plant_fault.py BOARD.kicad_pcb OUT.kicad_pcb --move C17,C18 [--distance 35]
    python3 -I plant_fault.py BOARD.kicad_pcb OUT.kicad_pcb --dnp U4

--move lifts each named footprint and puts it down about `distance` mm away (35 by default, then up to 5 mm either
side), at the first of 64 directions where its courtyard stays on the board and overlaps no other courtyard, none of
its pads lands on a track or via, and no pad lands in a pour of its own net unless that net is a ground (so no copper
joins a supply pad again by accident; a ground pad meeting the ground pour is what would happen on a real board).
Pours of other nets under the new spot are allowed and listed (on a real board they would be cut back around the
part). The tracks stay where they were: on a routed board the moved pads are no longer joined to anything, which is
why such a board is also checked with --unrouted.
--dnp marks a footprint "do not populate", as KiCad's own DNP flag. The original file is never written; OUT must be a
different path. Prints what it did as JSON.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys

import pcbnew


def box(fp):
    """Courtyard bounding box of a footprint (its pads' box if it has no courtyard), in mm."""
    mm = pcbnew.ToMM
    lay = pcbnew.B_CrtYd if fp.GetLayer() == pcbnew.B_Cu else pcbnew.F_CrtYd
    try:
        cy = fp.GetCourtyard(lay)
        if cy.OutlineCount():
            bb = cy.BBox()
            return (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
    except Exception:
        pass
    bb = fp.GetBoundingBox(False)
    return (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))


def overlaps(a, b, gap=0.2):
    return not (a[2] + gap <= b[0] or b[2] + gap <= a[0] or a[3] + gap <= b[1] or b[3] + gap <= a[1])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("board")
    ap.add_argument("out")
    ap.add_argument("--move", help="references to move, comma separated (each to its own spot)")
    ap.add_argument("--distance", type=float, default=35.0)
    ap.add_argument("--dnp", help="references to mark not fitted, comma separated")
    a = ap.parse_args()
    if os.path.abspath(a.board) == os.path.abspath(a.out):
        sys.exit("refusing to overwrite the original board: give another OUT path")
    kb = pcbnew.LoadBoard(a.board)
    mm, iu = pcbnew.ToMM, pcbnew.FromMM
    fps = {fp.GetReference(): fp for fp in kb.GetFootprints()}
    did = dict(board=os.path.basename(a.board), out=a.out)
    if a.move:
        refs = a.move.split(",")
        moved = [fps[r] for r in refs]
        others = [box(fp) for r, fp in fps.items() if r not in refs]
        eb = kb.GetBoardEdgesBoundingBox()
        edge = (mm(eb.GetLeft()) + 1, mm(eb.GetTop()) + 1, mm(eb.GetRight()) - 1, mm(eb.GetBottom()) - 1)
        copper = []
        for t in kb.GetTracks():
            bb = t.GetBoundingBox()
            copper.append((mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())))
        pours = []          # (net, layer, filled polygons)
        for z in kb.Zones():
            if z.GetIsRuleArea():
                continue
            for layer in z.GetLayerSet().CuStack():
                if z.HasFilledPolysForLayer(layer):
                    pours.append((z.GetNetname(), layer, z.GetFilledPolysList(layer)))
        pads0 = [[(mm(p.GetBoundingBox().GetLeft()), mm(p.GetBoundingBox().GetTop()), mm(p.GetBoundingBox().GetRight()),
                   mm(p.GetBoundingBox().GetBottom())) for p in fp.Pads()] for fp in moved]
        padinfo = [[(p.GetNetname(), set(p.GetLayerSet().CuStack())) for p in fp.Pads()] for fp in moved]

        def pour_hits(dx, dy, which):
            """Pours under the moved pads of the parts `which`: (own-net hits, other-net hits)."""
            own, other = [], set()
            for ps, info in [(pads0[j], padinfo[j]) for j in which]:
                for b, (net, lays) in zip(ps, info):
                    pts = [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), (b[0], b[1]), (b[2], b[1]), (b[0], b[3]), (b[2], b[3])]
                    for (zn, zl, poly) in pours:
                        if zl not in lays:
                            continue
                        if any(poly.Contains(pcbnew.VECTOR2I(iu(x + dx), iu(y + dy))) for x, y in pts):
                            if zn == net and not re.match(r"(?i)^/?(.*/)?[A-Z]{0,3}GND", net):
                                own.append(zn)
                            elif zn != net:
                                other.add((zn, kb.GetLayerName(zl)))
            return own, other
        did["moved"] = []
        for i, fp in enumerate(moved):           # each part on its own: a free spot about `distance` mm away
            b0 = box(fp)
            choice = None
            why = {"edge": 0, "courtyard": 0, "track or via": 0, "own pour": 0}
            for dist in [a.distance + s_ for k_ in range(6) for s_ in ((k_, -k_) if k_ else (0,))]:
                for k in range(64):
                    ang = 2 * math.pi * k / 64
                    dx, dy = dist * math.cos(ang), dist * math.sin(ang)
                    nb = (b0[0] + dx, b0[1] + dy, b0[2] + dx, b0[3] + dy)
                    if nb[0] < edge[0] or nb[1] < edge[1] or nb[2] > edge[2] or nb[3] > edge[3]:
                        why["edge"] += 1
                        continue
                    if any(overlaps(nb, o) for o in others):
                        why["courtyard"] += 1
                        continue
                    if any(overlaps((p[0] + dx, p[1] + dy, p[2] + dx, p[3] + dy), c, 0.3) for p in pads0[i] for c in copper):
                        why["track or via"] += 1
                        continue
                    own, other = pour_hits(dx, dy, [i])
                    if own:
                        why["own pour"] += 1
                        continue
                    choice = (dx, dy, math.degrees(ang), dist, other, nb)
                    break
                if choice:
                    break
            if choice is None:
                sys.exit(f"no free spot {a.distance} +/- 5 mm away for {fp.GetReference()}; directions rejected by: {why}")
            dx, dy, ang, dist, other, nb = choice
            others.append(nb)
            x0, y0 = mm(fp.GetPosition().x), mm(fp.GetPosition().y)
            fp.Move(pcbnew.VECTOR2I(iu(dx), iu(dy)))
            did["moved"].append(dict(ref=fp.GetReference(), value=fp.GetValue(), from_mm=[round(x0, 2), round(y0, 2)],
                                     to_mm=[round(mm(fp.GetPosition().x), 2), round(mm(fp.GetPosition().y), 2)],
                                     distance_mm=round(dist, 1), direction_deg=round(ang, 1),
                                     pours_of_other_nets_under_it=sorted(f"{n} on {l}" for n, l in other)))
    if a.dnp:
        did["dnp"] = []
        for r in a.dnp.split(","):
            fps[r].SetDNP(True)
            did["dnp"].append(dict(ref=r, value=fps[r].GetValue()))
    pcbnew.SaveBoard(a.out, kb)
    print(json.dumps(did, indent=1))


if __name__ == "__main__":
    main()
