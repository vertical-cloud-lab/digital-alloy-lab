#!/usr/bin/python3
"""Diff two board dumps. Usage: diff_board.py a.json b.json"""
import json
import sys

a = json.load(open(sys.argv[1]))
b = json.load(open(sys.argv[2]))


def key(x):
    return json.dumps(x, sort_keys=True)


print("== settings ==")
for k in sorted(set(a["settings"]) | set(b["settings"])):
    if a["settings"].get(k) != b["settings"].get(k):
        print("  ", k, a["settings"].get(k), "->", b["settings"].get(k))

print("== nets ==")
print("  only in A:", sorted(set(a["nets"]) - set(b["nets"])))
print("  only in B:", sorted(set(b["nets"]) - set(a["nets"])))

print("== footprints ==")
fa, fb = a["footprints"], b["footprints"]
print("  only in A:", sorted(set(fa) - set(fb)))
print("  only in B:", sorted(set(fb) - set(fa)))
for r in sorted(set(fa) & set(fb)):
    x, y = fa[r], fb[r]
    diffs = []
    for k in ("value", "fpid", "pos", "rot", "layer", "dnp", "exclude_bom", "exclude_pos", "attrs"):
        if x[k] != y[k]:
            diffs.append(f"{k}: {x[k]} -> {y[k]}")
    if key(x["pads"]) != key(y["pads"]):
        px = {(p["num"], tuple(p["pos"])): p for p in x["pads"]}
        py = {(p["num"], tuple(p["pos"])): p for p in y["pads"]}
        if len(x["pads"]) != len(y["pads"]):
            diffs.append(f"pad count {len(x['pads'])} -> {len(y['pads'])}")
        for p, q in zip(x["pads"], y["pads"]):
            for k in p:
                if p[k] != q[k]:
                    diffs.append(f"pad {p['num']} {k}: {p[k]} -> {q[k]}")
    fx = {k: v for k, v in x["fields"].items()}
    fy = {k: v for k, v in y["fields"].items()}
    for k in sorted(set(fx) | set(fy)):
        if fx.get(k) != fy.get(k):
            diffs.append(f"field {k}: {fx.get(k)!r} -> {fy.get(k)!r}")
    if diffs:
        print("  ", r, "; ".join(diffs[:14]), "..." if len(diffs) > 14 else "")

for kind in ("tracks", "vias", "zones", "rule_areas", "edge"):
    sa = {}
    for t in a[kind]:
        sa[key(t)] = sa.get(key(t), 0) + 1
    sb = {}
    for t in b[kind]:
        sb[key(t)] = sb.get(key(t), 0) + 1
    oa = [k for k in sa if sa[k] != sb.get(k, 0)]
    ob = [k for k in sb if sb[k] != sa.get(k, 0)]
    print(f"== {kind} == A {len(a[kind])} B {len(b[kind])}; removed {len(oa)}, added {len(ob)}")
    lim = 80 if kind in ("tracks", "vias") else 40
    for k in sorted(oa)[:lim]:
        s = k if len(k) < 400 else k[:400] + "..."
        print("   -", s, f"x{sa[k]}" if sa[k] > 1 or sb.get(k, 0) else "")
    for k in sorted(ob)[:lim]:
        s = k if len(k) < 400 else k[:400] + "..."
        print("   +", s, f"x{sb[k]}" if sb[k] > 1 or sa.get(k, 0) else "")

print("== drawings by layer ==")
from collections import Counter
ca = Counter((g["layer"], g["cls"]) for g in a["drawings"])
cb = Counter((g["layer"], g["cls"]) for g in b["drawings"])
for k in sorted(set(ca) | set(cb)):
    if ca[k] != cb[k]:
        print("  ", k, ca[k], "->", cb[k])
# non-silk drawings differences in detail
sa = Counter(key(g) for g in a["drawings"] if "Silk" not in g["layer"])
sb = Counter(key(g) for g in b["drawings"] if "Silk" not in g["layer"])
for k in sorted(set(sa) | set(sb)):
    if sa[k] != sb[k]:
        print("   non-silk:", "-" if sa[k] > sb[k] else "+", k[:300])
