#!/usr/bin/python3
import sys, math, json
import pcbnew
MM = 1e6
b = pcbnew.LoadBoard(sys.argv[1])
cu = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
def bbox_fab(fp):
    xs=[];ys=[]
    for g in fp.GraphicalItems():
        if g.GetLayer() in (pcbnew.F_Fab, pcbnew.F_CrtYd) and g.GetClass()=="PCB_SHAPE":
            bb=g.GetBoundingBox()
            (xs if True else None).append((b.GetLayerName(g.GetLayer()), bb.GetLeft()/MM, bb.GetTop()/MM, bb.GetRight()/MM, bb.GetBottom()/MM))
    out={}
    for l,x0,y0,x1,y1 in xs:
        o=out.setdefault(l,[1e9,1e9,-1e9,-1e9]); o[0]=min(o[0],x0);o[1]=min(o[1],y0);o[2]=max(o[2],x1);o[3]=max(o[3],y1)
    return {k:[round(v,3) for v in o] for k,o in out.items()}
for r in ("J4","J1","J3","U45","C80","R45","D45","D55"):
    fp=b.FindFootprintByReference(r)
    if fp: print(r, fp.GetValue(), "at", (fp.GetPosition().x/MM, fp.GetPosition().y/MM), "rot", fp.GetOrientationDegrees(), bbox_fab(fp), [(p.GetNumber(), p.GetNetname(), round(p.GetPosition().x/MM,3), round(p.GetPosition().y/MM,3), round(p.GetSize(pcbnew.F_Cu).x/MM,2), round(p.GetSize(pcbnew.F_Cu).y/MM,2)) for p in fp.Pads()])
# domain of each net by ground association: classify copper items by net name sets
field = {"0V_F"} | {f"FIN{i}" for i in range(1,6)} | {f"FA{i}" for i in range(1,6)} | {f"FL{i}" for i in range(1,6)}
def items(lay):
    out=[]
    for t in b.GetTracks():
        if t.Type()==pcbnew.PCB_VIA_T:
            if t.IsOnLayer(lay): out.append((t.GetNetname(), "via", t.GetEffectiveShape(lay), (t.GetPosition().x/MM,t.GetPosition().y/MM)))
        elif t.GetLayer()==lay:
            out.append((t.GetNetname(), "track", t.GetEffectiveShape(lay), (t.GetStart().x/MM,t.GetStart().y/MM,t.GetEnd().x/MM,t.GetEnd().y/MM)))
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.IsOnLayer(lay): out.append((p.GetNetname(), f"pad {fp.GetReference()}.{p.GetNumber()}", p.GetEffectiveShape(lay), (p.GetPosition().x/MM,p.GetPosition().y/MM)))
    return out
zonefills={}
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for lay in cu:
        if z.IsOnLayer(lay): zonefills.setdefault(lay,[]).append((z.GetNetname(), z.GetFilledPolysList(lay)))
print("--- smallest gaps between FIELD copper and non-FIELD copper, x > 130, per layer (tracks, vias, pads, pours)")
for lay in cu:
    its=items(lay)
    F=[i for i in its if i[0] in field and i[3][0]>130]
    O=[i for i in its if i[0] not in field and not i[0].startswith("unconnected") and i[3][0]>135]
    best=[]
    for f in F:
        for o in O:
            d=f[2].GetClearance(o[2])/MM
            best.append((round(d,3), f[0], f[1], tuple(round(v,2) for v in f[3]), o[0], o[1], tuple(round(v,2) for v in o[3])))
    best.sort()
    print(b.GetLayerName(lay), best[:3])
    # zone fills: FIELD items to non-field zone fills and non-field items to FIELD fill
    zb=[]
    for net, poly in zonefills.get(lay,[]):
        for i in its:
            if (net in field) == (i[0] in field): continue
            if i[0].startswith("unconnected"): continue
            if not (128 < i[3][0] < 150 and i[3][1] > 50): continue
            bb=i[2].BBox(); c=bb.Centre()
            # distance from item shape to poly outline
            dmin=None
            for k in range(poly.OutlineCount()):
                ol=poly.Outline(k)
                d=ol.Distance(c, True) if hasattr(ol,'Distance') else None
            # use SHAPE collide helper
            d = poly.Distance(c) if hasattr(poly, 'Distance') else None
            zb.append((round((d or 0)/MM - max(bb.GetWidth(), bb.GetHeight())/2/MM,3), net, i[0], i[1], tuple(round(v,2) for v in i[3])))
    zb.sort()
    print("   to pours (approx, center distance minus half extent):", zb[:3])
print("--- BTN_RC: tracks, length per layer, vias")
tot={}
for t in b.GetTracks():
    if t.GetNetname()=="BTN_RC":
        if t.Type()==pcbnew.PCB_VIA_T: print("  via", t.GetPosition().x/MM, t.GetPosition().y/MM)
        else:
            tot[b.GetLayerName(t.GetLayer())]=tot.get(b.GetLayerName(t.GetLayer()),0)+t.GetLength()/MM
print("  length by layer", {k:round(v,1) for k,v in tot.items()})
for r in ("C64","R63","U53","SW2","U56","U45"):
    fp=b.FindFootprintByReference(r)
    print("  ", r, [(p.GetNumber(), p.GetNetname(), round(p.GetPosition().x/MM,2), round(p.GetPosition().y/MM,2)) for p in fp.Pads() if p.GetNetname() in ("BTN_RC","BTN","GND")][:6])
print("--- copper running beside BTN_RC's long B.Cu track (y 41.4, x 90..144.9) and the x 145.6 run: other-net tracks within 0.6 mm edge to edge, parallel length")
segs=[t for t in b.GetTracks() if t.Type()!=pcbnew.PCB_VIA_T and t.GetNetname()=="BTN_RC"]
near={}
for s in segs:
    lay=s.GetLayer()
    for t in b.GetTracks():
        if t.GetNetname()=="BTN_RC": continue
        if t.Type()==pcbnew.PCB_VIA_T:
            continue
        if t.GetLayer()!=lay: continue
        d=s.GetEffectiveShape(lay).GetClearance(t.GetEffectiveShape(lay))/MM
        if d<0.6:
            # parallel overlap length estimate: projection of t on s direction
            sx,sy=s.GetEnd().x-s.GetStart().x, s.GetEnd().y-s.GetStart().y; L=math.hypot(sx,sy) or 1
            a=((t.GetStart().x-s.GetStart().x)*sx+(t.GetStart().y-s.GetStart().y)*sy)/L; c=((t.GetEnd().x-s.GetStart().x)*sx+(t.GetEnd().y-s.GetStart().y)*sy)/L
            lo,hi=max(0,min(a,c)),min(L,max(a,c)); ov=max(0,hi-lo)/MM
            k=(b.GetLayerName(lay), t.GetNetname())
            e=near.setdefault(k,[9,0.0]); e[0]=min(e[0],round(d,3)); e[1]+=ov
for k,v in sorted(near.items(), key=lambda kv:-kv[1][1])[:14]:
    print("  ", k, "min gap", v[0], "mm, parallel", round(v[1],1), "mm")
