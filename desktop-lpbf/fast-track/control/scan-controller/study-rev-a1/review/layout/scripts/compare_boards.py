#!/usr/bin/env python3
"""Every difference between two board dumps (dump_board.py): footprints, pads, vias, tracks, zones, drawings.

    python3 compare_boards.py revA.json round2.json out.json
"""
import collections
import json
import math
import sys

A = json.load(open(sys.argv[1]))
B = json.load(open(sys.argv[2]))
out = {"a": A["file"].split("/")[-1], "b": B["file"].split("/")[-1]}

# ---- footprints and pads
fa = {f["ref"]: f for f in A["footprints"]}
fb = {f["ref"]: f for f in B["footprints"]}
out["footprints_only_a"] = sorted(set(fa) - set(fb))
out["footprints_only_b"] = sorted(set(fb) - set(fa))
fdiff, pdiff = [], []
for r in sorted(set(fa) & set(fb)):
    x, y = fa[r], fb[r]
    for k in ("value", "fpid", "pos", "rot", "layer", "attr", "dnp", "locked", "fields"):
        if x[k] != y[k]:
            if k == "fields":
                ch = {n: [x[k].get(n), y[k].get(n)] for n in set(x[k]) | set(y[k]) if x[k].get(n) != y[k].get(n)}
                fdiff.append({"ref": r, "what": "fields", "change": ch})
            else:
                fdiff.append({"ref": r, "what": k, "a": x[k], "b": y[k]})
    pa = collections.defaultdict(list)
    pb = collections.defaultdict(list)
    for p in x["pads"]:
        pa[p["num"]].append(p)
    for p in y["pads"]:
        pb[p["num"]].append(p)
    for n in sorted(set(pa) | set(pb)):
        la, lb = pa.get(n, []), pb.get(n, [])
        if len(la) != len(lb):
            pdiff.append({"ref": r, "pad": n, "what": "count", "a": len(la), "b": len(lb)})
            continue
        la = sorted(la, key=lambda p: p["pos"])
        lb = sorted(lb, key=lambda p: p["pos"])
        for p, q in zip(la, lb):
            for k in ("net", "pos", "size", "drill", "shape", "attrib", "rot", "layers", "rratio", "zone_conn",
                      "mask_margin", "paste_margin", "pinfunc", "pintype"):
                if p[k] != q[k]:
                    pdiff.append({"ref": r, "pad": n, "what": k, "a": p[k], "b": q[k], "net": p["net"], "at": p["pos"]})
    ga = sorted(json.dumps(g, sort_keys=True) for g in x["graphics"])
    gb = sorted(json.dumps(g, sort_keys=True) for g in y["graphics"])
    if ga != gb:
        fdiff.append({"ref": r, "what": "graphics", "only_a": len(set(ga) - set(gb)), "only_b": len(set(gb) - set(ga))})
out["footprint_diffs"] = fdiff
out["pad_diffs"] = pdiff

# ---- vias: exact matches first, then nearest same-net pairing
def vkey(v):
    return (v["net"], v["pos"][0], v["pos"][1], v["dia"], v["drill"])

va = collections.Counter(vkey(v) for v in A["vias"])
vb = collections.Counter(vkey(v) for v in B["vias"])
same = va & vb
only_a = list((va - same).elements())
only_b = list((vb - same).elements())
moved, used = [], set()
for a in only_a:
    best = None
    for i, b in enumerate(only_b):
        if i in used or b[0] != a[0]:
            continue
        d = math.hypot(a[1] - b[1], a[2] - b[2])
        if best is None or d < best[0]:
            best = (d, i)
    if best and best[0] < 3.0:
        used.add(best[1])
        b = only_b[best[1]]
        moved.append({"net": a[0], "from": [a[1], a[2]], "to": [b[1], b[2]], "dist": round(best[0], 3),
                      "dia": [a[3], b[3]], "drill": [a[4], b[4]]})
    else:
        moved.append({"net": a[0], "from": [a[1], a[2]], "to": None, "dia": [a[3], None], "drill": [a[4], None]})
added = [only_b[i] for i in range(len(only_b)) if i not in used]
out["vias"] = {"a": len(A["vias"]), "b": len(B["vias"]), "unchanged": sum(same.values()),
               "moved": [m for m in moved if m["to"]], "removed": [m for m in moved if not m["to"]],
               "added": [{"net": v[0], "at": [v[1], v[2]], "dia": v[3], "drill": v[4]} for v in added]}

# ---- tracks: identical segments (either direction), then per-net length and layer
def tkey(t):
    s, e = tuple(t["start"]), tuple(t["end"])
    if e < s:
        s, e = e, s
    return (t["net"], t["layer"], s, e, t["width"], t["cls"])

ta = collections.Counter(tkey(t) for t in A["tracks"])
tb = collections.Counter(tkey(t) for t in B["tracks"])
tsame = ta & tb
ra = list((ta - tsame).elements())
rb = list((tb - tsame).elements())

def length(k):
    return math.hypot(k[2][0] - k[3][0], k[2][1] - k[3][1])

per = collections.defaultdict(lambda: {"removed": 0, "added": 0, "removed_len": 0.0, "added_len": 0.0,
                                       "a_len": 0.0, "b_len": 0.0, "a_layers": set(), "b_layers": set(),
                                       "a_minw": 9, "b_minw": 9})
for k in ta.elements():
    per[k[0]]["a_len"] += length(k); per[k[0]]["a_layers"].add(k[1]); per[k[0]]["a_minw"] = min(per[k[0]]["a_minw"], k[4])
for k in tb.elements():
    per[k[0]]["b_len"] += length(k); per[k[0]]["b_layers"].add(k[1]); per[k[0]]["b_minw"] = min(per[k[0]]["b_minw"], k[4])
