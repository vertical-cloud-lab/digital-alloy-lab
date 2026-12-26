#!/usr/bin/python3
"""Adversarial pass 2 (board): the round 6 board against its BOM, placement file and design.py, and the counts the
order form and ROUNDS.md quote. Run with /usr/bin/python3 (pcbnew) from anywhere:

    /usr/bin/python3 board_vs_order.py > results/board_vs_order.txt

Reads only; writes nothing but stdout.
"""
import csv
import importlib.util
import math
import sys
from collections import Counter
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
R6 = HERE.parents[2]           # round6/
R4 = R6.parent / "round4"


def load_design(folder):
    spec = importlib.util.spec_from_file_location(f"design_{folder.name}", folder / "design.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    sys.path.insert(0, str(folder))
    spec.loader.exec_module(m)
    sys.path.pop(0)
    return m


def board_parts(pcb):
    b = pcbnew.LoadBoard(str(pcb))
    out = {}
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        out[ref] = dict(
            fpid=fp.GetFPIDAsString(), value=fp.GetValue(), x=pcbnew.ToMM(fp.GetPosition().x),
            y=pcbnew.ToMM(fp.GetPosition().y), rot=fp.GetOrientationDegrees() % 360,
            layer=b.GetLayerName(fp.GetLayer()), dnp=fp.IsDNP(), no_bom=fp.IsExcludedFromBOM(),
            no_pos=fp.IsExcludedFromPosFiles(),
            lcsc=(fp.GetFieldText("LCSC") if fp.HasFieldByName("LCSC") else ""),
            pads={p.GetNumber(): (p.GetNetname(), pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y))
                  for p in fp.Pads()},
            paste=[p.GetNumber() for p in fp.Pads() if p.IsOnLayer(pcbnew.F_Paste)],
        )
    vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
    return b, out, vias


