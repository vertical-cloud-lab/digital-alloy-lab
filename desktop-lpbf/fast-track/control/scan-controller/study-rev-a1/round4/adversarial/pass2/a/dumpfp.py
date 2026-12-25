import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
refs = sys.argv[2].split(',')
for fp in b.GetFootprints():
    r = fp.GetReference()
    if r not in refs: continue
    pos = fp.GetPosition()
    print("==", r, fp.GetValue(), fp.GetFPIDAsString(), "pos", pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y), "rot", fp.GetOrientationDegrees(), "layer", fp.GetLayerName(),
          "attrs", fp.GetAttributes(), "dnp", fp.IsDNP(), "exclBOM", fp.IsExcludedFromBOM(), "exclPos", fp.IsExcludedFromPosFiles())
    for f in fp.GetFields():
        if f.GetName() not in ('Reference','Value','Footprint','Datasheet','Description'):
            print("   field", f.GetName(), "=", f.GetText())
    for p in fp.Pads():
        c = p.GetPosition(); s = p.GetSize()
        print("   pad", p.GetNumber(), "net", p.GetNetname(), "at", round(pcbnew.ToMM(c.x),4), round(pcbnew.ToMM(c.y),4), "size", round(pcbnew.ToMM(s.x),4), round(pcbnew.ToMM(s.y),4), "shape", p.GetShape(), "rot", p.GetOrientationDegrees(), "attr", p.GetAttribute())
    # courtyard
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    if cy.OutlineCount():
        bb = cy.BBox()
        print("   F.CrtYd bbox", pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()))
