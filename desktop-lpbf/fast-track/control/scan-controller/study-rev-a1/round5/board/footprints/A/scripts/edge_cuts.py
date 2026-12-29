#!/usr/bin/env python3
"""Print the round-4 board's Edge.Cuts items and named keep-out zones (read-only)."""
import pcbnew
BOARD = "/home/runner/work/digital-alloy-lab/digital-alloy-lab/desktop-lpbf/fast-track/control/scan-controller/study-rev-a1/round4/scan-controller.kicad_pcb"
b = pcbnew.LoadBoard(BOARD); mm = pcbnew.ToMM
for d in b.GetDrawings():
    if d.GetLayerName() == "Edge.Cuts":
        sh = d.ShowShape() if hasattr(d, "ShowShape") else d.GetClass()
        if sh == "Circle":
            c = d.GetCenter(); print(f"Edge.Cuts circle c=({mm(c.x):.3f},{mm(c.y):.3f}) r={mm(d.GetRadius()):.3f}")
        elif sh == "Arc":
            s, e, c = d.GetStart(), d.GetEnd(), d.GetCenter(); print(f"Edge.Cuts arc ({mm(s.x):.3f},{mm(s.y):.3f})-({mm(e.x):.3f},{mm(e.y):.3f}) c=({mm(c.x):.3f},{mm(c.y):.3f})")
        else:
            s, e = d.GetStart(), d.GetEnd(); print(f"Edge.Cuts {sh} ({mm(s.x):.3f},{mm(s.y):.3f})-({mm(e.x):.3f},{mm(e.y):.3f})")
for z in b.Zones():
    if z.GetIsRuleArea():
        bb = z.GetBoundingBox()
        print(f"keepout '{z.GetZoneName()}' layers {[b.GetLayerName(l) for l in z.GetLayerSet().Seq()][:4]} bbox x {mm(bb.GetLeft()):.2f}..{mm(bb.GetRight()):.2f} y {mm(bb.GetTop()):.2f}..{mm(bb.GetBottom()):.2f}")
for f in b.GetFootprints():
    r = f.GetReference()
    if r.startswith(("MH", "H", "FID", "TP")) and not r.startswith("TP"):
        p = f.GetPosition(); print(r, f.GetFPIDAsString(), f"({mm(p.x):.2f},{mm(p.y):.2f})")
