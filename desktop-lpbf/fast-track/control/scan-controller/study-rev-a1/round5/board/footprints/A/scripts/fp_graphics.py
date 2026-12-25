#!/usr/bin/env python3
"""Dump a footprint's graphics (per layer) and pads from the round-4 board, in board coordinates (mm, +y down).
Usage: fp_graphics.py REF [REF...]   (reads the board read-only)"""
import sys, pcbnew
BOARD = "/home/runner/work/digital-alloy-lab/digital-alloy-lab/desktop-lpbf/fast-track/control/scan-controller/study-rev-a1/round4/scan-controller.kicad_pcb"
b = pcbnew.LoadBoard(BOARD)
mm = pcbnew.ToMM
for ref in sys.argv[1:]:
    fp = b.FindFootprintByReference(ref)
    if fp is None:
        print(ref, "not found"); continue
    p = fp.GetPosition()
    print(f"===== {ref} {fp.GetFPIDAsString()} at ({mm(p.x):.3f},{mm(p.y):.3f}) rot {fp.GetOrientationDegrees()} layer {fp.GetLayerName()}")
    bb = {}
    for g in fp.GraphicalItems():
        lay = g.GetLayerName()
        cls = g.GetClass()
        if cls == "PCB_SHAPE":
            sh = g.ShowShape()
            if sh in ("Line", "Segment"):
                s, e = g.GetStart(), g.GetEnd()
                desc = f"line ({mm(s.x):.3f},{mm(s.y):.3f})-({mm(e.x):.3f},{mm(e.y):.3f})"
            elif sh == "Rect":
                s, e = g.GetStart(), g.GetEnd()
                desc = f"rect ({mm(s.x):.3f},{mm(s.y):.3f})-({mm(e.x):.3f},{mm(e.y):.3f})"
            elif sh == "Circle":
                c = g.GetCenter(); desc = f"circle c=({mm(c.x):.3f},{mm(c.y):.3f}) r={mm(g.GetRadius()):.3f}"
            elif sh == "Arc":
                s, e, c = g.GetStart(), g.GetEnd(), g.GetCenter()
                desc = f"arc ({mm(s.x):.3f},{mm(s.y):.3f})-({mm(e.x):.3f},{mm(e.y):.3f}) c=({mm(c.x):.3f},{mm(c.y):.3f})"
            elif sh == "Polygon":
                pts = []
                ps = g.GetPolyShape()
                for i in range(ps.OutlineCount()):
                    o = ps.Outline(i)
                    for j in range(o.PointCount()):
                        q = o.CPoint(j); pts.append(f"({mm(q.x):.3f},{mm(q.y):.3f})")
                desc = "poly " + " ".join(pts)
            else:
                desc = sh
            bx = g.GetBoundingBox()
            l = bb.setdefault(lay, [1e9, 1e9, -1e9, -1e9])
            l[0] = min(l[0], mm(bx.GetLeft())); l[1] = min(l[1], mm(bx.GetTop())); l[2] = max(l[2], mm(bx.GetRight())); l[3] = max(l[3], mm(bx.GetBottom()))
            print(f"  {lay:10} {desc}")
        else:
            try:
                print(f"  {lay:10} text '{g.GetText()}' at ({mm(g.GetPosition().x):.3f},{mm(g.GetPosition().y):.3f})")
            except Exception:
                pass
    for lay, l in bb.items():
        print(f"  bbox {lay}: x {l[0]:.3f}..{l[2]:.3f}  y {l[1]:.3f}..{l[3]:.3f}  (incl. line width)")
    for pad in fp.Pads():
        q = pad.GetPosition(); sz = pad.GetSize()
        lays = [b.GetLayerName(l) for l in pad.GetLayerSet().Seq() if not b.GetLayerName(l).startswith("In")]
        print(f"  pad {pad.GetNumber():>4} at ({mm(q.x):.3f},{mm(q.y):.3f}) size {mm(sz.x):.2f}x{mm(sz.y):.2f} drill {mm(pad.GetDrillSize().x):.2f} net '{pad.GetNetname()}' layers {','.join(lays)}")
