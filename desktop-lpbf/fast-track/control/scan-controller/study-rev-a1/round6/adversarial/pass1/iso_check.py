#!/usr/bin/env python3
"""Adversarial pass 1 (round 6): isolation gaps measured from the board file, independent of the check harness.

Usage: python3 iso_check.py BOARD.kicad_pcb DESIGN_DIR OUT.json [--refill]

1. Board against design.py: every pad's net equals the design's net for that pin; every design part is on the board.
2. Each net gets a domain from the board itself: the ground pour or plane it shares parts with is not used; instead
   a net's domain is the set of design.py part domains of the two-domain-free parts on it, and nets seen in two domains
   are listed. Parts whose own pads are in two domains (isolators, DC/DC modules) are split pad by pad by region.
3. For every copper layer: the smallest gap between LOGIC copper and LASER copper (tracks, vias, pads, zone fills),
   over the whole board and inside a window around U20, with the two items that set it.
4. With --refill: zones are refilled in memory first, and the change of filled area is reported.
"""
import importlib.util
import json
import sys

import pcbnew
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import nearest_points, unary_union
from shapely.strtree import STRtree

MM = 1e-6
board_path, design_dir, out_path = sys.argv[1:4]
refill = "--refill" in sys.argv

spec = importlib.util.spec_from_file_location("design", design_dir + "/design.py")
design = importlib.util.module_from_spec(spec)
sys.dont_write_bytecode = True
sys.modules["design"] = design
spec.loader.exec_module(design)

b = pcbnew.LoadBoard(board_path)
res = {"board": board_path}

if refill:
    before = {}
    for z in b.Zones():
        if z.GetIsRuleArea():
            continue
        for l in z.GetLayerSet().Seq():
            before[(z.GetZoneName(), z.GetNetname(), b.GetLayerName(l))] = z.GetFilledPolysList(l).Area() * 1e-12
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    diffs = {}
    for z in b.Zones():
        if z.GetIsRuleArea():
            continue
        for l in z.GetLayerSet().Seq():
            k = (z.GetZoneName(), z.GetNetname(), b.GetLayerName(l))
            a = z.GetFilledPolysList(l).Area() * 1e-12
            if abs(a - before[k]) > 1e-4:
                diffs["/".join(k)] = (round(before[k], 4), round(a, 4))
    res["refill_area_changes_mm2"] = diffs

# 1. board against design.py
want = {p.ref: p for p in design.PARTS}
have = {fp.GetReference(): fp for fp in b.GetFootprints()}
errs = []
for r in sorted(set(want) - set(have)):
    errs.append(f"{r} in design.py, not on the board")
for r in sorted(set(have) - set(want)):
    errs.append(f"{r} on the board, not in design.py")
npads = 0
for r in sorted(set(want) & set(have)):
    p, fp = want[r], have[r]
    if str(fp.GetFPID().GetUniStringLibId()) != p.footprint:
        errs.append(f"{r}: footprint {fp.GetFPID().GetUniStringLibId()} != {p.footprint}")
    if fp.GetValue() != p.value:
        errs.append(f"{r}: value {fp.GetValue()} != {p.value}")
    seen = set()
    for pad in fp.Pads():
        num = pad.GetNumber()
        if num == "":
            continue
        npads += 1
        seen.add(num)
        n = p.pins.get(num)
        got = pad.GetNetname()
        if n is None:
            if got and not got.startswith("unconnected-"):
                errs.append(f"{r}.{num}: board net {got}, pin not in design.py")
        elif n == "":
            if got and not got.startswith("unconnected-"):
                errs.append(f"{r}.{num}: board net {got}, design.py leaves it unconnected")
        elif got.rsplit("/", 1)[-1] != n:
            errs.append(f"{r}.{num}: board net {got} != design.py {n}")
    for num in p.pins:
        if num not in seen:
            errs.append(f"{r}.{num}: pin in design.py has no pad on the board")
    lc = fp.GetFieldText("LCSC") if fp.HasField("LCSC") else ""
    if (p.lcsc or "") and lc != p.lcsc:
        errs.append(f"{r}: LCSC field {lc!r} != design.py {p.lcsc!r}")
