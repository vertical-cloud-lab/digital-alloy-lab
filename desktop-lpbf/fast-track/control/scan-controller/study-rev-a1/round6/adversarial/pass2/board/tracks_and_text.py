#!/usr/bin/python3
"""Adversarial pass 2 (board): track widths, the gate nets' copper, U20's silkscreen and the reference texts on
round 4's and round 6's boards. Reads only.

    /usr/bin/python3 tracks_and_text.py > results/tracks_and_text.txt
"""
import math
from collections import Counter, defaultdict
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
R6 = HERE.parents[2]
R4 = R6.parent / "round4"
NETS = ["GATE_IN", "GATE_ISO_OUT", "GATE_L", "NARM", "GATE_FINAL", "OPTO_G_A", "NGATE", "ARM_L"]


def load(p):
    return pcbnew.LoadBoard(str(p))


def tracks(b):
    return [t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"]


def summary(label, b):
    T = tracks(b)
    w = Counter(round(pcbnew.ToMM(t.GetWidth()), 3) for t in T)
    print(f"{label}: {len(T)} track segments; widths (mm: count) {dict(sorted(w.items()))}")
    arcs = [t for t in b.GetTracks() if t.GetClass() == "PCB_ARC"]
    if arcs:
        print(f"  arcs: {len(arcs)}; widths {Counter(round(pcbnew.ToMM(t.GetWidth()), 3) for t in arcs)}")
    narrow = [(t.GetNetname(), b.GetLayerName(t.GetLayer()), round(pcbnew.ToMM(t.GetWidth()), 3),
               round(pcbnew.ToMM(t.GetStart().x), 2), round(pcbnew.ToMM(t.GetStart().y), 2))
              for t in T if pcbnew.ToMM(t.GetWidth()) < 0.2 - 1e-6]
    print(f"  segments under 0.2 mm: {len(narrow)} {narrow[:12]}")
    per = defaultdict(lambda: [0.0, Counter(), 0])
    for t in T:
        n = t.GetNetname()
        if n in NETS:
            L = pcbnew.ToMM(t.GetLength())
            per[n][0] += L
            per[n][1][b.GetLayerName(t.GetLayer())] += round(L, 2)
    for v in b.GetTracks():
        if v.GetClass() == "PCB_VIA" and v.GetNetname() in NETS:
            per[v.GetNetname()][2] += 1
    for n in NETS:
        if n in per:
            L, lay, nv = per[n]
            print(f"  {n}: {L:.1f} mm of track, {nv} vias, by layer {dict(lay)}")


def silk_near(b, ref, r=4.0):
    fp = b.FindFootprintByReference(ref)
    c = fp.GetPosition()
    out = []
    for it in fp.GraphicalItems():
        if it.GetLayer() == pcbnew.F_SilkS:
            bb = it.GetBoundingBox()
            out.append((it.GetClass(), it.GetShapeStr() if hasattr(it, "GetShapeStr") else "",
                        round(pcbnew.ToMM(bb.GetCenter().x), 2), round(pcbnew.ToMM(bb.GetCenter().y), 2),
                        round(pcbnew.ToMM(bb.GetWidth()), 2), round(pcbnew.ToMM(bb.GetHeight()), 2)))
    return out


def ref_texts(b):
    """Reference texts that are shown on F.SilkS: ref -> (box as x0, y0, x1, y1 in mm)."""
    out = {}
    for fp in b.GetFootprints():
        t = fp.Reference()
        if not t.IsVisible() or t.GetLayer() != pcbnew.F_SilkS:
            continue
        bb = t.GetBoundingBox()
        out[fp.GetReference()] = (pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()),
                                  pcbnew.ToMM(bb.GetBottom()), round(pcbnew.ToMM(t.GetTextHeight()), 2),
                                  round(pcbnew.ToMM(t.GetPosition().x), 3), round(pcbnew.ToMM(t.GetPosition().y), 3),
                                  t.GetTextAngleDegrees())
    return out


def board_texts(b):
    out = []
    for d in b.GetDrawings():
        if d.GetClass() in ("PCB_TEXT", "PTEXT") and d.GetLayer() == pcbnew.F_SilkS:
            bb = d.GetBoundingBox()
            out.append((d.GetText(), pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()),
                        pcbnew.ToMM(bb.GetBottom())))
    return out


def overlaps(boxes):
    names = list(boxes)
    pairs = set()
    for i, a in enumerate(names):
        ax0, ay0, ax1, ay1 = boxes[a][:4]
        for bname in names[i + 1:]:
            bx0, by0, bx1, by1 = boxes[bname][:4]
            if ax0 < bx1 and bx0 < ax1 and ay0 < by1 and by0 < ay1:
                pairs.add((a, bname))
    return pairs


def main():
    b4, b6 = load(R4 / "scan-controller.kicad_pcb"), load(R6 / "scan-controller.kicad_pcb")
    summary("round 4", b4)
    summary("round 6", b6)
    print("\nU20 F.SilkS items (class, shape, centre x, y, w, h):")
    for it in silk_near(b6, "U20"):
        print("  ", it)
    r4, r6 = ref_texts(b4), ref_texts(b6)
    print(f"\nreference texts on F.SilkS: round 4 {len(r4)}, round 6 {len(r6)}")
    moved = {k: (r4[k][5:8], r6[k][5:8], r4[k][4], r6[k][4]) for k in r6 if k in r4 and r4[k][5:8] != r6[k][5:8]}
    print("reference texts moved or turned:", moved)
    print("reference texts new:", {k: r6[k][4:8] for k in r6 if k not in r4})
    print("reference texts gone:", [k for k in r4 if k not in r6])
    # box overlaps among all silkscreen texts (references and board texts) by KiCad's text boxes
    def all_boxes(b, refs):
        boxes = {f"ref:{k}": v[:4] for k, v in refs.items()}
        for i, (txt, *bb) in enumerate(board_texts(b)):
            boxes[f"text{i}:{txt[:24]}"] = tuple(bb)
        return boxes
    o4, o6 = overlaps(all_boxes(b4, r4)), overlaps(all_boxes(b6, r6))
    t4 = {x for p in o4 for x in p}
    t6 = {x for p in o6 for x in p}
    print(f"texts with an overlapping box: round 4 {len(t4)}, round 6 {len(t6)}")
    print("  new overlapping pairs in round 6:", sorted(o6 - o4))
    print("  pairs gone:", sorted(o4 - o6))


if __name__ == "__main__":
    main()
