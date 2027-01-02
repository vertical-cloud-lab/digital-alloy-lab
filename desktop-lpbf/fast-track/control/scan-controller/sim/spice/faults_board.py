"""Fault list geometry for the gate chain (issue 551): pads, vias in pads, neighboring pins and close pad pairs.

Reads the routed board (../../kicad/scan-controller.kicad_pcb, read-only) with KiCad 9's pcbnew and writes
out/faults_board.json:
- every pad of the parts in the gate, permit, watchdog and dwell chain: net, position, size, and whether a via's
  hole lies in its copper (measured from the board);
- neighbor pairs inside each part: pads next to each other along one package side (consecutive pads in a row of
  pads whose long axes are parallel), and both pads of 2-pad parts;
- pairs of pads on different parts, with different nets, whose copper is closer than 1.0 mm, where at least one pad
  belongs to a part in scope (none is closer than 0.92 mm, so the 0.3 mm screen finds none; pairs under 1.0 mm are
  kept as a low-likelihood extra).

Run with the system python3 that has pcbnew: python3 faults_board.py
"""
from __future__ import annotations

import json
import math
import pathlib

import pcbnew
from shapely.geometry import Point, Polygon
from shapely.strtree import STRtree

HERE = pathlib.Path(__file__).resolve().parent
PCB = HERE.parents[1] / "kicad" / "scan-controller.kicad_pcb"
OUT = HERE / "out"

ICS = ["U10", "U11", "U12", "U13", "U50", "U51", "U52", "U53", "U54", "U55", "U56", "U57", "U20", "U21", "Q2",
       "U27", "U41", "U42", "U44"]
PASSIVES = ["R8", "R9", "R10", "C14", "R38", "C52", "R11", "C15", "R12", "R13", "R14", "R15", "R16", "R17", "D5", "D6",
            "R31", "R32", "R33", "R34", "R35", "R36", "D9", "D11", "R60", "R61", "R62", "R63", "R64", "R65", "R66",
            "R67", "R68", "R69", "C60", "C61", "C62", "C63", "C64", "JP2", "SW2", "J9", "D60", "D61", "D62", "C16",
            "C17", "C53", "C54", "C65", "C66", "C67", "C68", "C69", "C70", "C71", "C72", "R51", "R52", "R54", "C47",
            "C48", "C49", "C50"]
TPS = [f"TP{i}" for i in range(10, 23)] + [f"TP{i}" for i in range(40, 46)]
# the Pico's castellated pins named in the task (GP0, GP3, GP8, GP9, GP14, GP20) and the permit inputs (IN1, IN2,
# IN4 on GP22, GP26, GP28), with their neighbors on the module
PICO_PINS = ["1", "2", "3", "4", "5", "6", "10", "11", "12", "13", "18", "19", "20", "25", "26", "27", "28", "29", "30",
             "31", "32", "33", "34", "35"]
PICO_CHAIN = {"1", "5", "11", "12", "19", "26", "29", "31", "34"}
SCOPE = ICS + PASSIVES + TPS + ["A1"]
GAP_MAX = 1.00      # mm, close pads on different parts (none in scope is under 0.3 mm)


def mm(v):
    return v / 1e6


def pad_poly(p):
    sp = pcbnew.SHAPE_POLY_SET()
    p.TransformShapeToPolygon(sp, pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu, 0, 5000,
                              pcbnew.ERROR_INSIDE)
    pts = []
    ol = sp.Outline(0)
    for i in range(ol.PointCount()):
        q = ol.CPoint(i)
        pts.append((mm(q.x), mm(q.y)))
    return Polygon(pts)