res["board_vs_design"] = {"parts": len(have), "pads_checked": npads, "errors": errs}

# 2. net domains from design.py parts, with two-domain parts split by where the pad is
BAR_H, HW = design.BAR_H, design.BAR_HW
BX = design.BAR_X


def region(x, y):
    if y < BAR_H - HW or x > BX["B3"] + HW:
        return "LOGIC"
    if y > BAR_H + HW:
        if x < BX["B1"] - HW:
            return "HEAD"
        if BX["B1"] + HW < x < BX["B2"] - HW:
            return "LASER"
        if BX["B2"] + HW < x < BX["B3"] - HW:
            return "FIELD"
    return "BARRIER"


net_dom = {}
for fp in b.GetFootprints():
    for pad in fp.Pads():
        n = pad.GetNetname()
        if not n or n.startswith("unconnected-"):
            continue
        pos = pad.GetPosition()
        net_dom.setdefault(n, set()).add(region(pos.x * MM, pos.y * MM))
res["nets_with_pads_in_more_than_one_region"] = {n: sorted(d) for n, d in net_dom.items() if len(d) > 1}
CH = {"CHASSIS", "CHASSIS_E"}


def dom(net):
    if net in CH:
        return "CHASSIS"
    d = net_dom.get(net, set())
    if len(d) > 1:
        d = d - {"BARRIER"}          # PS1 and PS2 have pins inside the band (pads 2 and 3); the net's other pads decide
    return sorted(d)[0] if len(d) == 1 else "MIXED:" + "+".join(sorted(d))


# 3. copper shapes per layer
layers = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]


def poly_from(sps):
    out = []
    for i in range(sps.OutlineCount()):
        o = sps.Outline(i)
        ext = [(o.CPoint(j).x * MM, o.CPoint(j).y * MM) for j in range(o.PointCount())]
        holes = []
        for h in range(sps.HoleCount(i)):
            ho = sps.Hole(i, h)
            holes.append([(ho.CPoint(j).x * MM, ho.CPoint(j).y * MM) for j in range(ho.PointCount())])
        if len(ext) >= 3:
            out.append(Polygon(ext, holes))
    return out


items = {l: [] for l in layers}      # (geom, net, label)
for t in b.GetTracks():
    n = t.GetNetname()
    if t.GetClass() == "PCB_VIA":
        p = t.GetPosition()
        for l in layers:
            g = Point(p.x * MM, p.y * MM).buffer(t.GetWidth(l) * MM / 2, 32)
            items[l].append((g, n, f"via {n} ({p.x*MM:.3f},{p.y*MM:.3f})"))
    else:
        s, e = t.GetStart(), t.GetEnd()
        g = LineString([(s.x * MM, s.y * MM), (e.x * MM, e.y * MM)]).buffer(t.GetWidth() * MM / 2, 16)
        items[t.GetLayer()].append((g, n, f"track {n} {b.GetLayerName(t.GetLayer())} ({s.x*MM:.3f},{s.y*MM:.3f})-({e.x*MM:.3f},{e.y*MM:.3f}) w{t.GetWidth()*MM:.2f}"))
for fp in b.GetFootprints():
    for pad in fp.Pads():
        n = pad.GetNetname()
        for l in layers:
            if not pad.IsOnLayer(l):
                continue
            sps = pcbnew.SHAPE_POLY_SET()
            pad.TransformShapeToPolygon(sps, l, 0, 2000, pcbnew.ERROR_INSIDE)
            for g in poly_from(sps):
                pos = pad.GetPosition()
                items[l].append((g, n, f"pad {fp.GetReference()}.{pad.GetNumber()} {n} ({pos.x*MM:.3f},{pos.y*MM:.3f})"))
