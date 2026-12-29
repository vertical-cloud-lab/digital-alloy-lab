#!/usr/bin/env python3
"""Propose new positions for parts that sit in the wrong place, and check that each position is free.

    python3 move_check.py propose BOARD.kicad_pcb wants.json moves.json
    python3 move_check.py check   BOARD.kicad_pcb moves.json [--save moved.kicad_pcb] [--md out.md] [--json out.json]

"propose" searches, part by part, for the spot nearest to what the part serves. wants.json lists the parts in the
order to place them:

    [{"ref": "C4", "to": [["C4@+5V", "L1.2", 1.0], ["C4@GND", "U1.9", 0.2]], "radius": 8, "rot": [0, 90, 180, 270]}, ...]

Each "to" entry is (pad of the part, pad it must be near, weight). Every part in the list is lifted off the board
first, so they can take each other's old places. A spot is allowed when the part's courtyard overlaps no other
courtyard (with `gap` to spare), stays inside the board edge and out of every keep-out area, and its pads touch no
pad or hole of another part. Among the allowed spots the one with the smallest weighted pad-to-pad distance wins;
copper of other nets under the new pads counts a little against a spot, since it will have to be routed again.

"check" is the independent test. It moves the footprints with KiCad's own code, saves the board, reads it back,
and reports for each moved part: courtyard overlaps, distance to the nearest neighbor and to the board edge,
keep-out areas touched, and every track or via of another net that now lies under its pads (the copper that has to
move). The tracks themselves are not rerouted: this is a placement, to be routed again.

moves.json: {"C4": {"x": 161.2, "y": 43.6, "rot": 90, "why": "..."}, ...} (millimeters, KiCad board coordinates,
rotation in degrees as KiCad shows it; the side is not changed).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kicad_board import Board  # noqa: E402


def _shapely():
    from shapely import affinity
    from shapely.geometry import LineString, Point, Polygon, box
    from shapely.ops import unary_union
    from shapely.strtree import STRtree
    return affinity, LineString, Point, Polygon, box, unary_union, STRtree


def local_geometry(kb, ref, rots):
    """Courtyard and pad polygons of a footprint at the origin for each rotation, from KiCad itself."""
    import pcbnew
    mm = pcbnew.ToMM
    fp = kb.FindFootprintByReference(ref)
    pos0, rot0 = fp.GetPosition(), fp.GetOrientationDegrees()
    out = {}

    def pts(chain):
        return [(mm(chain.CPoint(i).x), mm(chain.CPoint(i).y)) for i in range(chain.PointCount())]

    for rot in rots:
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(pcbnew.VECTOR2I(0, 0))
        fp.BuildCourtyardCaches()
        lay = pcbnew.B_CrtYd if fp.GetLayer() == pcbnew.B_Cu else pcbnew.F_CrtYd
        cy = fp.GetCourtyard(lay)
        court = [pts(cy.COutline(i)) for i in range(cy.OutlineCount())]
        pads = []
        for kp in fp.Pads():
            first = next((l for l in kp.GetLayerSet().CuStack()), pcbnew.F_Cu)
            ps = kp.GetEffectivePolygon(first, pcbnew.ERROR_INSIDE)
            poly = pts(ps.COutline(0)) if ps.OutlineCount() else []
            pads.append(dict(num=kp.GetNumber(), net=kp.GetNetname(), poly=poly, drill=mm(max(kp.GetDrillSize().x, kp.GetDrillSize().y)),
                             layers=[kb.GetLayerName(l) for l in kp.GetLayerSet().CuStack()]))
        if not court:
            bb = fp.GetBoundingBox(False)
            court = [[(mm(bb.GetLeft()), mm(bb.GetTop())), (mm(bb.GetRight()), mm(bb.GetTop())),
                      (mm(bb.GetRight()), mm(bb.GetBottom())), (mm(bb.GetLeft()), mm(bb.GetBottom()))]]
        out[rot] = dict(court=court, pads=pads)
    fp.SetOrientationDegrees(rot0)
    fp.SetPosition(pos0)
    fp.BuildCourtyardCaches()
    return out


def rule_areas(kb):
    import pcbnew
    mm = pcbnew.ToMM
    out = []
    for z in kb.Zones():
        if not z.GetIsRuleArea():
            continue
        o = z.Outline()
        for i in range(o.OutlineCount()):
            ch = o.COutline(i)
            poly = [(mm(ch.CPoint(k).x), mm(ch.CPoint(k).y)) for k in range(ch.PointCount())]
            out.append(dict(name=z.GetZoneName(), poly=poly, no_footprints=bool(z.GetDoNotAllowFootprints()),
                            no_tracks=bool(z.GetDoNotAllowTracks()), no_pads=bool(z.GetDoNotAllowPads()),
                            no_copper=bool(z.GetDoNotAllowZoneFills()) if hasattr(z, "GetDoNotAllowZoneFills") else bool(z.GetDoNotAllowCopperPour()),
                            layers=[kb.GetLayerName(l) for l in z.GetLayerSet().CuStack()]))
    return out


def _pad_of(spec, board):
    """'C4@+5V' or 'L1.2' -> (ref, selector) where selector picks pads by net or number."""
    if "@" in spec:
        ref, net = spec.split("@", 1)
        return ref, ("net", net)
    ref, num = spec.split(".", 1)
    return ref, ("num", num)


def propose(board_path, wants, gap=0.15, edge=0.6, step=0.25):
    import pcbnew
    affinity, LineString, Point, Polygon, box, unary_union, STRtree = _shapely()
    kb = pcbnew.LoadBoard(board_path)
    b = Board.load(board_path)
    lifted = {w["ref"] for w in wants}
    areas = rule_areas(kb)
    keep = [Polygon(a["poly"]) for a in areas if (a["no_footprints"] or a["no_pads"] or a["no_tracks"] or a["no_copper"]) and len(a["poly"]) >= 3]
    bx0, by0, bx1, by1 = b.bbox
    inside = box(bx0 + edge, by0 + edge, bx1 - edge, by1 - edge)

    def fixed_shapes(side):
        courts, pads = [], []
        for p in b.parts.values():
            if p.ref in lifted:
                continue
            if p.side == side:
                for o in p.court:
                    if len(o) >= 3:
                        courts.append(Polygon(o).buffer(0))
            for q in p.pads:
                if (q.drill > 0 or p.side == side) and len(q.poly) >= 3:
                    pads.append(Polygon(q.poly).buffer(0))
        return courts, pads

    placed = {}       # ref -> dict(x, y, rot, court polys, pads)
    out = {}
    for w in wants:
        ref = w["ref"]
        part = b.parts[ref]
        rots = w.get("rot", [0, 90, 180, 270])
        geo = local_geometry(kb, ref, rots)
        courts, pads = fixed_shapes(part.side)
        for pr, g in placed.items():
            if b.parts[pr].side == part.side:
                courts += [Polygon(o).buffer(0) for o in g["court"]]
            pads += [Polygon(q["poly"]).buffer(0) for q in g["pads"] if len(q["poly"]) >= 3]
        tree_c, tree_p = STRtree(courts), STRtree(pads)
        layer = "B.Cu" if part.side == "B" else "F.Cu"
        foreign = [(LineString([t["a"], t["b"]]).buffer(t["w"] / 2), t["net"]) for t in b.tracks if t["layer"] == layer]
        foreign += [(Point(v["x"], v["y"]).buffer(v["dia"] / 2), v["net"]) for v in b.vias]
        tree_f = STRtree([f[0] for f in foreign])
        # targets: resolve the other end of each "to" (a fixed part, or one already placed)
        targets = []
        for mine, other, wt in w["to"]:
            oref, osel = _pad_of(other, b)
            if oref in placed:
                polys = [Polygon(q["poly"]) for q in placed[oref]["pads"] if (q["net"] == osel[1] if osel[0] == "net" else q["num"] == osel[1])]
            else:
                polys = [Polygon(q.poly) for q in b.parts[oref].pads if (q.net == osel[1] if osel[0] == "net" else q.num == osel[1])]
            if not polys:
                raise SystemExit(f"{ref}: target {other} not found")
            mref, msel = _pad_of(mine, b)
            targets.append((msel, unary_union(polys), float(wt)))
        cx, cy = (w.get("around") or [targets[0][1].centroid.x, targets[0][1].centroid.y])
        R = w.get("radius", 8.0)
        best = []
        n = int(R / step)
        for rot in rots:
            g = geo[rot]
            court0 = unary_union([Polygon(o).buffer(0) for o in g["court"]])
            pads0 = [(Polygon(q["poly"]).buffer(0), q) for q in g["pads"] if len(q["poly"]) >= 3]
            for ix in range(-n, n + 1):
                for iy in range(-n, n + 1):
                    x, y = round((cx + ix * step) / step) * step, round((cy + iy * step) / step) * step
                    if (x - cx) ** 2 + (y - cy) ** 2 > R * R:
                        continue
                    court = affinity.translate(court0, x, y)
                    if not inside.contains(court):
                        continue
                    cb = court.buffer(gap)
                    if any(cb.intersects(courts[i]) for i in tree_c.query(cb)):
                        continue
                    if any(court.intersects(k) for k in keep):
                        continue
                    pp = [(affinity.translate(poly, x, y), q) for poly, q in pads0]
                    if any(p.buffer(0.2).intersects(pads[i]) for p, _ in pp for i in tree_p.query(p.buffer(0.2))):
                        continue
                    cost = 0.0
                    for msel, tgt, wt in targets:
                        mine_polys = [p for p, q in pp if (q["net"] == msel[1] if msel[0] == "net" else q["num"] == msel[1])]
                        cost += wt * min(p.distance(tgt) for p in mine_polys)
                    under = 0
                    for p, q in pp:
                        for i in tree_f.query(p):
                            if foreign[i][1] != q["net"] and p.intersects(foreign[i][0]):
                                under += 1
                    cost += 0.05 * under + 0.002 * math.hypot(x - cx, y - cy)
                    best.append((cost, x, y, rot, under))
        if not best:
            raise SystemExit(f"{ref}: no free spot within {R} mm of ({cx:.1f}, {cy:.1f})")
        best.sort()
        cost, x, y, rot, under = best[0]
        g = geo[rot]
        placed[ref] = dict(x=x, y=y, rot=rot, court=[[(px + x, py + y) for px, py in o] for o in g["court"]],
                           pads=[dict(q, poly=[(px + x, py + y) for px, py in q["poly"]]) for q in g["pads"]])
        out[ref] = dict(x=round(x, 3), y=round(y, 3), rot=rot, was=dict(x=round(part.x, 3), y=round(part.y, 3), rot=part.rot),
                        why=w.get("why", ""), to=w["to"])
        print(f"{ref}: ({part.x:.2f}, {part.y:.2f}) rot {part.rot:.0f} -> ({x:.2f}, {y:.2f}) rot {rot}  cost {cost:.2f}, "
              f"{under} foreign copper items under its pads, {len(best)} spots allowed", flush=True)
    return out


def check(board_path, moves, save=None):
    import pcbnew
    affinity, LineString, Point, Polygon, box, unary_union, STRtree = _shapely()
    kb = pcbnew.LoadBoard(board_path)
    for ref, m in moves.items():
        fp = kb.FindFootprintByReference(ref)
        if fp is None:
            raise SystemExit(f"no part {ref} on the board")
        fp.SetOrientationDegrees(float(m["rot"]))
        fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(float(m["x"])), pcbnew.FromMM(float(m["y"]))))
    save = save or "/tmp/_moved.kicad_pcb"
    pcbnew.SaveBoard(save, kb)
    areas = rule_areas(kb)
    b = Board.load(save)
    b0 = Board.load(board_path)
    bx0, by0, bx1, by1 = b.bbox
    res = {}
    for ref, m in moves.items():
        p = b.parts[ref]
        court = unary_union([Polygon(o).buffer(0) for o in p.court]) if p.court else box(*p.bbox)
        r = dict(x=m["x"], y=m["y"], rot=m["rot"], was=dict(x=round(b0.parts[ref].x, 3), y=round(b0.parts[ref].y, 3), rot=b0.parts[ref].rot),
                 value=p.value, footprint=p.fpid.split(":")[-1], why=m.get("why", ""))
        over, nearest = [], (float("inf"), None)
        for o in b.parts.values():
            if o.ref == ref or o.side != p.side:
                continue
            oc = unary_union([Polygon(c).buffer(0) for c in o.court]) if o.court else box(*o.bbox)
            if court.intersects(oc) and court.intersection(oc).area > 1e-4:
                over.append(dict(ref=o.ref, area_mm2=round(court.intersection(oc).area, 3), fitted=not o.dnp, moved=o.ref in moves))
            d = court.distance(oc)
            if d < nearest[0]:
                nearest = (d, o.ref)
        r["courtyard_overlaps"] = over
        r["nearest_courtyard"] = dict(ref=nearest[1], mm=round(nearest[0], 2))
        cb = court.bounds
        r["edge_mm"] = round(min(cb[0] - bx0, cb[1] - by0, bx1 - cb[2], by1 - cb[3]), 2)
        r["keepouts"] = [a["name"] or "(unnamed)" for a in areas if len(a["poly"]) >= 3 and court.intersects(Polygon(a["poly"]))]
        # pads against other parts' pads and holes
        clash = []
        for q in p.pads:
            pq = Polygon(q.poly).buffer(0)
            for o in b.parts.values():
                if o.ref == ref:
                    continue
                for oq in o.pads:
                    if (oq.drill > 0 or o.side == p.side) and abs(oq.x - q.x) < 8 and abs(oq.y - q.y) < 8:
                        d = pq.distance(Polygon(oq.poly).buffer(0))
                        if d < 0.2 and oq.net != q.net:
                            clash.append(dict(pad=q.name, other=oq.name, mm=round(d, 2)))
        r["pad_clashes"] = clash
        # copper of other nets that now lies under the pads (it has to be routed again), and vias under any pad
        layer = "B.Cu" if p.side == "B" else "F.Cu"
        under, vias_in = [], []
        for q in p.pads:
            pq = Polygon(q.poly).buffer(0)
            pqc = pq.buffer(0.15)
            for t in b.tracks:
                if t["layer"] != layer or t["net"] == q.net:
                    continue
                if min(t["a"][0], t["b"][0]) - 1 > pqc.bounds[2] or max(t["a"][0], t["b"][0]) + 1 < pqc.bounds[0]:
                    continue
                if LineString([t["a"], t["b"]]).buffer(t["w"] / 2).intersects(pqc):
                    under.append(dict(pad=q.name, net=t["net"], kind="track"))
            for v in b.vias:
                vp = Point(v["x"], v["y"]).buffer(v["dia"] / 2)
                if vp.intersects(pqc) and v["net"] != q.net:
                    under.append(dict(pad=q.name, net=v["net"], kind="via"))
                if vp.intersects(pq):
                    vias_in.append(dict(pad=q.name, net=v["net"]))
        r["foreign_copper"] = under
        r["foreign_nets"] = sorted({u["net"] for u in under})
        r["vias_in_pads"] = vias_in
        r["free"] = not over and not clash and not r["keepouts"] and r["edge_mm"] >= 0.3
        res[ref] = r
    return res, save, b


def report_md(res, board_path):
    out = [f"# Corrected placement, checked against {os.path.basename(board_path)}", "",
           "Each row is a part moved with KiCad's own code and read back. \"Free\" means: its courtyard overlaps no other part's, "
           "its pads touch no other part's pad or hole, it is clear of every keep-out area and at least 0.3 mm inside the board edge. "
           "The last column lists nets whose present tracks or vias pass under the new pads: that copper has to be routed again, "
           "which any move needs anyway.", "",
           "| Part | Value | From x, y, rot | To x, y, rot | Free | Nearest courtyard | Edge, mm | Copper to reroute under its pads |",
           "|---|---|---|---|---|---|---|---|"]
    for ref, r in res.items():
        bad = []
        if r["courtyard_overlaps"]:
            bad.append("overlaps " + ", ".join(o["ref"] for o in r["courtyard_overlaps"]))
        if r["pad_clashes"]:
            bad.append("pad clash " + ", ".join(sorted({c["other"] for c in r["pad_clashes"]})))
        if r["keepouts"]:
            bad.append("in keep-out " + ", ".join(r["keepouts"]))
        if r["edge_mm"] < 0.3:
            bad.append("at the edge")
        w = r["was"]
        out.append(f"| {ref} | {r['value']} | {w['x']:.2f}, {w['y']:.2f}, {w['rot']:.0f} | **{r['x']:.2f}, {r['y']:.2f}, {r['rot']:.0f}** | "
                   f"{'yes' if r['free'] else 'NO: ' + '; '.join(bad)} | {r['nearest_courtyard']['ref']} at {r['nearest_courtyard']['mm']:.2f} mm | "
                   f"{r['edge_mm']:.2f} | {', '.join(r['foreign_nets']) or 'none'} |")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("propose")
    a1.add_argument("board")
    a1.add_argument("wants")
    a1.add_argument("moves")
    a2 = sub.add_parser("check")
    a2.add_argument("board")
    a2.add_argument("moves")
    a2.add_argument("--save")
    a2.add_argument("--md")
    a2.add_argument("--json")
    a = ap.parse_args()
    if a.cmd == "propose":
        moves = propose(a.board, json.load(open(a.wants)))
        json.dump(moves, open(a.moves, "w"), indent=1)
        return 0
    moves = json.load(open(a.moves))
    res, save, _ = check(a.board, moves, a.save)
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)
    if a.md:
        open(a.md, "w").write(report_md(res, a.board))
    bad = [k for k, r in res.items() if not r["free"]]
    for k, r in res.items():
        print(f"{k}: {'free' if r['free'] else 'NOT FREE'}; nearest {r['nearest_courtyard']}; edge {r['edge_mm']} mm; "
              f"reroute {r['foreign_nets']}; overlaps {[o['ref'] for o in r['courtyard_overlaps']]}; clashes {r['pad_clashes'][:3]}; keep-outs {r['keepouts']}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
