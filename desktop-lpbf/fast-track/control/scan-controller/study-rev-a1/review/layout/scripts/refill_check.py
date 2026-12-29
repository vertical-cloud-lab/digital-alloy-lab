#!/usr/bin/env python3
"""Are the pours in a board file up to date? Refill every pour with KiCad's own filler and compare with what was stored.

    python3 refill_check.py <board.kicad_pcb in a scratch folder> <out.json>

A board whose tracks or vias changed after its pours were last filled plots stale copper: the Gerbers then differ
from what KiCad's DRC judged. This reads the stored fill of every pour on every layer (area, outline count and a hash
of every point), refills, and reads again. It writes <board>_refilled.kicad_pcb next to the input, so give it a copy.
Run with the system python3 (pcbnew).
"""
import sys, json, hashlib
import pcbnew
src, out = sys.argv[1:3]
b = pcbnew.LoadBoard(src)
def fills(board):
    res = {}
    for z in board.Zones():
        if z.GetIsRuleArea():
            continue
        for lid in z.GetLayerSet().Seq():
            poly = z.GetFilledPolysList(lid)
            area = poly.Area() / 1e12
            n = poly.OutlineCount()
            # a hash of every vertex, to catch any change
            h = hashlib.sha256()
            pts = 0
            for i in range(n):
                o = poly.Outline(i)
                for k in range(o.PointCount()):
                    p = o.CPoint(k); h.update(f"{p.x},{p.y};".encode()); pts += 1
                for hh in range(poly.HoleCount(i)):
                    ho = poly.Hole(i, hh)
                    for k in range(ho.PointCount()):
                        p = ho.CPoint(k); h.update(f"{p.x},{p.y};".encode()); pts += 1
            res[f"{z.GetZoneName()}|{z.GetNetname()}|{board.GetLayerName(lid)}"] = (round(area, 4), n, pts, h.hexdigest()[:12])
    return res
before = fills(b)
filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
after = fills(b)
diff = {k: (before[k], after.get(k)) for k in before if before[k] != after.get(k)}
print(src.split('/')[-1], "zone layers:", len(before), "| changed by a refill:", len(diff))
tot_b = sum(v[0] for v in before.values()); tot_a = sum(v[0] for v in after.values())
print("   total pour area before", round(tot_b, 3), "mm2, after", round(tot_a, 3), "mm2")
worst = sorted(diff.items(), key=lambda kv: -abs(kv[1][0][0] - kv[1][1][0]))[:6]
for k, (x, y) in worst:
    print("   ", k, "area", x[0], "->", y[0], "outlines", x[1], "->", y[1], "points", x[2], "->", y[2])
json.dump({"zone_layers": len(before), "changed": len(diff), "area_before_mm2": round(tot_b, 4), "area_after_mm2": round(tot_a, 4),
           "largest_changes": [{"zone": k, "area_before": x[0], "area_after": y[0], "outlines": [x[1], y[1]]} for k, (x, y) in worst]}, open(out, "w"), indent=1)
pcbnew.SaveBoard(src.replace(".kicad_pcb", "_refilled.kicad_pcb"), b)
