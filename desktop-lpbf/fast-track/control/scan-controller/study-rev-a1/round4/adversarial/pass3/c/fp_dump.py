import pcbnew, json, sys
b = pcbnew.LoadBoard(sys.argv[1])
out = []
for fp in b.GetFootprints():
    d = {}
    d['ref'] = fp.GetReference()
    d['value'] = fp.GetValue()
    d['fpid'] = str(fp.GetFPID().GetLibItemName())
    d['lib'] = str(fp.GetFPID().GetLibNickname())
    d['layer'] = fp.GetLayerName()
    pos = fp.GetPosition()
    d['x'] = pcbnew.ToMM(pos.x); d['y'] = pcbnew.ToMM(pos.y)
    d['rot'] = fp.GetOrientationDegrees()
    d['attr'] = fp.GetAttributes()
    d['dnp'] = fp.IsDNP()
    d['excl_bom'] = fp.IsExcludedFromBOM()
    d['excl_pos'] = fp.IsExcludedFromPosFiles()
    d['board_only'] = fp.IsBoardOnly()
    d['smd'] = bool(fp.GetAttributes() & pcbnew.FP_SMD)
    d['tht'] = bool(fp.GetAttributes() & pcbnew.FP_THROUGH_HOLE)
    fields = {}
    for f in fp.GetFields():
        fields[f.GetName()] = f.GetText()
    d['fields'] = fields
    pads = []
    for p in fp.Pads():
        ls = p.GetLayerSet()
        pads.append(dict(num=p.GetNumber(), attr=p.GetAttribute(), fpaste=ls.Contains(pcbnew.F_Paste), bpaste=ls.Contains(pcbnew.B_Paste),
                         fcu=ls.Contains(pcbnew.F_Cu), bcu=ls.Contains(pcbnew.B_Cu), fmask=ls.Contains(pcbnew.F_Mask), bmask=ls.Contains(pcbnew.B_Mask),
                         x=pcbnew.ToMM(p.GetPosition().x), y=pcbnew.ToMM(p.GetPosition().y),
                         sx=pcbnew.ToMM(p.GetSize().x), sy=pcbnew.ToMM(p.GetSize().y), shape=p.GetShape(), net=p.GetNetname(),
                         pm=pcbnew.ToMM(p.GetLocalSolderPasteMargin() or 0) if hasattr(p,'GetLocalSolderPasteMargin') else None,
                         drill=pcbnew.ToMM(p.GetDrillSize().x)))
    d['pads'] = pads
    out.append(d)
json.dump(out, open(sys.argv[2],'w'), indent=1, default=str)
print(len(out))
