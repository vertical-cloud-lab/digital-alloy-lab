#!/usr/bin/env python3
"""Copper of a Gerber set with a net name on every shape, for the Gerber-based checks.

load(gdir, prefix, dump, netfile) -> dict(prims={layer: [prim...]}, drills=[...], pads=[...])
Each prim gains 'net' (the schematic net of the pads its copper reaches, '' when it reaches none) and 'root'.
Connectivity is from geometry and plated holes only; see gerber_netlist.py.
"""
import collections
import json
import re
import sys

from shapely import STRtree
from shapely.geometry import LineString, Point, box

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import gerber_lib as G

LAYERS = [("F.Cu", "F_Cu.gtl"), ("In1.Cu", "In1_Cu.g1"), ("In2.Cu", "In2_Cu.g2"), ("B.Cu", "B_Cu.gbl")]


def read_netlist(netfile):
    txt = open(netfile).read()
    sch = {}
    part = txt[txt.index("(nets"):]
    for m in re.finditer(r'\(net \(code "?(\d+)"?\) \(name "([^"]*)"\)(.*?)(?=\n\s*\(net \(code|\Z)', part, re.S):
        for n in re.finditer(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', m.group(3)):
            sch[f"{n.group(1)}.{n.group(2)}"] = m.group(2)
    return sch


def load(gdir, prefix, dump, netfile):
    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    prims, trees = {}, {}
    for lname, ext in LAYERS:
        ps = [p for p in G.parse_gerber(f"{gdir}/{prefix}-{ext}") if p["dark"]]
        prims[lname] = ps
        geoms = [p["geom"] for p in ps]
        tree = STRtree(geoms)
        trees[lname] = tree
        a, b = tree.query(geoms, predicate="intersects")
        for i, j in zip(a.tolist(), b.tolist()):
            if i < j:
                union((lname, i), (lname, j))
        for i in range(len(ps)):
            find((lname, i))
    drills = G.parse_drill(f"{gdir}/{prefix}-PTH.drl")
    for k, d in enumerate(drills):
        c = Point(d["x"], d["y"]).buffer(d["dia"] / 2 + 0.001, quad_segs=16)
        if d["slot_to"]:
            c = LineString([(d["x"], d["y"]), d["slot_to"]]).buffer(d["dia"] / 2 + 0.001)
        for lname, _ in LAYERS:
            for i in trees[lname].query(c, predicate="intersects").tolist():
                union(("drill", k), (lname, i))
    B = json.load(open(dump))
    sch = read_netlist(netfile)
    dtree = STRtree([Point(d["x"], d["y"]) for d in drills])
    root_names = collections.defaultdict(set)
    pads = []
    for fp in B["footprints"]:
        for p in fp["pads"]:
            key = f'{fp["ref"]}.{p["num"]}'
            pt = Point(p["pos"][0], -p["pos"][1])
            nodes = []
            for l in [l for l in p["layers"] if l in trees]:
                hit = trees[l].query(pt, predicate="intersects").tolist()
                if not hit:
                    bb = p["bbox"]
                    hit = [i for i in trees[l].query(box(bb[0], -bb[3], bb[2], -bb[1]), predicate="intersects").tolist()
                           if prims[l][i]["kind"] == "flash"]
                nodes += [(l, i) for i in hit]
            if p["drill"][0] > 0:
                nodes += [("drill", i) for i in dtree.query(pt.buffer(0.02), predicate="intersects").tolist()]
            if not nodes:
                continue
            for n in nodes[1:]:
                union(nodes[0], n)
            name = sch.get(key, "")
            root_names[find(nodes[0])].add(name if name else f"(no net {key})")
            pads.append({"ref": fp["ref"], "num": p["num"], "value": fp["value"], "net": name, "pos": p["pos"], "node": nodes[0],
                         "smd": p["drill"][0] == 0, "size": p["size"], "bbox": p["bbox"], "layers": p["layers"],
                         "fpid": fp["fpid"], "rot": fp["rot"], "pinfunc": p["pinfunc"]})
    final = collections.defaultdict(set)
    for r, names in root_names.items():
        final[find(r)] |= names
    for lname, _ in LAYERS:
        for i, p in enumerate(prims[lname]):
            r = find((lname, i))
            p["root"] = r
            p["net"] = "|".join(sorted(final.get(r, {""})))
    for k, d in enumerate(drills):
        d["net"] = "|".join(sorted(final.get(find(("drill", k)), {""})))
    for p in pads:
        p["root"] = find(p["node"])
    return {"prims": prims, "drills": drills, "pads": pads, "board": B}
