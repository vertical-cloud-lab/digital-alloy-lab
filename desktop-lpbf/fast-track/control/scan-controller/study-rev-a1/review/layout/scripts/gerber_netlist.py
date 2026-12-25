#!/usr/bin/env python3
"""Rebuild the board's netlist from the Gerber and drill files alone, and compare it with the schematic.

    python3 gerber_netlist.py <gerber dir> <prefix> <board dump json> <schematic .net> <out json>

Connectivity comes only from copper geometry (four copper Gerbers) and plated holes (the PTH drill file): two
copper shapes on a layer are one conductor when they overlap, and a plated hole joins every shape its barrel touches
on every layer. The order Gerbers carry no net or pin attributes (--no-x2 --no-netlist), so the board file is used for
one thing only: where each pad is (reference, pad number, position, side). Net names come from the schematic netlist.
"""
import collections
import json
import re
import sys

from shapely import STRtree
from shapely.geometry import Point

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import gerber_lib as G

gdir, prefix, dump, netfile, outfile = sys.argv[1:6]
LAYERS = [("F.Cu", "F_Cu.gtl"), ("In1.Cu", "In1_Cu.g1"), ("In2.Cu", "In2_Cu.g2"), ("B.Cu", "B_Cu.gbl")]


class UF:
    def __init__(self):
        self.p = {}

    def find(self, a):
        self.p.setdefault(a, a)
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[ra] = rb


uf = UF()
prims, trees = {}, {}
for lname, ext in LAYERS:
    ps = [p for p in G.parse_gerber(f"{gdir}/{prefix}-{ext}") if p["dark"]]
    prims[lname] = ps
    geoms = [p["geom"] for p in ps]
    tree = STRtree(geoms)
    trees[lname] = (tree, geoms)
    a, b = tree.query(geoms, predicate="intersects")
    for i, j in zip(a.tolist(), b.tolist()):
        if i < j:
            uf.union((lname, i), (lname, j))
    for i in range(len(ps)):
        uf.find((lname, i))

drills = G.parse_drill(f"{gdir}/{prefix}-PTH.drl")
npth = G.parse_drill(f"{gdir}/{prefix}-NPTH.drl")
drill_nodes = []
no_copper = []
for k, d in enumerate(drills):
    c = Point(d["x"], d["y"]).buffer(d["dia"] / 2 + 0.001, quad_segs=16)
    if d["slot_to"]:
        from shapely.geometry import LineString
        c = LineString([(d["x"], d["y"]), d["slot_to"]]).buffer(d["dia"] / 2 + 0.001)
    node = ("drill", k)
    uf.find(node)
    touched = 0
    for lname, _ in LAYERS:
        tree, geoms = trees[lname]
        for i in tree.query(c, predicate="intersects").tolist():
            uf.union(node, (lname, i))
            touched += 1
    if not touched:
        no_copper.append(d)
    drill_nodes.append(node)

# ---- pads: position from the board file, connectivity from the copper under it
B = json.load(open(dump))
pad_root, pad_info, unlocated = {}, {}, []
drill_index = STRtree([Point(d["x"], d["y"]) for d in drills])
for fp in B["footprints"]:
    for p in fp["pads"]:
        key = f'{fp["ref"]}.{p["num"]}' if p["num"] else f'{fp["ref"]}.(unnumbered@{p["pos"][0]},{p["pos"][1]})'
        x, y = p["pos"][0], -p["pos"][1]
        pt = Point(x, y)
        nodes = []
        cu_layers = [l for l in p["layers"] if l in trees]
        for l in cu_layers:
            tree, geoms = trees[l]
            hit = [i for i in tree.query(pt, predicate="intersects").tolist()]
            if not hit:  # custom pads: the anchor can sit off the copper; take what lies within the pad's bounding box
                bb = p["bbox"]
                from shapely.geometry import box
                bx = box(bb[0], -bb[3], bb[2], -bb[1])
                hit = [i for i in tree.query(bx, predicate="intersects").tolist() if prims[l][i]["kind"] == "flash"]
            nodes += [(l, i) for i in hit]
        if p["drill"][0] > 0:
            for i in drill_index.query(pt.buffer(0.02), predicate="intersects").tolist():
                nodes.append(("drill", i))
        if not nodes:
            unlocated.append({"pad": key, "net": p["net"], "pos": p["pos"], "layers": p["layers"], "drill": p["drill"]})
            continue
        roots = {uf.find(n) for n in nodes}
        if len(roots) > 1:  # several pads with one number (thermal pad groups) are handled below; this is one pad
            for n in nodes[1:]:
                uf.union(nodes[0], n)
        pad_root.setdefault(key, []).append(nodes[0])
        pad_info[key] = {"board_net": p["net"], "pos": p["pos"], "smd": p["drill"][0] == 0}

