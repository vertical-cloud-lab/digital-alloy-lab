#!/usr/bin/env python3
"""Replay gen_pcb.py's choice of anchor for every auto-placed part, and say which rule made it.

    python3 placer_trace.py ../../../kicad BOARD.kicad_pcb out.json

gen_pcb.anchor_for() picks the part each passive is placed beside, in three steps:
  1. "specific net": a net with 6 pins or fewer that is not a ground; the anchor is a part already placed on it;
  2. "rail, design order": for the nets left (supply rails with more than 6 pins), the nearest IC IN THE DESIGN FILE'S
     ORDER that shares the rail, parts listed before this one first. L, D, F count as passives and can't be anchors;
  3. "block": no anchor; first free spot in the block's region.
Step 2 knows nothing about what the part is for. This script lists what it decided, and how far each part ended up
from its anchor and (for capacitors) from the nearest fitted part that uses the rail.
"""
import json
import pathlib
import sys

kicad = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(kicad))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gen_pcb as G  # noqa: E402  (the board's own generator, imported unchanged)
from kicad_board import Board, poly_gap  # noqa: E402

D = G.D
board = Board.load(sys.argv[2])
placed = {p.ref for p in D.PARTS if p.pos is not None}
rows = []
for p in sorted([q for q in D.PARTS if q.pos is None], key=lambda q: (G.is_passive(q.ref), G.INDEX[q.ref])):
    anchor, shared = G.anchor_for(p, placed)
    # which step chose it (same tests as anchor_for)
    if "near" in p.fields:
        step = "0 hint"
    else:
        specific = any(n and n not in G.GROUNDS and len(G.NETS[n]) <= 6 and any(r != p.ref and r in placed for r, _ in G.NETS[n])
                       for n in set(p.pins.values()))
        rail = any(n and n not in G.GROUNDS and any(r != p.ref and r in placed and not G.is_passive(r) for r, _ in G.NETS[n])
                   for n in set(p.pins.values()))
        step = "1 specific net" if specific else ("2 rail, design order" if rail else "3 block")
    placed.add(p.ref)
    a = D.PARTS[G.INDEX[anchor]] if anchor else None
    me = board.parts[p.ref]
    gap = None
    if anchor:
        an = board.parts[anchor]
        pads_a = [q for q in an.pads if q.net in shared] or an.pads
        pads_m = [q for q in me.pads if q.net in shared] or me.pads
        gap = min(poly_gap(x.poly, y.poly) for x in pads_m for y in pads_a)
    rows.append(dict(ref=p.ref, value=p.value, block=p.block, dnp=p.dnp, step=step, anchor=anchor, anchor_block=a.block if a else None,
                     anchor_dnp=a.dnp if a else None, shared=shared, gap_mm=None if gap is None else round(gap, 1),
                     other_block=bool(a and a.block != p.block), xy=[round(me.x, 1), round(me.y, 1)]))
json.dump(rows, open(sys.argv[3], "w"), indent=1)
import collections
print(collections.Counter(r["step"] for r in rows))
print("anchored to an unfitted part:", [(r["ref"], r["anchor"]) for r in rows if r["anchor_dnp"] and not r["dnp"]])
print("anchored to a part of another block:", [(r["ref"], r["block"], r["anchor"], r["anchor_block"], r["gap_mm"]) for r in rows if r["other_block"]])
print("placed more than 10 mm from its anchor:", [(r["ref"], r["anchor"], r["gap_mm"], r["step"]) for r in rows if r["gap_mm"] and r["gap_mm"] > 10])
print("step 2 parts:", [(r["ref"], r["anchor"], r["gap_mm"]) for r in rows if r["step"].startswith("2")])
