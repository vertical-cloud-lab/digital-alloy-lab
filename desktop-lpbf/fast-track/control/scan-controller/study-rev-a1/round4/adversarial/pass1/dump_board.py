#!/usr/bin/python3
"""Dump a KiCad board to canonical JSON for diffing. Usage: dump_board.py board.kicad_pcb out.json"""
import json
import sys

import pcbnew

MM = 1e6


def mm(v):
    return round(v / MM, 4)


def pt(p):
    return [mm(p.x), mm(p.y)]


def main(path, out):
    b = pcbnew.LoadBoard(path)
    d = {"footprints": {}, "tracks": [], "vias": [], "zones": [], "rule_areas": [], "edge": [], "drawings": [],
         "nets": {}}
    for n, ni in b.GetNetsByName().items():
        d["nets"][str(n)] = 0
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        pads = []
        for p in fp.Pads():
            ds = p.GetDrillSize()
            pads.append({
                "num": p.GetNumber(), "net": p.GetNetname(), "pos": pt(p.GetPosition()),
                "size": [mm(p.GetSize(pcbnew.F_Cu).x), mm(p.GetSize(pcbnew.F_Cu).y)] if hasattr(p, "GetSize") else None,
                "drill": [mm(ds.x), mm(ds.y)], "attr": int(p.GetAttribute()), "shape": int(p.GetShape(pcbnew.F_Cu)),
                "layers": sorted(b.GetLayerName(l) for l in p.GetLayerSet().Seq()),
                "orient": round(p.GetOrientationDegrees(), 2),
            })
        d["footprints"][ref] = {
            "value": fp.GetValue(), "fpid": fp.GetFPIDAsString(), "pos": pt(fp.GetPosition()),
            "rot": round(fp.GetOrientationDegrees(), 2), "layer": b.GetLayerName(fp.GetLayer()),
            "dnp": bool(fp.IsDNP()), "exclude_bom": bool(fp.IsExcludedFromBOM()),
            "exclude_pos": bool(fp.IsExcludedFromPosFiles()), "attrs": int(fp.GetAttributes()),
            "pads": sorted(pads, key=lambda p: (p["num"], p["pos"])),
            "fields": {f.GetName(): f.GetText() for f in fp.GetFields()},
        }
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            d["vias"].append({"pos": pt(t.GetPosition()), "net": t.GetNetname(), "drill": mm(t.GetDrillValue()),
                              "dia": mm(t.GetWidth(pcbnew.F_Cu)), "type": int(t.GetViaType()),
                              "layers": [b.GetLayerName(t.TopLayer()), b.GetLayerName(t.BottomLayer())]})
        else:
            a, e = pt(t.GetStart()), pt(t.GetEnd())
            if a > e:
                a, e = e, a
            d["tracks"].append({"a": a, "b": e, "w": mm(t.GetWidth()), "layer": b.GetLayerName(t.GetLayer()),
                                "net": t.GetNetname(), "arc": t.Type() == pcbnew.PCB_ARC_T})
    for z in b.Zones():
        o = z.Outline()
        polys = []
        for i in range(o.OutlineCount()):
            ol = o.Outline(i)
            polys.append([pt(ol.CPoint(j)) for j in range(ol.PointCount())])
            for h in range(o.HoleCount(i)):
                hl = o.Hole(i, h)
                polys.append(["hole"] + [pt(hl.CPoint(j)) for j in range(hl.PointCount())])
        rec = {"name": z.GetZoneName(), "net": z.GetNetname(),
               "layers": sorted(b.GetLayerName(l) for l in z.GetLayerSet().Seq()), "outline": polys,
               "prio": z.GetAssignedPriority(), "clear": (lambda c: mm(c) if isinstance(c,int) else (mm(c.value()) if c.has_value() else None))(z.GetLocalClearance()),
               "minw": mm(z.GetMinThickness()), "connect": int(z.GetPadConnection()),
               "thermal_gap": mm(z.GetThermalReliefGap()), "thermal_w": mm(z.GetThermalReliefSpokeWidth()),
               "island": int(z.GetIslandRemovalMode())}
        if z.GetIsRuleArea():
            rec.update({"no_tracks": z.GetDoNotAllowTracks(), "no_vias": z.GetDoNotAllowVias(),
                        "no_pads": z.GetDoNotAllowPads(), "no_copper": (z.GetDoNotAllowZoneFills() if hasattr(z,"GetDoNotAllowZoneFills") else z.GetDoNotAllowCopperPour()),
                        "no_fp": z.GetDoNotAllowFootprints()})
            d["rule_areas"].append(rec)
        else:
            d["zones"].append(rec)
    for g in b.GetDrawings():
        lay = b.GetLayerName(g.GetLayer())
        rec = {"layer": lay, "cls": g.GetClass()}
        if g.GetClass() == "PCB_SHAPE":
            rec.update({"shape": int(g.GetShape()), "a": pt(g.GetStart()), "b": pt(g.GetEnd()), "w": mm(g.GetWidth())})
            if g.GetShape() == pcbnew.SHAPE_T_ARC:
                rec["c"] = pt(g.GetCenter())
        elif g.GetClass() in ("PCB_TEXT",):
            rec.update({"text": g.GetText(), "pos": pt(g.GetPosition()), "h": mm(g.GetTextHeight()),
                        "wd": mm(g.GetTextWidth()), "th": mm(g.GetTextThickness()),
                        "ang": round(g.GetTextAngleDegrees(), 1), "mirror": bool(g.IsMirrored()),
                        "hj": int(g.GetHorizJustify()), "vj": int(g.GetVertJustify())})
        (d["edge"] if lay == "Edge.Cuts" else d["drawings"]).append(rec)
    ds = b.GetDesignSettings()
    d["settings"] = {"copper_layers": b.GetCopperLayerCount(), "thickness": mm(ds.GetBoardThickness()),
                     "min_clear": mm(ds.m_MinClearance), "min_track": mm(ds.m_TrackMinWidth),
                     "min_via": mm(ds.m_ViasMinSize), "min_hole": mm(ds.m_MinThroughDrill),
                     "edge_clear": mm(ds.m_CopperEdgeClearance), "hole_clear": mm(ds.m_HoleClearance),
                     "hole2hole": mm(ds.m_HoleToHoleMin), "silk_clear": mm(ds.m_SilkClearance),
                     "mask_exp": mm(ds.m_SolderMaskExpansion), "mask_min": mm(ds.m_SolderMaskMinWidth)}
    json.dump(d, open(out, "w"), indent=0, sort_keys=True)
    print(path, "footprints", len(d["footprints"]), "tracks", len(d["tracks"]), "vias", len(d["vias"]), "zones",
          len(d["zones"]), "rule areas", len(d["rule_areas"]), "edge", len(d["edge"]), "drawings", len(d["drawings"]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