for k in ra:
    per[k[0]]["removed"] += 1; per[k[0]]["removed_len"] += length(k)
for k in rb:
    per[k[0]]["added"] += 1; per[k[0]]["added_len"] += length(k)
nets = {}
for n, d in sorted(per.items()):
    if d["removed"] or d["added"]:
        nets[n] = {"removed": d["removed"], "added": d["added"], "removed_len": round(d["removed_len"], 3),
                   "added_len": round(d["added_len"], 3), "a_len": round(d["a_len"], 3), "b_len": round(d["b_len"], 3),
                   "a_layers": sorted(d["a_layers"]), "b_layers": sorted(d["b_layers"]),
                   "a_minw": d["a_minw"], "b_minw": d["b_minw"]}
out["tracks"] = {"a": len(A["tracks"]), "b": len(B["tracks"]), "unchanged": sum(tsame.values()),
                 "removed": len(ra), "added": len(rb), "nets_changed": nets,
                 "added_widths": dict(collections.Counter(k[4] for k in rb)),
                 "removed_widths": dict(collections.Counter(k[4] for k in ra)),
                 "added_layers": dict(collections.Counter(k[1] for k in rb)),
                 "removed_layers": dict(collections.Counter(k[1] for k in ra)),
                 "added_list": [{"net": k[0], "layer": k[1], "s": k[2], "e": k[3], "w": k[4]} for k in rb],
                 "removed_list": [{"net": k[0], "layer": k[1], "s": k[2], "e": k[3], "w": k[4]} for k in ra]}

# ---- zones
def area(poly):
    def ring(r):
        return abs(sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1] for i in range(len(r)))) / 2
    return ring(poly["outer"]) - sum(ring(h) for h in poly["holes"])

def zsig(z):
    return (z["net"], tuple(z["layers"]), json.dumps(z["outline"]))

za = {zsig(z): z for z in A["zones"]}
zb = {zsig(z): z for z in B["zones"]}
zd = []
for k in sorted(set(za) | set(zb), key=str):
    x, y = za.get(k), zb.get(k)
    if not x or not y:
        zd.append({"net": k[0], "layers": k[1], "what": "only in a" if x else "only in b"})
        continue
    for f in ("name", "priority", "min_thickness", "clearance", "pad_conn", "thermal_gap", "thermal_spoke",
              "is_rule_area", "island_mode", "min_island_area"):
        if x[f] != y[f]:
            zd.append({"net": k[0], "layers": k[1], "what": f, "a": x[f], "b": y[f]})
    for l in sorted(set(x["filled"]) | set(y["filled"])):
        aa = sum(area(p) for p in x["filled"].get(l, []))
        ab = sum(area(p) for p in y["filled"].get(l, []))
        na, nb = len(x["filled"].get(l, [])), len(y["filled"].get(l, []))
        ha = sum(len(p["holes"]) for p in x["filled"].get(l, []))
        hb = sum(len(p["holes"]) for p in y["filled"].get(l, []))
        if abs(aa - ab) > 0.01 or na != nb or ha != hb:
            zd.append({"net": k[0], "layer": l, "what": "fill", "area_a": round(aa, 2), "area_b": round(ab, 2),
                       "islands_a": na, "islands_b": nb, "holes_a": ha, "holes_b": hb})
out["zones"] = {"a": len(A["zones"]), "b": len(B["zones"]), "diffs": zd}

# ---- drawings
da = collections.Counter(json.dumps(g, sort_keys=True) for g in A["drawings"])
db = collections.Counter(json.dumps(g, sort_keys=True) for g in B["drawings"])
out["drawings"] = {"only_a": [json.loads(s) for s in (da - db).elements()],
                   "only_b": [json.loads(s) for s in (db - da).elements()]}
out["settings"] = {k: [A["settings"][k], B["settings"][k]] for k in A["settings"] if A["settings"][k] != B["settings"][k]}
out["edge_bbox"] = [A["edge_bbox"], B["edge_bbox"]]
json.dump(out, open(sys.argv[3], "w"), indent=1)

print("footprints only a/b:", out["footprints_only_a"], out["footprints_only_b"])
print("footprint diffs:", len(fdiff), collections.Counter(d["what"] for d in fdiff))
for d in fdiff[:40]:
    print("  ", json.dumps(d)[:300])
print("pad diffs:", len(pdiff), collections.Counter((d["ref"], d["what"]) for d in pdiff))
print("vias: a %d b %d unchanged %d moved %d removed %d added %d" % (
    out["vias"]["a"], out["vias"]["b"], out["vias"]["unchanged"], len(out["vias"]["moved"]),
    len(out["vias"]["removed"]), len(out["vias"]["added"])))
md = sorted(m["dist"] for m in out["vias"]["moved"])
if md:
    print("  move distance min/median/max:", md[0], md[len(md) // 2], md[-1])
print("  via size changes:", collections.Counter((tuple(m["dia"]), tuple(m["drill"])) for m in out["vias"]["moved"]))
print("  added:", out["vias"]["added"])
print("  removed:", out["vias"]["removed"])
print("tracks: a %d b %d unchanged %d removed %d added %d; nets changed %d" % (
    out["tracks"]["a"], out["tracks"]["b"], out["tracks"]["unchanged"], out["tracks"]["removed"],
    out["tracks"]["added"], len(nets)))
print("  added widths", out["tracks"]["added_widths"], "removed widths", out["tracks"]["removed_widths"])
print("  added layers", out["tracks"]["added_layers"], "removed layers", out["tracks"]["removed_layers"])
print("zones:", json.dumps(zd)[:3000])
print("drawings only a:", out["drawings"]["only_a"])
print("drawings only b:", out["drawings"]["only_b"])
print("settings:", out["settings"])
