"""Paste openings on fitted parts, round 6 against round 4 (run with KiCad's /usr/bin/python3).

Every SMD pad of a part in the placement file should have paste, either on the pad itself or through
paste-only openings in the same footprint (castellated modules, exposed pads with windowpane paste).
No part outside the placement file should have any paste. Usage: paste.py <S>
"""
import csv, sys, pcbnew

S = sys.argv[1]
cpl = {r["Designator"] for r in csv.DictReader(open(S + "/round6/order/jlc/scan-controller-cpl.csv", encoding="utf-8-sig"))}
for rnd in ("round6", "round4"):
    b = pcbnew.LoadBoard(f"{S}/{rnd}/scan-controller.kicad_pcb")
    print("==", rnd)
    bare, stray = [], []
    for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
        ref = f.GetReference()
        pads = list(f.Pads())
        cu = [p for p in pads if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and p.IsOnLayer(pcbnew.F_Cu)]
        if not cu:
            continue
        own = [p for p in cu if p.IsOnLayer(pcbnew.F_Paste)]
        aper = [p for p in pads if p.IsOnLayer(pcbnew.F_Paste) and not p.IsOnLayer(pcbnew.F_Cu)]
        if rnd == "round6" and ref in cpl and len(own) < len(cu):
            bare.append((ref, len(cu) - len(own), len(aper)))
        if rnd == "round6" and ref not in cpl and (own or aper):
            stray.append(ref)
    if rnd == "round6":
        print("fitted parts with SMD pads lacking their own paste: (ref, pads without, paste-only openings)", bare)
        print("parts not in the placement file with any paste:", stray)
    fp = {f.GetReference(): f for f in b.GetFootprints()}
    for r in ("A1", "U1"):
        f = fp[r]
        n_cu_nopaste = sum(1 for p in f.Pads() if p.IsOnLayer(pcbnew.F_Cu) and not p.IsOnLayer(pcbnew.F_Paste))
        n_aper = sum(1 for p in f.Pads() if p.IsOnLayer(pcbnew.F_Paste) and not p.IsOnLayer(pcbnew.F_Cu))
        print(f"  {r} {f.GetFPIDAsString()}: copper pads without paste {n_cu_nopaste}, paste-only openings {n_aper}")
    if rnd == "round6":
        for r in ("U20", "C81", "C82", "R39", "R12"):
            print(f"  {r}: all pads pasted = {all(p.IsOnLayer(pcbnew.F_Paste) for p in fp[r].Pads())}")
