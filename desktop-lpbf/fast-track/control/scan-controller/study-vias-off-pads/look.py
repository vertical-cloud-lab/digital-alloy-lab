"""Dump the copper in a window of a board as JSON, for plotting. <KiCad python> look.py board x0 y0 x1 y1 out.json"""
import json, sys, pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); x0,y0,x1,y1=map(float,sys.argv[2:6]); m=pcbnew.ToMM; o=dict(t=[],v=[],p=[],k=[])
inn=lambda bb: m(bb.GetRight())>x0 and m(bb.GetLeft())<x1 and m(bb.GetBottom())>y0 and m(bb.GetTop())<y1
for t in b.GetTracks():
    if not inn(t.GetBoundingBox()): continue
    if t.GetClass()=='PCB_VIA': o['v'].append([m(t.GetPosition().x),m(t.GetPosition().y),m(t.GetWidth(pcbnew.F_Cu)),m(t.GetDrillValue()),t.GetNetname()])
    else: o['t'].append([m(t.GetStart().x),m(t.GetStart().y),m(t.GetEnd().x),m(t.GetEnd().y),m(t.GetWidth()),b.GetLayerName(t.GetLayer()),t.GetNetname()])
for p in b.GetPads():
    if not inn(p.GetBoundingBox()): continue
    s=pcbnew.SHAPE_POLY_SET(); L=pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.F_Paste
    if not p.IsOnLayer(L): continue
    p.TransformShapeToPolygon(s,L,0,pcbnew.FromMM(0.01),pcbnew.ERROR_INSIDE)
    c=s.Outline(0); o['p'].append([[[m(c.CPoint(i).x),m(c.CPoint(i).y)] for i in range(c.PointCount())],p.GetParentFootprint().GetReference()+'.'+p.GetNumber(),p.GetNetname(),L==pcbnew.F_Cu])
json.dump(o,open(sys.argv[6],'w'))
