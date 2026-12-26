"""Pass 2 (circuit): pad positions and nets of the parts the bench gate probes, from the round 6 board file.
Run with KiCad's Python: /usr/bin/python3 pads.py ../../../scan-controller.kicad_pcb
Measured on the board file, not on a board."""
import sys
import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
want = {"U20", "R12", "R39", "R31", "R33", "R32", "C81", "C82", "U27", "U21", "Q1", "TP18", "TP40", "TP41", "TP43",
        "TP44", "TP45", "TP15", "TP16", "TP19", "TP3", "TP2", "A1", "R34", "R35", "D9", "R36", "J3"}
for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    ref = fp.GetReference()
    if ref not in want:
        continue
    side = "B" if fp.IsFlipped() else "F"
    pos = fp.GetPosition()
    print(f"{ref:5s} {fp.GetValue():22s} side {side} at ({pos.x/1e6:.2f}, {pos.y/1e6:.2f}) rot {fp.GetOrientationDegrees():.0f}")
    for p in fp.Pads():
        n = p.GetNumber()
        if ref == "A1" and n not in ("36", "37", "38", "39", "40", "30", "11", "19"):
            continue
        c = p.GetPosition()
        s = p.GetSize()
        print(f"      pad {n:>3s} {p.GetNetname():16s} ({c.x/1e6:7.2f}, {c.y/1e6:7.2f}) size {s.x/1e6:.2f} x {s.y/1e6:.2f}")
