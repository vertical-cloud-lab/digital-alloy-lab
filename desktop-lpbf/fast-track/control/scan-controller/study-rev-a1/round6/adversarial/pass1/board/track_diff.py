#!/usr/bin/env python3
"""Board pass (round 6): tracks and vias on one board only, and whether each lies in the two changed areas.

Areas: around U20 (x 92..112, y 36..62) and the gate route to U27 (x 78..93, y 56..88). Anything outside is listed.
Usage: /usr/bin/python3 track_diff.py ROUND4.kicad_pcb ROUND6.kicad_pcb
"""
import sys, pcbnew
MM = 1e-6
def items(p):
    b = pcbnew.LoadBoard(p); s = set()
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            q = t.GetPosition(); s.add(("via", round(q.x * MM, 4), round(q.y * MM, 4), round(t.GetWidth(pcbnew.F_Cu) * MM, 3), t.GetNetname()))
        else:
            a, e = t.GetStart(), t.GetEnd()
            ends = tuple(sorted([(round(a.x * MM, 4), round(a.y * MM, 4)), (round(e.x * MM, 4), round(e.y * MM, 4))]))
            s.add((b.GetLayerName(t.GetLayer()), ends, round(t.GetWidth() * MM, 3), t.GetNetname()))
    return s
A, B = items(sys.argv[1]), items(sys.argv[2])
def pts(i):
    return [(i[1], i[2])] if i[0] == "via" else list(i[1])
def inside(x, y):
    return (92 <= x <= 112 and 36 <= y <= 62) or (78 <= x <= 93 and 56 <= y <= 88)
for name, s in (("only round 4", A - B), ("only round 6", B - A)):
    out = [i for i in s if not all(inside(x, y) for x, y in pts(i))]
    print(name, len(s), "items;", len(out), "outside the two areas:", sorted(out, key=str)[:10])