def main():
    b = pcbnew.LoadBoard(str(PCB))
    vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
    holes = [(Point(mm(v.GetPosition().x), mm(v.GetPosition().y)).buffer(mm(v.GetDrillValue()) / 2, 24),
              v.GetNetname()) for v in vias]
    htree = STRtree([h[0] for h in holes])
    pads, allpads = [], []
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        for p in fp.Pads():
            if not p.GetNumber() or p.GetAttribute() not in (pcbnew.PAD_ATTRIB_SMD, pcbnew.PAD_ATTRIB_PTH):
                continue
            if not (p.IsOnLayer(pcbnew.F_Cu) or p.IsOnLayer(pcbnew.B_Cu)):
                continue
            poly = pad_poly(p)
            rel = p.GetFPRelativePosition()
            sz = p.GetSize()
            rot = (p.GetOrientationDegrees() - fp.GetOrientationDegrees()) % 180
            sx, sy = (mm(sz.x), mm(sz.y)) if abs(rot) < 1 or abs(rot - 180) < 1 else (mm(sz.y), mm(sz.x))
            via = []
            for j in htree.query(poly, predicate="intersects"):
                h, net = holes[j]
                frac = h.intersection(poly).area / h.area
                if frac > 0.05:
                    via.append(round(frac, 2))
            d = dict(ref=ref, pad=p.GetNumber(), net=p.GetNetname(), x=round(mm(p.GetPosition().x), 4),
                     y=round(mm(p.GetPosition().y), 4), lx=round(mm(rel.x), 4), ly=round(mm(rel.y), 4),
                     sx=round(sx, 3), sy=round(sy, 3), smd=p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD,
                     via_in_pad=bool(via), via_fraction=max(via) if via else 0.0,
                     footprint=str(fp.GetFPID().GetLibItemName()))
            allpads.append((d, poly))
            if ref in SCOPE and (ref != "A1" or d["pad"] in PICO_PINS):
                pads.append(d)
    # neighbor pairs inside a part
    pairs = []
    by_ref = {}
    for d, poly in allpads:
        if d["ref"] in SCOPE:
            by_ref.setdefault(d["ref"], []).append((d, poly))
    for ref, pl in by_ref.items():
        if ref.startswith("TP"):
            continue
        if ref == "A1":
            pl = [(d, q) for d, q in pl if d["pad"] in PICO_PINS]
        seen = set()
        # rows: pads whose long axis is along y sit in rows along x (same ly), and the other way round
        groups = {}
        for d, q in pl:
            if d["sy"] > d["sx"] * 1.05:
                key = ("row_x", round(d["ly"], 1))
            elif d["sx"] > d["sy"] * 1.05:
                key = ("col_y", round(d["lx"], 1))
            else:
                key = ("sq", 0)
            groups.setdefault(key, []).append((d, q))
        for key, g in groups.items():
            if len(g) < 2:
                continue
            g.sort(key=lambda t: t[0]["lx"] if key[0] == "row_x" else t[0]["ly"])
            for (d1, q1), (d2, q2) in zip(g, g[1:]):
                if d1["net"] == d2["net"]:
                    continue
                if ref == "A1" and d1["pad"] not in PICO_CHAIN and d2["pad"] not in PICO_CHAIN:
                    continue
                k = tuple(sorted([d1["pad"], d2["pad"]]))
                if k in seen:
                    continue
                seen.add(k)
                pairs.append(dict(kind="neighbor", a=f"{ref}:{d1['pad']}", b=f"{ref}:{d2['pad']}", net_a=d1["net"],
                                  net_b=d2["net"], gap_mm=round(q1.distance(q2), 3),
                                  via_a=d1["via_in_pad"], via_b=d2["via_in_pad"]))
        # 2-pad parts whose pads are square or round (e.g. SMA diodes are rectangular and caught above)
        if len(pl) == 2 and not any(p["a"].startswith(ref + ":") for p in pairs):
            (d1, q1), (d2, q2) = pl
            if d1["net"] != d2["net"]:
                pairs.append(dict(kind="neighbor", a=f"{ref}:{d1['pad']}", b=f"{ref}:{d2['pad']}", net_a=d1["net"],
                                  net_b=d2["net"], gap_mm=round(q1.distance(q2), 3),
                                  via_a=d1["via_in_pad"], via_b=d2["via_in_pad"]))
    # close pads on different parts
    tree = STRtree([q for _, q in allpads])
    close = []
    seen = set()
    for i, (d, q) in enumerate(allpads):
        if d["ref"] not in SCOPE:
            continue
        for j in tree.query(q.buffer(GAP_MAX)):
            d2, q2 = allpads[j]
            if d2["ref"] == d["ref"] or d2["net"] == d["net"] or not d["net"] or not d2["net"]:
                continue
            g = q.distance(q2)
            if g >= GAP_MAX:
                continue
            k = tuple(sorted([f"{d['ref']}:{d['pad']}", f"{d2['ref']}:{d2['pad']}"]))
            if k in seen:
                continue
            seen.add(k)
            close.append(dict(kind="close", a=k[0], b=k[1],
                              net_a=d["net"] if k[0] == f"{d['ref']}:{d['pad']}" else d2["net"],
                              net_b=d2["net"] if k[0] == f"{d['ref']}:{d['pad']}" else d["net"], gap_mm=round(g, 3),
                              via_a=(d if k[0] == f"{d['ref']}:{d['pad']}" else d2)["via_in_pad"],
                              via_b=(d2 if k[0] == f"{d['ref']}:{d['pad']}" else d)["via_in_pad"]))
    res = dict(source="kicad/scan-controller.kicad_pcb (read with pcbnew, KiCad 9.0); every number measured",
               scope=SCOPE, pico_pins=PICO_PINS, pads=pads, neighbor_pairs=pairs, close_pairs=close,
               vias_total=len(vias), pads_in_scope_with_via=sum(p["via_in_pad"] for p in pads))
    (OUT / "faults_board.json").write_text(json.dumps(res, indent=1) + "\n")
    print(len(pads), "pads,", res["pads_in_scope_with_via"], "with a via;", len(pairs), "neighbor pairs;",
          len(close), "close pairs")


if __name__ == "__main__":
    main()
