"""Dump the round 2 board to JSON for the checks (read-only)."""
import sys, json, collections
import pcbnew
mm = pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1])
ds = b.GetDesignSettings()
out = {"settings": dict(min_clearance=mm(ds.m_MinClearance), min_track=mm(ds.m_TrackMinWidth), min_via=mm(ds.m_ViasMinSize),
        min_hole=mm(ds.m_MinThroughDrill), min_annular=mm(ds.m_ViasMinAnnularWidth), hole_clear=mm(ds.m_HoleClearance),
        hole_to_hole=mm(ds.m_HoleToHoleMin), edge_clear=mm(ds.m_CopperEdgeClearance), thickness=mm(ds.GetBoardThickness()),
        copper_layers=b.GetCopperLayerCount())}
L = lambda lid: b.GetLayerName(lid)
tracks, vias = [], []
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        vias.append(dict(x=mm(t.GetPosition().x), y=mm(t.GetPosition().y), d=mm(t.GetWidth(pcbnew.F_Cu)), drill=mm(t.GetDrillValue()), net=t.GetNetname(),
                         locked=t.IsLocked(), top=L(t.TopLayer()), bot=L(t.BottomLayer())))
    else:
        tracks.append(dict(x1=mm(t.GetStart().x), y1=mm(t.GetStart().y), x2=mm(t.GetEnd().x), y2=mm(t.GetEnd().y), w=mm(t.GetWidth()),
                           layer=L(t.GetLayer()), net=t.GetNetname(), cls=t.GetClass()))
out["tracks"], out["vias"] = tracks, vias
fps = []
for f in b.GetFootprints():
    pads = []
    for p in f.Pads():
        ls = p.GetLayerSet()
        pads.append(dict(num=p.GetNumber(), net=p.GetNetname(), x=mm(p.GetPosition().x), y=mm(p.GetPosition().y), sx=mm(p.GetSize(pcbnew.F_Cu).x), sy=mm(p.GetSize(pcbnew.F_Cu).y),
                         rot=p.GetOrientationDegrees(), shape=p.ShowPadShape(pcbnew.F_Cu), attr=p.ShowPadAttr(), drill=[mm(p.GetDrillSize().x), mm(p.GetDrillSize().y)],
                         layers=[L(l) for l in ls.Seq() if l in (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.F_Paste, pcbnew.F_Mask, pcbnew.B_Mask)],
                         zc=p.GetLocalZoneConnection() if hasattr(p, "GetLocalZoneConnection") else None))
    bb = f.GetBoundingBox(False, False) if True else None
    cy = f.GetCourtyard(pcbnew.F_CrtYd)
    cbb = cy.BBox() if cy.OutlineCount() else None
    fps.append(dict(ref=f.GetReference(), value=f.GetValue(), fpid=f.GetFPIDAsString(), x=mm(f.GetPosition().x), y=mm(f.GetPosition().y), rot=f.GetOrientationDegrees(),
                    side=L(f.GetLayer()), dnp=f.IsDNP(), no_bom=bool(f.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_BOM), no_pos=bool(f.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_POS_FILES),
                    attrs=f.GetAttributes(), pads=pads,
                    court=[mm(cbb.GetLeft()), mm(cbb.GetTop()), mm(cbb.GetRight()), mm(cbb.GetBottom())] if cbb else None))
out["footprints"] = fps
zones = []
for z in b.Zones():
    zl = [L(l) for l in z.GetLayerSet().Seq()]
    bb = z.GetBoundingBox()
    zones.append(dict(net=z.GetNetname(), layers=zl, name=z.GetZoneName(), keepout=z.GetIsRuleArea(), prio=z.GetAssignedPriority(), filled=z.IsFilled(),
                      min_w=mm(z.GetMinThickness()), clearance=mm(z.GetLocalClearance()) if z.GetLocalClearance() is not None else None,
                      pad_conn=z.GetPadConnection(), thermal_gap=mm(z.GetThermalReliefGap()), thermal_spoke=mm(z.GetThermalReliefSpokeWidth()),
                      island=z.GetIslandRemovalMode(), bbox=[mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())],
                      area={l: (z.GetFilledPolysList(pcbnew.__dict__[l.replace('.', '_')]).Area() / 1e12) for l in zl} if not z.GetIsRuleArea() else {}))
out["zones"] = zones
dr = []
for g in b.GetDrawings():
    d = dict(cls=g.GetClass(), layer=L(g.GetLayer()))
    if g.GetClass() == "PCB_TEXT":
        d.update(text=g.GetText(), x=mm(g.GetPosition().x), y=mm(g.GetPosition().y), h=mm(g.GetTextHeight()), w=mm(g.GetTextWidth()), th=mm(g.GetTextThickness()))
    elif g.GetClass() == "PCB_SHAPE":
        d.update(shape=g.ShowShape(), x1=mm(g.GetStart().x), y1=mm(g.GetStart().y), x2=mm(g.GetEnd().x), y2=mm(g.GetEnd().y), w=mm(g.GetWidth()))
    dr.append(d)
out["drawings"] = dr
json.dump(out, open(sys.argv[2], "w"))
print(out["settings"]); print(len(tracks), "tracks", len(vias), "vias", len(fps), "footprints", len(zones), "zones", len(dr), "drawings")
print("via sizes", collections.Counter((v["d"], v["drill"]) for v in vias)); print("track widths", sorted(collections.Counter(t["w"] for t in tracks).items()))
print("track layers", collections.Counter(t["layer"] for t in tracks)); print("zones", [(z["net"], z["layers"], z["keepout"], z["pad_conn"]) for z in zones])