for z in b.Zones():
    if z.GetIsRuleArea():
        continue
    for l in z.GetLayerSet().Seq():
        if l not in items:
            continue
        for g in poly_from(z.GetFilledPolysList(l)):
            items[l].append((g, z.GetNetname(), f"zone {z.GetNetname()} '{z.GetZoneName()}' {b.GetLayerName(l)}"))

WIN = box(92.0, 38.0, 108.5, 62.0)     # around U20 (center 101.9, 50.0); PS2 (x 109.3 to 112.1) is left out
pairs = [("LOGIC", "LASER"), ("LOGIC", "HEAD"), ("LOGIC", "FIELD"), ("HEAD", "LASER"), ("LASER", "FIELD")]
gaps = {}
mixed = sorted({n for l in layers for _, n, _ in items[l] if n and not n.startswith("unconnected-") and dom(n).startswith("MIXED")})
res["mixed_domain_nets_on_copper"] = mixed
for l in layers:
    ln = b.GetLayerName(l)
    by = {}
    for g, n, lab in items[l]:
        if not n or n.startswith("unconnected-"):
            d = "NONET"
        else:
            d = dom(n)
        by.setdefault(d, []).append((g, lab))
    for a, c in pairs:
        A, C = by.get(a, []), by.get(c, [])
        if not A or not C:
            continue
        A = [(g, lab) for g, lab in A if not lab.startswith(("pad PS1.", "pad PS2."))]
        C = [(g, lab) for g, lab in C if not lab.startswith(("pad PS1.", "pad PS2."))]
        tree = STRtree([g for g, _ in C])
        best = (1e9, None, None)
        bestw = (1e9, None, None)
        for g, lab in A:
            idx = tree.nearest(g)
            # nearest by bounding geometry is exact in shapely 2 (uses distance)
            d = g.distance(C[idx][0])
            if d < best[0]:
                best = (d, lab, C[idx][1])
            if a == "LOGIC" and c == "LASER" and g.intersects(WIN):
                gw = g.intersection(WIN)
                for j in tree.query(WIN):
                    cw = C[j][0].intersection(WIN)
                    if cw.is_empty or gw.is_empty:
                        continue
                    dd = gw.distance(cw)
                    if dd < bestw[0]:
                        p, q = nearest_points(gw, cw)
                        bestw = (dd, lab + f" at ({p.x:.3f},{p.y:.3f})", C[j][1] + f" at ({q.x:.3f},{q.y:.3f})")
        gaps[f"{ln} {a}|{c} (PS1 and PS2 pads left out)"] = {"min_gap_mm": round(best[0], 4), "a": best[1], "b": best[2]}
        if a == "LOGIC" and c == "LASER":
            gaps[f"{ln} {a}|{c} window around U20"] = {"min_gap_mm": round(bestw[0], 4), "a": bestw[1], "b": bestw[2]}
    # copper with no net or of another domain inside the barrier band near U20 (floating copper shortens creepage)
    band = box(92.0, BAR_H - HW, 112.0, BAR_H + HW)
    inband = sorted({lab for d in by for g, lab in by[d] if g.intersects(band)})
    gaps[f"{ln} copper inside the barrier band x 92..112"] = inband
res["gaps"] = gaps

# 4. keep-out rule areas
ra = []
for z in b.Zones():
    if z.GetIsRuleArea():
        o = z.Outline().Outline(0)
        ra.append({"name": z.GetZoneName(), "layers": sorted(b.GetLayerName(l) for l in z.GetLayerSet().Seq()),
                   "pts": [(round(o.CPoint(j).x * MM, 4), round(o.CPoint(j).y * MM, 4)) for j in range(o.PointCount())],
                   "no_tracks": z.GetDoNotAllowTracks(), "no_vias": z.GetDoNotAllowVias(),
                   "no_pour": z.GetDoNotAllowCopperPour(), "no_pads": z.GetDoNotAllowPads()})
res["rule_areas"] = ra
json.dump(res, open(out_path, "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "rule_areas"}, indent=1))
print("rule areas:", len(ra))
