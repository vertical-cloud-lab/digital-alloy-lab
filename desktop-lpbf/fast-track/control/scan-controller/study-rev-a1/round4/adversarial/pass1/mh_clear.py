#!/usr/bin/python3
"""Copper clearance to each mounting pad (MH1..MH4) on every copper layer. Usage: mh_clear.py board.kicad_pcb"""
import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
MM = 1e6
layers = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]


def dist_poly_to_pt_circle(polyset, c, r):
    """min distance from polygon set outline to circle (center c, radius r), in mm; negative if overlapping"""
    best = None
    for i in range(polyset.OutlineCount()):
        ol = polyset.Outline(i)
        chains = [ol] + [polyset.Hole(i, h) for h in range(polyset.HoleCount(i))]
        for ch in chains:
            n = ch.PointCount()
            for j in range(n):
                p, q = ch.CPoint(j), ch.CPoint((j + 1) % n)
                seg = pcbnew.SEG(p, q)
                d = seg.Distance(c)
                if best is None or d < best:
                    best = d
    return None if best is None else best / MM - r


for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    ref = fp.GetReference()
    if not ref.startswith("MH"):
        continue
    pads = list(fp.Pads())
    main = max(pads, key=lambda p: p.GetSize(pcbnew.F_Cu).x)
    c = main.GetPosition()
    r = main.GetSize(pcbnew.F_Cu).x / 2 / MM
    print(f"{ref} at ({c.x / MM:.3f}, {c.y / MM:.3f}) net '{main.GetNetname()}' main pad dia {2 * r:.2f} mm, drill "
          f"{main.GetDrillSize().x / MM:.2f}, {len(pads)} pads, layers "
          f"{[b.GetLayerName(l) for l in main.GetLayerSet().Seq() if pcbnew.IsCopperLayer(l)]}")
    # outermost extent of all pads of this footprint (the small vias sit inside the ring)
    rmax = max(((p.GetPosition() - c).EuclideanNorm() / MM + p.GetSize(pcbnew.F_Cu).x / 2 / MM) for p in pads)
    print(f"   outermost copper of the footprint: r = {rmax:.3f} mm")
    for lay in layers:
        ln = b.GetLayerName(lay)
        rows = []
        for z in b.Zones():
            if z.GetIsRuleArea() or not z.IsOnLayer(lay):
                continue
            if z.GetNetname() == main.GetNetname() and main.GetNetname():
                continue
            fill = z.GetFilledPolysList(lay)
            d = dist_poly_to_pt_circle(fill, c, r)
            if d is not None and d < 3:
                rows.append((d, f"zone '{z.GetZoneName()}' {z.GetNetname()}"))
        for t in b.GetTracks():
            if t.Type() == pcbnew.PCB_VIA_T:
                if not t.IsOnLayer(lay):
                    continue
                d = (t.GetPosition() - c).EuclideanNorm() / MM - r - t.GetWidth(lay) / 2 / MM
                if d < 3:
                    rows.append((d, f"via {t.GetNetname()} at ({t.GetPosition().x / MM:.3f},{t.GetPosition().y / MM:.3f})"))
            elif t.GetLayer() == lay:
                seg = pcbnew.SEG(t.GetStart(), t.GetEnd())
                d = seg.Distance(c) / MM - r - t.GetWidth() / 2 / MM
                if d < 3:
                    rows.append((d, f"track {t.GetNetname()} w{t.GetWidth() / MM} ({t.GetStart().x / MM:.3f},{t.GetStart().y / MM:.3f})-({t.GetEnd().x / MM:.3f},{t.GetEnd().y / MM:.3f})"))
        for f2 in b.GetFootprints():
            if f2.GetReference() == ref:
                continue
            for p in f2.Pads():
                if not p.IsOnLayer(lay):
                    continue
                sh = p.GetEffectivePolygon(lay, pcbnew.ERROR_INSIDE)
                d = dist_poly_to_pt_circle(sh, c, r)
                if d is not None and d < 3:
                    rows.append((d, f"pad {f2.GetReference()}.{p.GetNumber()} {p.GetNetname()}"))
        rows.sort()
        print(f"   {ln}: " + ("; ".join(f"{d:.3f} mm {what}" for d, what in rows[:5]) if rows else "nothing within 3 mm"))
