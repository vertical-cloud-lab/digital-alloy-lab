"""The zip's two Excellon drill files against the holes the board file asks for (this review's own reader).

    python3 -I drill_check.py ZIP_DIR DUMP.json
"""
import collections
import json
import math
import re
import sys
from pathlib import Path

zdir, dump = Path(sys.argv[1]), sys.argv[2]
d = json.load(open(dump))


def excellon(path):
    tools, hits, cur, metric = {}, [], None, True
    for line in open(path):
        line = line.strip()
        m = re.match(r"T(\d+)C([\d.]+)", line)
        if m:
            tools[int(m.group(1))] = float(m.group(2)); continue
        if line.startswith("INCH"):
            metric = False
        m = re.fullmatch(r"T(\d+)", line)
        if m:
            cur = int(m.group(1)); continue
        m = re.match(r"X(-?[\d.]+)Y(-?[\d.]+)(?:G85X(-?[\d.]+)Y(-?[\d.]+))?", line)
        if m and cur:
            x, y = float(m.group(1)), -float(m.group(2))
            slot = (float(m.group(3)), -float(m.group(4))) if m.group(3) else None
            hits.append((round(x, 3), round(y, 3), tools[cur], slot))
    return tools, hits, metric


pth_t, pth, m1 = excellon(next(zdir.glob("*-PTH.drl")))
npth_t, npth, m2 = excellon(next(zdir.glob("*-NPTH.drl")))
print("PTH file: metric", m1, "tools", pth_t, "hits", len(pth))
print("NPTH file: metric", m2, "tools", npth_t, "hits", len(npth))
print("PTH hits by size:", dict(sorted(collections.Counter(h[2] for h in pth).items())))
print("slots in PTH:", sum(1 for h in pth if h[3]), "; slots in NPTH:", sum(1 for h in npth if h[3]))
want = []
for v in d["vias"]:
    want.append((round(v["x"], 3), round(v["y"], 3), v["drill"], "via", None))
for f in d["footprints"]:
    for p in f["pads"]:
        if p["type"] in ("thru_hole", "np_thru_hole") and p.get("drill"):
            dr = p["drill"]
            want.append((round(p["x"], 3), round(p["y"], 3), dr[0] if dr[0] == dr[1] else tuple(dr), f"{f['ref']}.{p['num']}" + (" NPTH" if p["type"] == "np_thru_hole" else ""), p["type"]))
print("board asks for", len(want), "holes:", dict(sorted(collections.Counter(str(w[2]) for w in want).items())))
have = {(h[0], h[1]): h for h in pth + npth}
miss, wrong = [], []
for x, y, dr, who, typ in want:
    h = have.get((x, y))
    if h is None:
        near = min(have, key=lambda k: math.hypot(k[0] - x, k[1] - y))
        if math.hypot(near[0] - x, near[1] - y) < 0.6:
            h = have[near]
        else:
            miss.append((x, y, dr, who)); continue
    size = dr if not isinstance(dr, tuple) else min(dr)
    if abs(h[2] - size) > 1e-6:
        wrong.append((x, y, dr, who, h[2], h[3]))
print("holes the board asks for that are missing from the drill files:", miss)
print("holes with another size in the drill files:", wrong[:20])
print("drill hits with no hole in the board file:", len(pth) + len(npth) - len(want) + len(miss))
print("oval (slot) holes asked for:", [(w[3], w[2]) for w in want if isinstance(w[2], tuple)])
# hole-to-hole spacing (wall to wall), all holes
allh = [(h[0], h[1], h[2]) for h in pth + npth if not h[3]]
best = []
for i in range(len(allh)):
    for j in range(i + 1, len(allh)):
        dd = math.hypot(allh[i][0] - allh[j][0], allh[i][1] - allh[j][1]) - (allh[i][2] + allh[j][2]) / 2
        if dd < 0.5:
            best.append((round(dd, 3), allh[i], allh[j]))
print("closest hole walls (under 0.5 mm; JLCPCB: via to via 0.2 mm, pad hole to pad hole 0.45 mm):", sorted(best)[:10])
# through-hole parts: hole, pad, annular ring
print("\nthrough-hole pads of fitted parts: part, pin count, hole, pad, ring")
seen = set()
for f in d["footprints"]:
    for p in f["pads"]:
        if p["type"] == "thru_hole" and not f["ref"].startswith("MH"):
            key = (f["ref"], str(p["drill"]), p["w"], p["h"], p["shape"])
            if key not in seen:
                seen.add(key)
                n = sum(1 for q in f["pads"] if q["type"] == "thru_hole" and q["drill"] == p["drill"] and q["w"] == p["w"])
                dr = p["drill"]
                print(f"   {f['ref']:4} {'(not fitted)' if f['dnp'] else '':12} {n:3} x hole {dr[0]}{'x' + str(dr[1]) if dr[0] != dr[1] else ''} pad {p['w']}x{p['h']} {p['shape']:9} ring {(min(p['w'], p['h']) - min(dr)) / 2:.2f}  {f['lib'].split(':')[-1][:60]}")
