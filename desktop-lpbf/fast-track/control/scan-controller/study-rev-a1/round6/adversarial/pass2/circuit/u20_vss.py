"""Pass 2 (circuit): how U20's pads 5 and 6 (GND_L) and 2 and 3 (+3V3) reach their nets on the round 6 board.
/usr/bin/python3 u20_vss.py ../../../scan-controller.kicad_pcb    (measured on the board file)"""
import sys
import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
u20 = b.FindFootprintByReference("U20")
pads = {p.GetNumber(): p for p in u20.Pads()}
mm = lambda v: v / 1e6
for n in ("2", "3", "5", "6", "7", "8"):
    p = pads[n]
    print(f"pad {n} {p.GetNetname()} at ({mm(p.GetPosition().x):.2f}, {mm(p.GetPosition().y):.2f}) layers F.Cu")
    # tracks with an end on this pad
    for t in b.GetTracks():
        if t.GetNetname() != p.GetNetname():
            continue
        if t.Type() == pcbnew.PCB_VIA_T:
            if p.HitTest(t.GetPosition()) or (t.GetPosition() - p.GetPosition()).EuclideanNorm() < 2.5e6:
                print(f"   via at ({mm(t.GetPosition().x):.2f}, {mm(t.GetPosition().y):.2f}) dist {mm((t.GetPosition()-p.GetPosition()).EuclideanNorm()):.2f} mm")
            continue
        for e in (t.GetStart(), t.GetEnd()):
            if p.HitTest(e):
                print(f"   track {b.GetLayerName(t.GetLayer())} w {mm(t.GetWidth()):.2f} from ({mm(t.GetStart().x):.2f},{mm(t.GetStart().y):.2f}) to ({mm(t.GetEnd().x):.2f},{mm(t.GetEnd().y):.2f})")
    for z in b.Zones():
        if z.GetNetname() == p.GetNetname() and z.IsOnLayer(pcbnew.F_Cu):
            hit = z.HitTestFilledArea(pcbnew.F_Cu, p.GetPosition())
            print(f"   zone {z.GetNetname()} on F.Cu covers the pad center: {hit}; pad connection {z.GetPadConnection()}")
