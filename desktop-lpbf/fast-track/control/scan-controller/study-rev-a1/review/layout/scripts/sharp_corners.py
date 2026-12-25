#!/usr/bin/env python3
"""Track corners sharper than 90 degrees that no via or pad covers ("acid traps"), from dump_board.py's JSON.

    python3 sharp_corners.py <name>=<dump.json> [<name>=<dump.json> ...] <out.json>

A corner is two track segments of one net on one layer that share an end point and leave it less than 89 degrees
apart. It is not counted when the point lies inside a via's ring, a through-hole pad, or a surface-mount pad on the
same layer, where the copper fills the pocket. A segment lying on top of another (0 degrees) is listed apart: it adds
no pocket.
"""
import collections
import json
import math
import sys

out = {}
for arg in sys.argv[1:-1]:
    name, path = arg.split("=", 1)
    b = json.load(open(path))
    vias = [(v["pos"][0], v["pos"][1], v["dia"] / 2) for v in b["vias"]]
    pads = [(p["bbox"], set(p["layers"]), p["drill"][0] > 0) for f in b["footprints"] for p in f["pads"]]

    def covered(x, y, layer):
        if any(math.hypot(x - vx, y - vy) < r for vx, vy, r in vias):
            return True
        return any(bb[0] <= x <= bb[2] and bb[1] <= y <= bb[3] and (th or layer in ls) for bb, ls, th in pads)

    ends = collections.defaultdict(list)
    for t in b["tracks"]:
        for e, o in ((t["start"], t["end"]), (t["end"], t["start"])):
            ends[(t["layer"], t["net"], round(e[0], 3), round(e[1], 3))].append((o, e, t["width"]))
    sharp, overlap = [], []
    for (layer, net, x, y), lst in ends.items():
        if covered(x, y, layer):
            continue
        for i in range(len(lst)):
            for j in range(i + 1, len(lst)):
                (o1, e, w1), (o2, _, w2) = lst[i], lst[j]
                v1, v2 = (o1[0] - e[0], o1[1] - e[1]), (o2[0] - e[0], o2[1] - e[1])
                n1, n2 = math.hypot(*v1), math.hypot(*v2)
                if n1 < 1e-6 or n2 < 1e-6:
                    continue
                ang = math.degrees(math.acos(max(-1, min(1, (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)))))
                row = dict(layer=layer, net=net, at=[x, y], degrees=round(ang, 1), legs_mm=[round(n1, 3), round(n2, 3)],
                           width_mm=max(w1, w2))
                if ang < 1.0:
                    overlap.append(row)
                elif ang < 89.0:
                    sharp.append(row)
    sharp.sort(key=lambda r: (r["layer"], r["degrees"]))
    per = collections.Counter(r["layer"] for r in sharp)
    out[name] = dict(sharp_corners=len(sharp), per_layer=dict(per), under_60_degrees=sum(1 for r in sharp if r["degrees"] < 60),
                     segments_on_top_of_another=len(overlap), corners=sharp, overlaps=overlap)
    print(f"{name}: {len(sharp)} sharp corners {dict(per)}, {out[name]['under_60_degrees']} under 60 degrees; "
          f"{len(overlap)} segments on top of another")
json.dump(out, open(sys.argv[-1], "w"), indent=1)
