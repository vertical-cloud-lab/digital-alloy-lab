"""Compare two board_dump.py JSON files object by object and print every difference (round 6 board review, item 6).

    python3 diff_boards.py OLD.json NEW.json [OUT.json]
"""
from __future__ import annotations

import json
import sys
from collections import Counter

from shapely.geometry import Polygon
from shapely.ops import unary_union

old, new = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
res = {}
R = lambda v: round(v, 4)


def fpmap(d):
    return {f["ref"]: f for f in d["footprints"]}


fo, fn = fpmap(old), fpmap(new)
res["footprints_removed"] = sorted(set(fo) - set(fn))
res["footprints_added"] = sorted(set(fn) - set(fo))
print("footprints removed:", res["footprints_removed"])
print("footprints added:  ", res["footprints_added"])

changed = {}
for ref in sorted(set(fo) & set(fn)):
    a, b = fo[ref], fn[ref]
    ch = {}
    for k in ("lib", "value", "x", "y", "rot", "layer", "attr", "dnp", "locked"):
        if a[k] != b[k]:
            ch[k] = [a[k], b[k]]
    pa = {(p["num"], R(p["x"]), R(p["y"])): p for p in a["pads"]}
    pb = {(p["num"], R(p["x"]), R(p["y"])): p for p in b["pads"]}
    if set(pa) != set(pb):
        ch["pads_moved_or_renumbered"] = {"only_old": sorted(map(str, set(pa) - set(pb))), "only_new": sorted(map(str, set(pb) - set(pa)))}
    for k in set(pa) & set(pb):
        for key in ("type", "shape", "w", "h", "rot", "layers", "net", "drill", "solder_mask_margin", "solder_paste_margin",
                    "solder_paste_margin_ratio", "roundrect_rratio", "zone_connect", "thermal_bridge_width", "thermal_gap", "clearance"):
            if pa[k].get(key) != pb[k].get(key):
                ch.setdefault("pad_changes", []).append([k[0], key, pa[k].get(key), pb[k].get(key)])
    ta = {t["prop"]: t for t in a["texts"]}
    tb = {t["prop"]: t for t in b["texts"]}
    for k in sorted(set(ta) | set(tb)):
        x, y = ta.get(k), tb.get(k)
        if x is None or y is None:
            ch.setdefault("text_changes", []).append([k, "present", x is not None, y is not None])
            continue
        for key in ("text", "x", "y", "rot", "layer", "h", "w", "thickness", "hidden"):
            vx, vy = x.get(key), y.get(key)
            if isinstance(vx, float) and isinstance(vy, float):
                if abs(vx - vy) > 1e-4:
                    ch.setdefault("text_changes", []).append([k, key, R(vx), R(vy)])
            elif vx != vy:
                ch.setdefault("text_changes", []).append([k, key, vx, vy])
    ga = Counter(json.dumps(g, sort_keys=True) for g in a["graphics"])
    gb = Counter(json.dumps(g, sort_keys=True) for g in b["graphics"])
    if ga != gb:
        ch["graphics"] = {"only_old": sum((ga - gb).values()), "only_new": sum((gb - ga).values())}
    if a["models"] != b["models"]:
        ch["models"] = [a["models"], b["models"]]
    pr = {k: [a["props"].get(k), b["props"].get(k)] for k in set(a["props"]) | set(b["props"]) if a["props"].get(k) != b["props"].get(k)}
    if pr:
        ch["props"] = pr
    if ch:
        changed[ref] = ch
res["footprints_changed"] = changed
print(f"\nfootprints changed: {len(changed)} of {len(set(fo) & set(fn))} common")
for ref, ch in changed.items():
    keys = {k: (v if k not in ("graphics",) else v) for k, v in ch.items()}
    s = json.dumps(keys)
    print(" ", ref, s if len(s) < 700 else s[:700] + " ...")


def segkey(d, s):
    a, b = (R(s["x1"]), R(s["y1"])), (R(s["x2"]), R(s["y2"]))
    return (s["layer"], min(a, b), max(a, b), s["w"], d["nets"][str(s["net"])])


def viakey(d, v):
    return (R(v["x"]), R(v["y"]), v["size"], v["drill"], tuple(v["layers"]), d["nets"][str(v["net"])], json.dumps(v.get("tenting")), v.get("locked"))


sa, sb = Counter(segkey(old, s) for s in old["segments"]), Counter(segkey(new, s) for s in new["segments"])
va, vb = Counter(viakey(old, v) for v in old["vias"]), Counter(viakey(new, v) for v in new["vias"])
res["segments"] = {"old": sum(sa.values()), "new": sum(sb.values()), "common": sum((sa & sb).values()),
                   "only_old": sorted(map(list, (sa - sb).elements())), "only_new": sorted(map(list, (sb - sa).elements()))}
