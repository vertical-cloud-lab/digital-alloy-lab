"""Hole patterns that almost match. For every pair of hole groups in different made pieces with the same screw size, one
tapped and one clear (or counterbored or countersunk), and the same number of holes (2 or more), compare the sorted lists of
hole-to-hole distances: the same whatever frame each piece is drawn in. Equal lists (within 0.05 mm) are a possible mate;
lists that differ by 0.05 to 6 mm are printed as near misses to be read by a person, since most are different joints.
Usage: patterns.py <fab/out/pieces.json>  ->  patterns.json"""
import json, math, sys, pathlib, itertools, re
p = json.load(open(sys.argv[1])); p = p.get("pieces", p)
L = p if isinstance(p, list) else list(p.values())
G = []
for x in L:
    for h in x.get("holes", []):
        pts = h["pts"]
        if len(pts) < 2:
            continue
        d = sorted(round(math.dist(a, b), 3) for a, b in itertools.combinations(pts, 2))
        G.append(dict(pid=x["pid"], id=h["id"], size=h["size"], kind=h["kind"], n=len(pts), d=d, callout=h["callout"]))
tapk = lambda k: "tap" in k
near, same = [], 0
for a, b in itertools.combinations(G, 2):
    if a["pid"] == b["pid"] or a["size"] != b["size"] or a["n"] != b["n"] or tapk(a["kind"]) == tapk(b["kind"]):
        continue
    if not re.match(r"M\d", a["size"]):
        continue
    dev = max(abs(u - v) for u, v in zip(a["d"], b["d"]))
    if dev <= 0.05:
        same += 1
    elif dev <= 6.0:
        near.append(dict(a=a["pid"] + " " + a["id"], b=b["pid"] + " " + b["id"], size=a["size"], n=a["n"], dev_mm=round(dev, 2),
                         a_d=a["d"][:6], b_d=b["d"][:6], a_callout=a["callout"][:150], b_callout=b["callout"][:150]))
near.sort(key=lambda r: r["dev_mm"])
json.dump(dict(groups=len(G), same_pattern_pairs=same, near_misses=near), open(pathlib.Path(__file__).with_suffix(".json"), "w"), indent=1)
print("groups", len(G), "same-pattern pairs", same, "near misses", len(near))
for r in near:
    print(r["a"], "|", r["b"], r["size"], "n", r["n"], "dev", r["dev_mm"], r["a_d"][:3], r["b_d"][:3])
    print("      ", r["a_callout"][:120]); print("      ", r["b_callout"][:120])
