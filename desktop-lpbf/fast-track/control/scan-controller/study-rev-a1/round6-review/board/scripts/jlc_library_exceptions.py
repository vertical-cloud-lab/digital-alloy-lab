"""The rows that jlc_library_landing.py's strict test does not pass, pad by pad (this review's own code).

    python3 -I jlc_library_exceptions.py DUMP.json CPL.csv BOM.csv EASYEDA_DIR LANDING.json

The strict test wants every library pad to land on the board pad with the same number. It fails where JLCPCB's
library and the KiCad footprint number or draw a pad differently. This prints, for each such row, every library pad:
where it lands (placed by the library's canvas origin at the row's Mid X / Mid Y, turned by the row's rotation), the
board pad under it, both pads' names, and the net. A row is electrically right when each library pin's function
sits on the net the schematic means.
"""
import csv
import json
import math
import sys
from pathlib import Path

dump, cpl_f, bom_f, edir, landing = sys.argv[1:6]
d = json.load(open(dump))
fp = {f["ref"]: f for f in d["footprints"]}
U = 0.254
land = json.load(open(landing))
flagged = [k for k, v in land.items() if v.get("ok") is False]


def rot(x, y, deg):
    a = math.radians(deg)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


bom = {}
for r in csv.DictReader(open(bom_f)):
    for ref in r["Designator"].replace(" ", "").split(","):
        bom[ref] = r
cpl = {r["Designator"]: r for r in csv.DictReader(open(cpl_f))}
print(f"{len(land)} placement rows; {len(flagged)} do not pass the strict same-number test: {', '.join(flagged)}\n")
for ref in flagged:
    r = cpl[ref]
    x, y, a = float(r["Mid X"].replace("mm", "")), -float(r["Mid Y"].replace("mm", "")), float(r["Rotation"])
    cnum = bom[ref]["LCSC Part #"]
    j = json.load(open(Path(edir) / f"{cnum}.easyeda.json"))["result"]
    ds = j["packageDetail"]["dataStr"]
    ox, oy = float(ds["head"]["x"]) * U, float(ds["head"]["y"]) * U
    pins = {}
    for s in j["dataStr"]["shape"]:
        if s.startswith("P~"):
            seg = s.split("^^")
            pins[seg[4].split("~")[4]] = seg[3].split("~")[4]
    bp = fp[ref]["pads"]
    print(f"{ref}  {cnum}  {j['packageDetail'].get('title', '')}  rotation {a:g}")
    n_diff = 0
    for s in ds["shape"]:
        t = s.split("~")
        if t[0] != "PAD":
            continue
        dx, dy = rot(float(t[2]) * U - ox, float(t[3]) * U - oy, a)
        px, py = x + dx, y + dy
        near = min(bp, key=lambda q: math.hypot(q["x"] - px, q["y"] - py))
        dist = math.hypot(near["x"] - px, near["y"] - py)
        same = (t[8] == near["num"])
        if same and dist < 0.3:
            continue
        n_diff += 1
        print(f"    library pad {t[8] or '(none)':>5} ({pins.get(t[8], '')}) {float(t[4]) * U:.2f} x {float(t[5]) * U:.2f}"
              f" -> lands {dist:.2f} mm from board pad {near['num'] or '(none)'} ({near.get('pinfunction') or ''}), "
              f"net {near.get('net') or '(no net)'}, board pad {near['w']:.2f} x {near['h']:.2f}, layers {','.join(near['layers'])}")
    print(f"    {n_diff} library pad(s) differ in number or sit more than 0.3 mm from the board pad's center\n")
