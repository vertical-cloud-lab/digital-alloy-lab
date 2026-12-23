"""Step 2: place JLC's own footprint (EasyEDA library, per BOM LCSC part) at every CPL row and see
where each JLC pad lands on the released F_Cu pads.

Four conventions are tried:  sign = +1 (CPL rotation CCW seen from the top, y up) or -1 (CW),
origin = 'head' (EasyEDA footprint origin head.x/head.y) or 'bbox' (center of the pads' bounding box).

Output: out/landing_<sign>_<origin>.json and a summary table on stdout.
"""
import json
import math
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plib  # noqa: E402
from shapely import wkt as swkt  # noqa: E402
from shapely.strtree import STRtree  # noqa: E402
from shapely.geometry import Point  # noqa: E402

pads = json.load(open(plib.OUT + "/out/pads.json"))
for p in pads:
    p["poly"] = swkt.loads(p["wkt"])
tree = STRtree([p["poly"] for p in pads])

cpl = plib.read_cpl()
bom = plib.read_bom()
assert len(cpl) == 190, len(cpl)
assert all(r["layer"] == "Top" for r in cpl)
assert set(r["ref"] for r in cpl) == set(bom), (set(r["ref"] for r in cpl) ^ set(bom))

fpcache = {}


def jlc_fp(lcsc):
    if lcsc not in fpcache:
        fpcache[lcsc] = plib.easyeda_footprint(lcsc)
    return fpcache[lcsc]


def land(row, sign, origin):
    lcsc = bom[row["ref"]]["lcsc"]
    fp = jlc_fp(lcsc)
    ox, oy = (0.0, 0.0) if origin == "head" else fp["bbox_center"]
    res = []
    for jp in fp["pads"]:
        if jp["layer"] not in ("1", "11"):
            continue
        poly = plib.affinity.translate(jp["poly"], -ox, -oy)
        cx, cy = jp["cx"] - ox, jp["cy"] - oy
        P = plib.place_poly(poly, row["x"], row["y"], row["rot"], sign)
        X, Y = plib.place(cx, cy, row["x"], row["y"], row["rot"], sign)
        c = Point(X, Y)
        hit = None
        best = None
        for j in tree.query(P):
            gp = pads[j]
            inter = gp["poly"].intersection(P).area
            if best is None or inter > best[0]:
                best = (inter, j)
            if gp["poly"].contains(c):
                hit = j
        if hit is None and best is not None and best[0] > 0:
            hit_ov = best[1]
        else:
            hit_ov = hit
        rec = dict(jpad=jp["num"], X=X, Y=Y, layer=jp["layer"])
        if hit is not None:
            g = pads[hit]
            gx, gy = g["poly"].centroid.x, g["poly"].centroid.y
            rec.update(on_ref=g["ref"], on_pad=g["pad"], on_net=g["net"], on_func=g["function"],
                       d=math.hypot(X - gx, Y - gy),
                       overlap=g["poly"].intersection(P).area / max(P.area, 1e-9))
        else:
            rec.update(on_ref=None, on_pad=None, near=(pads[hit_ov]["ref"], pads[hit_ov]["pad"]) if hit_ov is not None else None)
        res.append(rec)
    return res


def summarize(sign, origin, verbose=False):
    out = {}
    stats = Counter()
    for row in cpl:
        res = land(row, sign, origin)
        ref = row["ref"]
        own = [r for r in res if r["on_ref"] == ref]
        all_own = len(own) == len(res)
        # every own copper pad covered (pads present in JLC footprint)?
        ourpads = {(p["pad"]) for p in pads if p["ref"] == ref}
        covered = {r["on_pad"] for r in own}
        num_match = all(r["on_pad"] == r["jpad"] for r in own) and all_own
        out[ref] = dict(row=row, res=res, all_own=all_own, num_match=num_match,
                        uncovered=sorted(ourpads - covered))
        stats["parts"] += 1
        stats["jpads"] += len(res)
        stats["jpads_on_own"] += len(own)
        stats["parts_all_own"] += all_own
        stats["parts_num_match"] += num_match
    return out, stats


if __name__ == "__main__":
    allres = {}
    for sign in (+1, -1):
        for origin in ("head", "bbox"):
            out, st = summarize(sign, origin)
            allres[(sign, origin)] = out
            print(f"sign={sign:+d} origin={origin}: {dict(st)}")
            fails = [r for r, v in out.items() if not v["all_own"]]
            print("   parts with a JLC pad off their own pads:", fails)
            json.dump({k: dict(row=v["row"], res=v["res"], all_own=v["all_own"], num_match=v["num_match"],
                               uncovered=v["uncovered"]) for k, v in out.items()},
                      open(plib.OUT + f"/out/landing_{'ccw' if sign > 0 else 'cw'}_{origin}.json", "w"), indent=0)