def main():
    D6 = load_design(R6)
    b6, P6, V6 = board_parts(R6 / "scan-controller.kicad_pcb")
    b4, P4, V4 = board_parts(R4 / "scan-controller.kicad_pcb")
    print(f"board parts: round 6 {len(P6)}, round 4 {len(P4)}")
    print(f"design.py parts: {len(D6.PARTS)}")
    dref = {p.ref: p for p in D6.PARTS}
    print("in board, not design:", sorted(set(P6) - set(dref)))
    print("in design, not board:", sorted(set(dref) - set(P6)))
    # nets and values
    bad = []
    for ref, p in dref.items():
        bp = P6.get(ref)
        if not bp:
            continue
        for pin, net in p.pins.items():
            bn = bp["pads"].get(pin, (None,))[0]
            if (net or "") != (bn or "") and not (not net and bn and bn.startswith("unconnected")):
                bad.append((ref, pin, net, bn))
        if p.footprint.split(":")[1] != bp["fpid"].split(":")[1]:
            bad.append((ref, "footprint", p.footprint, bp["fpid"]))
        if p.value != bp["value"]:
            bad.append((ref, "value", p.value, bp["value"]))
        if bool(p.dnp) != bool(bp["dnp"]):
            bad.append((ref, "dnp", p.dnp, bp["dnp"]))
    print("design.py vs board differences (net, footprint, value, DNP):", bad if bad else "none")

    # BOM and CPL
    bom = list(csv.DictReader(open(R6 / "order/jlc/scan-controller-bom.csv")))
    cpl = list(csv.DictReader(open(R6 / "order/jlc/scan-controller-cpl.csv")))
    bom_refs = {}
    for row in bom:
        for r in row["Designator"].split(","):
            bom_refs[r] = row
    cpl_refs = {r["Designator"]: r for r in cpl}
    print(f"BOM rows {len(bom)}, designators {len(bom_refs)}, part numbers {len({r['LCSC Part #'] for r in bom})}")
    print(f"CPL rows {len(cpl)}, layers {Counter(r['Layer'] for r in cpl)}")
    print("BOM refs == CPL refs:", set(bom_refs) == set(cpl_refs))
    dnp = sorted(r for r, p in dref.items() if p.dnp)
    print("design.py DNP:", dnp, "; in BOM or CPL:", sorted(set(dnp) & (set(bom_refs) | set(cpl_refs))))
    board_dnp = sorted(r for r, p in P6.items() if p["dnp"])
    print("board DNP flags:", board_dnp)
    not_assembled = sorted(set(P6) - set(cpl_refs))
    kinds = Counter(''.join(c for c in r if c.isalpha()) for r in not_assembled)
    print("board parts not in the CPL:", len(not_assembled), dict(kinds))
    print("  of them not TP/MH:", [r for r in not_assembled if not r.startswith(("TP", "MH"))])
    # DNP parts' paste
    for r in dnp:
        print(f"  DNP {r}: pads with F.Paste {P6[r]['paste']}")
    # value / LCSC agreement
    mism = []
    for r, row in bom_refs.items():
        p = dref[r]
        if p.value != row["Comment"] or (p.lcsc and p.lcsc != row["LCSC Part #"]) or \
                p.footprint.split(":")[1] != row["Footprint"]:
            mism.append((r, p.value, p.lcsc, row["Comment"], row["LCSC Part #"]))
    print("BOM vs design.py (value, LCSC, footprint):", mism if mism else "none")
    # CPL positions against board origins (the CPL may sit at JLC's origin: list differences)
    offs = []
    for r, row in cpl_refs.items():
        bp = P6[r]
        x = float(row["Mid X"].rstrip("mm"))
        y = -float(row["Mid Y"].rstrip("mm"))
        d = math.hypot(x - bp["x"], y - bp["y"])
        if d > 0.001:
            offs.append((r, round(d, 3)))
    print("CPL points off the KiCad origin:", offs)
    # changed parts, both boards
    print("\nchanged parts (KiCad x, y, rot -> CPL rot):")
    for r in ["U20", "U21", "R12", "R39", "R31", "R33", "C81", "C82", "U27", "Q2", "C47", "C48"]:
        for lab, P in (("r4", P4), ("r6", P6)):
            if r in P:
                bp = P[r]
                c = cpl_refs.get(r) if lab == "r6" else None
                print(f"  {lab} {r:4s} {bp['fpid']:<45s} ({bp['x']:.3f}, {bp['y']:.3f}) rot {bp['rot']:.0f}"
                      f" CPL rot {c['Rotation'] if c else '-'}; pads " +
                      ", ".join(f"{k}:{v[0]}" for k, v in sorted(bp['pads'].items())))
    # U20 pin 1 location
    u = P6["U20"]
    print("\nU20 pad positions (KiCad mm):", {k: (round(v[1], 3), round(v[2], 3)) for k, v in sorted(u["pads"].items())})
    # vias
    def via_stats(V):
        drills = Counter(round(pcbnew.ToMM(v.GetDrillValue()), 3) for v in V)
        return len(V), dict(drills)
    print("\nvias round 6:", via_stats(V6), " round 4:", via_stats(V4))
    # R12 move
    print("R12 moved by", round(math.hypot(P6['R12']['x'] - P4['R12']['x'], P6['R12']['y'] - P4['R12']['y']), 3), "mm")
    # parts moved between boards (any part in both)
    moved = [(r, round(math.hypot(P6[r]['x'] - P4[r]['x'], P6[r]['y'] - P4[r]['y']), 3), P4[r]['rot'], P6[r]['rot'])
             for r in sorted(set(P6) & set(P4))
             if math.hypot(P6[r]['x'] - P4[r]['x'], P6[r]['y'] - P4[r]['y']) > 1e-4 or P6[r]['rot'] != P4[r]['rot']]
    print("parts moved or turned between round 4 and round 6:", moved)
    # nets per part that changed between boards
    netchg = []
    for r in sorted(set(P6) & set(P4)):
        a = {k: v[0] for k, v in P4[r]["pads"].items()}
        c = {k: v[0] for k, v in P6[r]["pads"].items()}
        if a != c:
            netchg.append((r, {k: (a.get(k), c.get(k)) for k in sorted(set(a) | set(c)) if a.get(k) != c.get(k)}))
    print("pads whose net changed between round 4 and round 6:")
    for r, d in netchg:
        print("  ", r, d)


if __name__ == "__main__":
    main()