# ---- schematic netlist
txt = open(netfile).read()
sch = {}
nets_part = txt[txt.index("(nets"):]
for m in re.finditer(r'\(net \(code "?(\d+)"?\) \(name "([^"]*)"\)(.*?)(?=\n\s*\(net \(code|\Z)', nets_part, re.S):
    for n in re.finditer(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', m.group(3)):
        sch[f"{n.group(1)}.{n.group(2)}"] = m.group(2)
sch_nets = collections.defaultdict(set)
for k, v in sch.items():
    sch_nets[v].add(k)

# ---- copper groups
group = collections.defaultdict(set)
for key, nodes in pad_root.items():
    for n in nodes:
        group[uf.find(n)].add(key)
pad_groups = {key: {uf.find(n) for n in nodes} for key, nodes in pad_root.items()}

shorts, opens, missing_on_board, not_in_sch = [], [], [], []
for net, pins in sorted(sch_nets.items()):
    roots = set()
    for pin in pins:
        if pin not in pad_groups:
            missing_on_board.append({"pin": pin, "net": net})
            continue
        roots |= pad_groups[pin]
    if len(roots) > 1:
        opens.append({"net": net, "pieces": [sorted(group[r] & pins) for r in roots]})
for r, pins in group.items():
    names = collections.defaultdict(list)
    for pin in pins:
        if pin in sch:
            names[sch[pin]].append(pin)
    if len(names) > 1:
        shorts.append({"nets": {k: sorted(v) for k, v in names.items()}})
for key in pad_groups:
    if key not in sch:
        r = next(iter(pad_groups[key]))
        others = sorted(group[r] - {key})
        not_in_sch.append({"pad": key, "board_net": pad_info[key]["board_net"], "copper_joins": others[:6]})

# board's own net names against the copper, as a third view
board_mismatch = []
for r, pins in group.items():
    bn = {pad_info[p]["board_net"] for p in pins}
    if len(bn) > 1:
        board_mismatch.append(sorted(bn))

# copper that reaches no pad at all
roots_all = collections.defaultdict(list)
for lname, _ in LAYERS:
    for i, p in enumerate(prims[lname]):
        roots_all[uf.find((lname, i))].append((lname, i))
padded = set(group)
floating = []
for r, members in roots_all.items():
    if r in padded:
        continue
    area = sum(prims[l][i]["geom"].area for l, i in members)
    l0, i0 = members[0]
    c = prims[l0][i0]["geom"].representative_point()
    floating.append({"layers": sorted({l for l, _ in members}), "shapes": len(members), "area_mm2": round(area, 3),
                     "at": [round(c.x, 3), round(-c.y, 3)], "kinds": sorted({prims[l][i]["kind"] + ":" + prims[l][i]["func"] for l, i in members})})

netlist = {}
for r, pins in group.items():
    names = sorted({sch.get(p, "(not in schematic)") for p in pins})
    netlist["|".join(names)] = sorted(pins)

out = {
    "gerbers": gdir, "layers": {l: len(prims[l]) for l, _ in LAYERS}, "plated_holes": len(drills), "unplated_holes": len(npth),
    "plated_holes_touching_no_copper": no_copper,
    "pads_on_board": sum(len(f["pads"]) for f in B["footprints"]), "pads_located": len(pad_groups), "pads_unlocated": unlocated,
    "schematic_pins": len(sch), "schematic_nets": len(sch_nets), "copper_groups_with_pads": len(group),
    "shorts": shorts, "opens": opens, "schematic_pins_missing_on_board": missing_on_board, "pads_not_in_schematic": not_in_sch,
    "board_net_disagrees_with_copper": board_mismatch, "copper_with_no_pad": sorted(floating, key=lambda f: -f["area_mm2"]),
    "netlist": dict(sorted(netlist.items())),
}
json.dump(out, open(outfile, "w"), indent=1)
print("layers", out["layers"], "plated holes", len(drills), "unplated", len(npth))
print("pads on board", out["pads_on_board"], "located", len(pad_groups), "unlocated", len(unlocated))
print("schematic pins", len(sch), "nets", len(sch_nets), "| copper groups with pads", len(group))
print("SHORTS", len(shorts), "OPENS", len(opens), "schematic pins missing on board", len(missing_on_board),
      "pads not in schematic", len(not_in_sch), "board-net disagreements", len(board_mismatch))
for s in shorts[:10]:
    print("  short:", {k: v[:4] for k, v in s["nets"].items()})
for o in opens[:10]:
    print("  open:", o["net"], [p[:5] for p in o["pieces"]])
for u in unlocated[:10]:
    print("  unlocated:", u)
for m in missing_on_board[:10]:
    print("  missing:", m)
print("pads not in schematic:", [(n["pad"], n["board_net"], n["copper_joins"][:2]) for n in not_in_sch][:60])
print("plated holes touching no copper:", no_copper[:5])
print("copper with no pad:", len(floating), [(f["layers"], f["area_mm2"], f["at"], f["kinds"]) for f in out["copper_with_no_pad"][:12]])