res["vias"] = {"old": sum(va.values()), "new": sum(vb.values()), "common": sum((va & vb).values()),
               "only_old": sorted(map(list, (va - vb).elements())), "only_new": sorted(map(list, (vb - va).elements()))}
print(f"\nsegments: old {sum(sa.values())}, new {sum(sb.values())}, identical {sum((sa & sb).values())}; "
      f"only old {sum((sa - sb).values())}, only new {sum((sb - sa).values())}")
nets_touched = Counter()
for k in (sa - sb).elements():
    nets_touched[("old", k[4], k[0])] += 1
for k in (sb - sa).elements():
    nets_touched[("new", k[4], k[0])] += 1
for k, n in sorted(nets_touched.items()):
    print("   ", k, n)
print(f"vias: old {sum(va.values())}, new {sum(vb.values())}, identical {sum((va & vb).values())}")
for k in (va - vb).elements():
    print("    only old:", k)
for k in (vb - va).elements():
    print("    only new:", k)


def poly(ptsl):
    p = [q for q in ptsl if isinstance(q, list)]
    if len(p) < 3:
        return Polygon()
    g = Polygon(p)
    return g if g.is_valid else g.buffer(0)


def zkey(z):
    return (z["net_name"], tuple(z["layers"]), z.get("name", ""), json.dumps(z.get("keepout"), sort_keys=True))


def zmap(d):
    m = {}
    for z in d["zones"]:
        m.setdefault(zkey(z), []).append(z)
    return m


za, zb = zmap(old), zmap(new)
res["zones"] = []
print(f"\nzones: old {len(old['zones'])}, new {len(new['zones'])}")
for k in sorted(set(za) | set(zb), key=str):
    A, B = za.get(k, []), zb.get(k, [])
    if len(A) != len(B):
        print("   zone count differs", k, len(A), len(B))
        res["zones"].append({"zone": list(k), "count": [len(A), len(B)]})
        continue
    A = sorted(A, key=lambda z: json.dumps(z["outline"]))
    B = sorted(B, key=lambda z: json.dumps(z["outline"]))
    for a, b in zip(A, B):
        e = {"zone": list(k)}
        if a["outline"] != b["outline"]:
            e["outline_changed"] = True
        for key in ("priority", "connect_pads", "clearance", "min_thickness", "fill"):
            if a.get(key) != b.get(key):
                e[key] = [a.get(key), b.get(key)]
        for layer in sorted({f["layer"] for f in a["fills"]} | {f["layer"] for f in b["fills"]}):
            ga = unary_union([poly(f["pts"]) for f in a["fills"] if f["layer"] == layer])
            gb = unary_union([poly(f["pts"]) for f in b["fills"] if f["layer"] == layer])
            sd = ga.symmetric_difference(gb)
            if sd.area > 1e-4:
                bx = [round(v, 2) for v in sd.bounds]
                e.setdefault("fill_changes", []).append({"layer": layer, "old_area": round(ga.area, 3), "new_area": round(gb.area, 3),
                                                         "sym_diff_area": round(sd.area, 3), "bounds": bx})
        if len(e) > 1:
            res["zones"].append(e)
            print("  ", json.dumps(e))

ga = Counter(json.dumps(g, sort_keys=True) for g in old["graphics"])
gb = Counter(json.dumps(g, sort_keys=True) for g in new["graphics"])
res["board_graphics"] = {"only_old": [json.loads(x) for x in (ga - gb).elements()], "only_new": [json.loads(x) for x in (gb - ga).elements()]}
print(f"\nboard graphics: old {sum(ga.values())}, new {sum(gb.values())}, only old {sum((ga - gb).values())}, only new {sum((gb - ga).values())}")
for x in (ga - gb).elements():
    print("   only old:", x[:300])
for x in (gb - ga).elements():
    print("   only new:", x[:300])
ta = Counter(json.dumps(g, sort_keys=True) for g in old["texts"])
tb = Counter(json.dumps(g, sort_keys=True) for g in new["texts"])
res["board_texts"] = {"only_old": [json.loads(x) for x in (ta - tb).elements()], "only_new": [json.loads(x) for x in (tb - ta).elements()]}
print(f"board texts: old {sum(ta.values())}, new {sum(tb.values())}")
for x in (ta - tb).elements():
    print("   only old:", x[:300])
for x in (tb - ta).elements():
    print("   only new:", x[:300])
na, nb = set(old["nets"].values()), set(new["nets"].values())
res["nets"] = {"removed": sorted(na - nb), "added": sorted(nb - na)}
print("nets removed:", sorted(na - nb), " added:", sorted(nb - na))
for key in ("version", "generator_version", "thickness", "layers", "setup"):
    if old.get(key) != new.get(key):
        print("differs:", key, old.get(key), new.get(key))
        res[key] = [old.get(key), new.get(key)]
if len(sys.argv) > 3:
    json.dump(res, open(sys.argv[3], "w"), indent=1)
