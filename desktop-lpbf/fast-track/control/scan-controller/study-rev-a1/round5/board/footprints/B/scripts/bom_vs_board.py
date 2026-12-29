"""Cross-check the JLCPCB BOM and CPL against the board extract (board.json) for helper B's lines.
Usage: python3 -I bom_vs_board.py <board.json> <bom.csv> <cpl.csv>"""
import csv, json, sys, re
b = json.load(open(sys.argv[1]))["parts"]
bom = list(csv.DictReader(open(sys.argv[2])))
cpl = {r["Designator"]: r for r in csv.DictReader(open(sys.argv[3]))}
seen = {}
bad = 0
for row in bom:
    refs = [d.strip() for d in row["Designator"].split(",")]
    for d in refs:
        if d in seen:
            print("DUPLICATE designator", d); bad += 1
        seen[d] = row
        p = b.get(d)
        if p is None:
            print("BOM designator not on the board:", d); bad += 1; continue
        f = p["fields"]
        fp = p["fpid"].split(":")[-1]
        if p.get("attrs", {}).get("dnp"):
            print("BOM designator is DNP on the board:", d); bad += 1
        if fp != row["Footprint"]:
            print("footprint differs", d, fp, row["Footprint"]); bad += 1
        if f.get("LCSC") != row["LCSC Part #"]:
            print("LCSC differs", d, f.get("LCSC"), row["LCSC Part #"]); bad += 1
        if f.get("Value") != row["Comment"]:
            print("value differs", d, repr(f.get("Value")), repr(row["Comment"])); bad += 1
        if d not in cpl:
            print("not in CPL:", d); bad += 1
        elif cpl[d]["Layer"].lower() not in ("top", "t"):
            print("layer", d, cpl[d]["Layer"])
for d, p in b.items():
    if d not in seen and not p.get("attrs", {}).get("dnp") and not re.match(r"^(TP|MH|H|FID|G|LOGO|NT)", d):
        print("on the board, fitted, not in the BOM:", d, p["fields"].get("Value"), p["fpid"].split(":")[-1], p.get("attrs"))
for d in cpl:
    if d not in seen:
        print("in CPL but not in BOM:", d)
print("BOM lines", len(bom), "designators", len(seen), "CPL rows", len(cpl), "problems", bad)
from collections import Counter
c = Counter(r["LCSC Part #"] for r in bom)
print("LCSC numbers used on more than one BOM line:", {k: [r["Comment"] for r in bom if r["LCSC Part #"] == k] for k, v in c.items() if v > 1})
