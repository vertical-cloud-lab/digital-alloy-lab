#!/usr/bin/env python3
"""The buck converter's nodes: how long each is, on which layers, and what lies under the switch node.

    buck_nodes.py name=<dump.json> ... <out.json>

For BUCK_SW, BUCK_FB, BUCK_BST, BUCK_RR, BUCK_RON and BUCK_EN: track length per layer and the number of vias. For
the switch node's copper on the top layer (its tracks and pads): the share that has the logic ground plane (In1)
under it. For each of the other nets' tracks on In2 or the bottom layer: the share over that plane, the area that
passes under the switch node, and whether the plane is between the two there.
"""
import json
import math
import sys

from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

NETS = ["BUCK_SW", "BUCK_FB", "BUCK_BST", "BUCK_RR", "BUCK_RON", "BUCK_EN"]


def measure(board):
    def fill(layer, net):
        polys = [Polygon(p["outer"], p.get("holes", [])).buffer(0)
                 for z in board["zones"] if z["net"] == net for p in z["filled"].get(layer, [])]
        return unary_union(polys)

    def tracks(net, layer):
        shapes = [LineString([t["start"], t["end"]]).buffer(t["width"] / 2, 16)
                  for t in board["tracks"] if t["net"] == net and t["layer"] == layer]
        return unary_union(shapes) if shapes else None

    plane = fill("In1.Cu", "GND")
    switch = unary_union([tracks("BUCK_SW", "F.Cu")] + [box(*p["bbox"]) for f in board["footprints"]
                                                         for p in f["pads"] if p["net"] == "BUCK_SW"])
    out = {"nets": {}, "switch_node_top_copper_mm2": round(switch.area, 2),
           "switch_node_share_over_ground_plane": round(switch.intersection(plane).area / switch.area, 3),
           "under_the_switch_node": {}}
    for net in NETS:
        length = {}
        for t in board["tracks"]:
            if t["net"] == net:
                length[t["layer"]] = length.get(t["layer"], 0) + math.dist(t["start"], t["end"])
        out["nets"][net] = {"track_mm": {k: round(v, 2) for k, v in sorted(length.items())},
                            "track_mm_total": round(sum(length.values()), 2),
                            "vias": sum(1 for v in board["vias"] if v["net"] == net),
                            "pads": sorted(f["ref"] + "." + p["num"] for f in board["footprints"]
                                           for p in f["pads"] if p["net"] == net and p["num"])}
        if net == "BUCK_SW":
            continue
        for layer in ("In2.Cu", "B.Cu"):
            shape = tracks(net, layer)
            if shape is None:
                continue
            under = shape.intersection(switch)
            out["under_the_switch_node"][f"{net} on {layer}"] = {
                "share_of_track_over_ground_plane": round(shape.intersection(plane).area / shape.area, 3),
                "area_under_switch_node_mm2": round(under.area, 3),
                "share_of_that_with_the_plane_between": round(under.intersection(plane).area / under.area, 3) if under.area > 0 else None}
    return out


def main():
    *boards, out = sys.argv[1:]
    result = {}
    for item in boards:
        name, path = item.split("=", 1)
        result[name] = measure(json.load(open(path)))
        r = result[name]
        print(name, "| switch node", r["nets"]["BUCK_SW"]["track_mm"], "vias", r["nets"]["BUCK_SW"]["vias"],
              "over plane", r["switch_node_share_over_ground_plane"],
              "| feedback", r["nets"]["BUCK_FB"]["track_mm_total"], "mm, vias", r["nets"]["BUCK_FB"]["vias"],
              "| bootstrap", r["nets"]["BUCK_BST"]["track_mm_total"], "mm")
    json.dump(result, open(out, "w"), indent=1)


if __name__ == "__main__":
    main()
