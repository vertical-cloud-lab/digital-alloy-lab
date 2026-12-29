#!/usr/bin/env python3
"""Track corners sharper than 90 degrees that no via or pad covers ("acid traps"), from dump_board.py's JSON.

    python3 sharp_corners.py <name>=<dump.json> [<name>=<dump.json> ...] <out.json>

A corner is two track segments of one net on one layer that share an end point and leave it less than 89 degrees
apart. It is not counted when the point lies inside a via's ring, a through-hole pad, or a surface-mount pad on the
same layer, where the copper fills the pocket. A segment lying on top of another (0 degrees) is listed apart: it adds
no pocket.

A branch is a track whose end lies on the middle of another track of its net (not at either of its ends) and leaves
it at less than 89 degrees on one side. It makes the same kind of pocket and is counted apart ("branches"), with the
same rule for points that a via or pad covers. KiCad 9's own track-angle rule (scripts/track_angle.kicad_dru, run by
jlc_drc.py) counts corners and branches together, covered or not, and is this script's second way.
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
    # branches: an end that lands on the middle of another segment of its net
    segs = collections.defaultdict(list)
    for t in b["tracks"]:
        segs[(t["layer"], t["net"])].append(t)
    branch = []
    for (layer, net), ts in segs.items():
        for t in ts:
            for e, o in ((t["start"], t["end"]), (t["end"], t["start"])):
                if covered(e[0], e[1], layer):
                    continue
                for u in ts:
                    if u is t:
                        continue
                    (ax, ay), (bx, by) = u["start"], u["end"]
                    L = math.hypot(bx - ax, by - ay)
                    if L < 1e-6:
                        continue
                    s_ = ((e[0] - ax) * (bx - ax) + (e[1] - ay) * (by - ay)) / L          # distance along u
                    d_ = abs((e[0] - ax) * (by - ay) - (e[1] - ay) * (bx - ax)) / L        # distance off u's center line
                    if d_ > 0.002 or s_ < 0.002 or s_ > L - 0.002:
                        continue                                                           # not on u's middle
                    v1 = (o[0] - e[0], o[1] - e[1])
                    n1 = math.hypot(*v1)
                    if n1 < 1e-6:
                        continue
                    c = abs(v1[0] * (bx - ax) + v1[1] * (by - ay)) / (n1 * L)
                    ang = math.degrees(math.acos(max(-1, min(1, c))))                      # the smaller of the two sides
                    if 1.0 <= ang < 89.0:
                        branch.append(dict(layer=layer, net=net, at=[round(e[0], 3), round(e[1], 3)], degrees=round(ang, 1),
                                           legs_mm=[round(n1, 3), round(min(s_, L - s_), 3)], width_mm=max(t["width"], u["width"])))
    branch.sort(key=lambda r: (r["layer"], r["degrees"]))
    sharp.sort(key=lambda r: (r["layer"], r["degrees"]))
    per = collections.Counter(r["layer"] for r in sharp)
    out[name] = dict(sharp_corners=len(sharp), per_layer=dict(per), under_60_degrees=sum(1 for r in sharp if r["degrees"] < 60),
                     segments_on_top_of_another=len(overlap), branches_under_89_degrees=len(branch),
                     branches_per_layer=dict(collections.Counter(r["layer"] for r in branch)), corners=sharp, overlaps=overlap, branches=branch)
    print(f"{name}: {len(sharp)} sharp corners {dict(per)}, {out[name]['under_60_degrees']} under 60 degrees; "
          f"{len(overlap)} segments on top of another; {len(branch)} sharp branches {out[name]['branches_per_layer']}")
json.dump(out, open(sys.argv[-1], "w"), indent=1)
