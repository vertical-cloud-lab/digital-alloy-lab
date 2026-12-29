#!/usr/bin/env python3
"""Dump a .kicad_pcb to JSON with KiCad's own pcbnew module: footprints and pads, tracks, vias, zones, drawings.

    python3 dump_board.py board.kicad_pcb out.json

Lengths in mm, KiCad's board coordinates (y down). Used by the comparison and review scripts in this folder.
"""
import json
import sys

import pcbnew

mm = pcbnew.ToMM


def pt(p):
    return [round(mm(p.x), 4), round(mm(p.y), 4)]


def layers_of(item, board):
    return [board.GetLayerName(l) for l in item.GetLayerSet().Seq()]


def main(src, dst):
    b = pcbnew.LoadBoard(src)
    out = {"file": src, "footprints": [], "tracks": [], "vias": [], "zones": [], "drawings": []}
    for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
        d = {
            "ref": fp.GetReference(), "value": fp.GetValue(), "fpid": fp.GetFPID().GetUniStringLibId(),
            "pos": pt(fp.GetPosition()), "rot": round(fp.GetOrientationDegrees(), 3), "layer": b.GetLayerName(fp.GetLayer()),
            "attr": fp.GetAttributes(), "dnp": fp.IsDNP(), "exclude_bom": bool(fp.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_BOM),
            "exclude_pos": bool(fp.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_POS_FILES), "locked": fp.IsLocked(),
            "fields": {f.GetName(): f.GetText() for f in fp.GetFields()},
            "pads": [], "graphics": [],
        }
        for p in fp.Pads():
            d["pads"].append({
                "num": p.GetNumber(), "net": p.GetNetname(), "pos": pt(p.GetPosition()),
                "size": [round(mm(p.GetSize().x), 4), round(mm(p.GetSize().y), 4)],
                "drill": [round(mm(p.GetDrillSize().x), 4), round(mm(p.GetDrillSize().y), 4)],
                "shape": p.GetShape(), "attrib": p.GetAttribute(), "rot": round(p.GetOrientationDegrees(), 3),
                "layers": layers_of(p, b), "pinfunc": p.GetPinFunction(), "pintype": p.GetPinType(),
                "rratio": round(p.GetRoundRectRadiusRatio(), 4),
                "zone_conn": p.GetLocalZoneConnection(), "mask_margin": p.GetLocalSolderMaskMargin(),
                "paste_margin": p.GetLocalSolderPasteMargin(),
                "bbox": [round(mm(v), 4) for v in (p.GetBoundingBox().GetLeft(), p.GetBoundingBox().GetTop(),
                                                    p.GetBoundingBox().GetRight(), p.GetBoundingBox().GetBottom())],
            })
        for g in fp.GraphicalItems():
            e = {"cls": g.GetClass(), "layer": b.GetLayerName(g.GetLayer())}
            if g.GetClass() == "PCB_SHAPE":
                e.update(shape=g.GetShape(), start=pt(g.GetStart()), end=pt(g.GetEnd()), width=round(mm(g.GetWidth()), 4))
                if g.GetShape() == pcbnew.SHAPE_T_POLY:
                    e["poly"] = [pt(g.GetPolyShape().CVertex(i)) for i in range(g.GetPolyShape().TotalVertices())]
                if g.GetShape() == pcbnew.SHAPE_T_ARC:
                    e["mid"] = pt(g.GetArcMid())
            elif g.GetClass() == "PCB_TEXT":
                e.update(text=g.GetText(), pos=pt(g.GetPosition()))
            d["graphics"].append(e)
        out["footprints"].append(d)
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            out["vias"].append({"pos": pt(t.GetPosition()), "net": t.GetNetname(), "dia": round(mm(t.GetWidth(pcbnew.F_Cu)), 4),
                                "drill": round(mm(t.GetDrillValue()), 4), "locked": t.IsLocked(),
                                "top": b.GetLayerName(t.TopLayer()), "bot": b.GetLayerName(t.BottomLayer()),
                                "tent_f": str(t.GetFrontTentingMode()), "tent_b": str(t.GetBackTentingMode())})
        else:
            e = {"cls": t.GetClass(), "start": pt(t.GetStart()), "end": pt(t.GetEnd()), "width": round(mm(t.GetWidth()), 4),
                 "layer": b.GetLayerName(t.GetLayer()), "net": t.GetNetname(), "locked": t.IsLocked()}
            if t.GetClass() == "PCB_ARC":
                e["mid"] = pt(t.GetMid())
            out["tracks"].append(e)
    for z in b.Zones():
        zd = {"name": z.GetZoneName(), "net": z.GetNetname(), "layers": layers_of(z, b), "priority": z.GetAssignedPriority(),
              "min_thickness": round(mm(z.GetMinThickness()), 4), "clearance": round(mm(z.GetLocalClearance() or 0), 4),
              "pad_conn": z.GetPadConnection(), "thermal_gap": round(mm(z.GetThermalReliefGap()), 4),
              "thermal_spoke": round(mm(z.GetThermalReliefSpokeWidth()), 4), "is_rule_area": z.GetIsRuleArea(),
              "island_mode": z.GetIslandRemovalMode(), "min_island_area": z.GetMinIslandArea() / 1e12,
              "outline": [[pt(z.Outline().COutline(i).CPoint(j)) for j in range(z.Outline().COutline(i).PointCount())]
                          for i in range(z.Outline().OutlineCount())], "filled": {}}
        if z.GetIsRuleArea():
            zd["keepout"] = dict(tracks=z.GetDoNotAllowTracks(), vias=z.GetDoNotAllowVias(), pads=z.GetDoNotAllowPads(),
                                 copper=z.GetDoNotAllowZoneFills() if hasattr(z, "GetDoNotAllowZoneFills") else z.GetDoNotAllowCopperPour(), footprints=z.GetDoNotAllowFootprints())
        for l in z.GetLayerSet().Seq():
            if not z.HasFilledPolysForLayer(l):
                continue
            ps = z.GetFilledPolysList(l)
            polys = []
            for i in range(ps.OutlineCount()):
                o = ps.COutline(i)
                outer = [pt(o.CPoint(j)) for j in range(o.PointCount())]
                holes = []
                for h in range(ps.HoleCount(i)):
                    ho = ps.CHole(i, h)
                    holes.append([pt(ho.CPoint(j)) for j in range(ho.PointCount())])
                polys.append({"outer": outer, "holes": holes})
            zd["filled"][b.GetLayerName(l)] = polys
        out["zones"].append(zd)
    for g in b.GetDrawings():
        e = {"cls": g.GetClass(), "layer": b.GetLayerName(g.GetLayer())}
        if g.GetClass() == "PCB_SHAPE":
            e.update(shape=g.GetShape(), start=pt(g.GetStart()), end=pt(g.GetEnd()), width=round(mm(g.GetWidth()), 4))
            if g.GetShape() == pcbnew.SHAPE_T_ARC:
                e["mid"] = pt(g.GetArcMid())
            if g.GetShape() == pcbnew.SHAPE_T_POLY:
                e["poly"] = [pt(g.GetPolyShape().CVertex(i)) for i in range(g.GetPolyShape().TotalVertices())]
        elif g.GetClass() == "PCB_TEXT":
            e.update(text=g.GetText(), pos=pt(g.GetPosition()), h=round(mm(g.GetTextHeight()), 3),
                     thick=round(mm(g.GetTextThickness()), 3))
        out["drawings"].append(e)
    ds = b.GetDesignSettings()
    out["settings"] = {"copper_layers": b.GetCopperLayerCount(), "thickness": mm(ds.GetBoardThickness()),
                       "min_clearance": mm(ds.m_MinClearance), "track_min": mm(ds.m_TrackMinWidth),
                       "via_min": mm(ds.m_ViasMinSize), "hole_min": mm(ds.m_MinThroughDrill),
                       "edge_clearance": mm(ds.m_CopperEdgeClearance), "hole_clearance": mm(ds.m_HoleClearance),
                       "hole_to_hole": mm(ds.m_HoleToHoleMin), "mask_expansion": mm(ds.m_SolderMaskExpansion),
                       "mask_min_width": mm(ds.m_SolderMaskMinWidth), "mask_to_copper": mm(ds.m_SolderMaskToCopperClearance),
                       "paste_margin": mm(ds.m_SolderPasteMargin), "paste_ratio": ds.m_SolderPasteMarginRatio}
    bb = b.GetBoardEdgesBoundingBox()
    out["edge_bbox"] = [mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())]
    json.dump(out, open(dst, "w"))
    print(src.split("/")[-1], {k: len(v) for k, v in out.items() if isinstance(v, list)}, out["edge_bbox"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
