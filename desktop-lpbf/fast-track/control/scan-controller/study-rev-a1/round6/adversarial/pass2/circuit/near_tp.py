"""Pass 2 (circuit): copper of other nets near the pads the bench gate solders to or probes (TP40, TP41, TP18, TP45,
R33 pad 2, R32 pad 2, R39 pad 1, C81 pad 1, Pico pads 37-39). Measured on the board file.
/usr/bin/python3 near_tp.py ../../../scan-controller.kicad_pcb"""
import sys
import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
mm = lambda v: v / 1e6
targets = [("TP40", "1"), ("TP41", "1"), ("TP18", "1"), ("TP45", "1"), ("TP44", "1"), ("TP43", "1"), ("R33", "2"),
           ("R32", "2"), ("R39", "1"), ("C81", "1"), ("A1", "37"), ("A1", "38"), ("A1", "39")]
for ref, num in targets:
    fp = b.FindFootprintByReference(ref)
    pad = [p for p in fp.Pads() if p.GetNumber() == num][0]
    net = pad.GetNetname()
    sh = pad.GetEffectivePolygon(pcbnew.F_Cu, pcbnew.ERROR_INSIDE)
    found = []
    for t in b.GetTracks():
        if t.GetNetname() == net or not t.IsOnLayer(pcbnew.F_Cu):
            continue
        d = mm(pad.GetEffectiveShape(pcbnew.F_Cu).GetClearance(t.GetEffectiveShape(pcbnew.F_Cu))) if hasattr(pad.GetEffectiveShape(pcbnew.F_Cu), 'GetClearance') else None
        if d is not None and d < 0.5:
            kind = "via" if t.Type() == pcbnew.PCB_VIA_T else "track"
            found.append((d, kind, t.GetNetname()))
    for f2 in b.GetFootprints():
        for p in f2.Pads():
            if p.GetNetname() == net or not p.IsOnLayer(pcbnew.F_Cu) or p is pad:
                continue
            d = mm(pad.GetEffectiveShape(pcbnew.F_Cu).GetClearance(p.GetEffectiveShape(pcbnew.F_Cu)))
            if d < 0.5:
                found.append((d, f"pad {f2.GetReference()}.{p.GetNumber()}", p.GetNetname()))
    found.sort()
    print(f"{ref}.{num} ({net}):", "; ".join(f"{k} {n} {d:.2f} mm" for d, k, n in found[:6]) or "nothing of another net within 0.5 mm on F.Cu")
