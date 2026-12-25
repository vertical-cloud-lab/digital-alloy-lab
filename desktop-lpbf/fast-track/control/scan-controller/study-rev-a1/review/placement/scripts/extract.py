#!/usr/bin/env python3
"""Turn one net's routed copper into a circuit: series R and L for every stretch of track and every via, capacitance
to the plane at the nodes, pads as the terminals.

    python3 extract.py BOARD.kicad_pcb NET [NET ...] [--spice out.lib] [--json out.json] [--planes In1.Cu]

The model is the one in kicad_board.py (Net): strips over a plane, R = rho L / (w t), L and C from the strip formula
against the nearest plane layer, vias 0.2 h (ln(4h/d) + 1) nH. Long stretches are cut into pieces of 10 mm or less,
so the model holds to about 1 ns edges. A filled zone of the net is treated as one node (its own resistance and
inductance are small next to the tracks'). Not modeled: coupling between tracks, skin effect (it starts to matter
above about 10 MHz for these 35 um tracks), and gaps in the plane under a track.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kicad_board import Board  # noqa: E402


def extract(board, net_name, max_seg_mm=10.0):
    """-> dict(net, pads {"REF.PAD": node}, branches [dict(a, b, r_ohm, l_h, c_f, len_mm, w_mm, kind)], nodes)."""
    n = board.net(net_name)
    st = board.stackup
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    for u, edges in n.adj.items():
        find(u)
        for (v, length, r, l, w, kind) in edges:
            if kind in ("pad", "land"):
                union(u, v)
    for isl in n.islands:                      # a pour or plane: one node
        first = isl["ent"][0][0]
        for (e, _) in isl["ent"][1:]:
            union(first, e)
    edges = {}
    for u, es in n.adj.items():
        for (v, length, r, l, w, kind) in es:
            if kind in ("pad", "land"):
                continue
            a, b = find(u), find(v)
            if a == b:
                continue
            key = (min(id(u), id(v)), max(id(u), id(v)), kind, round(length, 6))
            if key in edges:
                continue
            c = 0.0 if kind == "via" else st.strip_C_pF_per_mm(kind, w) * length * 1e-12
            edges[key] = dict(a=a, b=b, r=r * 1e-3, l=l * 1e-9, c=c, len=length, w=w, kind=kind)
    branches = list(edges.values())
    pads = {}
    for (ref, num) in n.pads:
        pads[f"{ref}.{num}"] = find(("pad", ref, num))
    keep = set(pads.values())
    # drop dead ends that reach no pad, then merge chains through nodes that join exactly two branches
    changed = True
    while changed:
        changed = False
        deg = {}
        for br in branches:
            deg.setdefault(br["a"], []).append(br)
            deg.setdefault(br["b"], []).append(br)
        for node, brs in deg.items():
            if node in keep:
                continue
            if len(brs) == 1:
                branches.remove(brs[0])
                changed = True
                break
            if len(brs) == 2 and brs[0] is not brs[1]:
                b1, b2 = brs
                o1 = b1["b"] if b1["a"] == node else b1["a"]
                o2 = b2["b"] if b2["a"] == node else b2["a"]
                if o1 == o2:
                    continue
                kinds = {b1["kind"], b2["kind"]}
                merged = dict(a=o1, b=o2, r=b1["r"] + b2["r"], l=b1["l"] + b2["l"], c=b1["c"] + b2["c"], len=b1["len"] + b2["len"],
                              w=min(b1["w"], b2["w"]), kind="+".join(sorted(kinds)))
                branches.remove(b1)
                branches.remove(b2)
                branches.append(merged)
                changed = True
                break
    # name the nodes, cut long branches
    names = {}
    for name, node in pads.items():
        names.setdefault(node, name.replace(".", "_"))
    k = [0]

    def nm(node):
        if node not in names:
            k[0] += 1
            names[node] = f"n{k[0]}"
        return names[node]

    out = []
    for br in branches:
        pieces = max(1, int(math.ceil(br["len"] / max_seg_mm)))
        prev = nm(br["a"])
        for i in range(pieces):
            if i == pieces - 1:
                nxt = nm(br["b"])
            else:
                k[0] += 1
                nxt = f"n{k[0]}"
            out.append(dict(a=prev, b=nxt, r_ohm=br["r"] / pieces, l_h=br["l"] / pieces, c_f=br["c"] / pieces,
                            len_mm=br["len"] / pieces, w_mm=br["w"], kind=br["kind"]))
            prev = nxt
    return dict(net=net_name, pads={p: nm(node) for p, node in pads.items()}, branches=out,
                total_len_mm=sum(b["len_mm"] for b in out))


def to_spice(ex, name=None):
    """A .subckt whose terminals are the net's pads (REF_PAD). Each branch: R in series with L, half its C at each end."""
    name = name or "net_" + "".join(ch if ch.isalnum() else "_" for ch in ex["net"])
    ports = sorted(set(ex["pads"].values()))
    lines = [f"* {ex['net']}: {len(ex['branches'])} branches, {ex['total_len_mm']:.0f} mm of track",
             f".subckt {name} {' '.join(ports)} ref"]
    cap = {}
    for i, b in enumerate(ex["branches"]):
        lines.append(f"R{i} {b['a']} m{i} {max(b['r_ohm'], 1e-6):.6g}")
        lines.append(f"L{i} m{i} {b['b']} {max(b['l_h'], 1e-13):.6g}")
        for node in (b["a"], b["b"]):
            cap[node] = cap.get(node, 0.0) + b["c_f"] / 2
    for j, (node, c) in enumerate(sorted(cap.items())):
        if c > 0:
            lines.append(f"C{j} {node} ref {c:.6g}")
    lines.append(f".ends {name}")
    return "\n".join(lines) + "\n", ports


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("board")
    ap.add_argument("nets", nargs="+")
    ap.add_argument("--spice")
    ap.add_argument("--json")
    ap.add_argument("--planes", default="In1.Cu")
    a = ap.parse_args()
    b = Board.load(a.board, planes=a.planes.split(",") if a.planes else None)
    allx, lib = {}, ""
    for net in a.nets:
        ex = extract(b, net)
        allx[net] = ex
        txt, ports = to_spice(ex)
        lib += txt + "\n"
        print(f"{net}: {len(ex['pads'])} pads, {len(ex['branches'])} branches, {ex['total_len_mm']:.0f} mm, "
              f"R total {sum(x['r_ohm'] for x in ex['branches']) * 1e3:.0f} mohm, L total {sum(x['l_h'] for x in ex['branches']) * 1e9:.0f} nH, "
              f"C total {sum(x['c_f'] for x in ex['branches']) * 1e12:.1f} pF")
    if a.spice:
        open(a.spice, "w").write(lib)
    if a.json:
        json.dump(allx, open(a.json, "w"), indent=1)
