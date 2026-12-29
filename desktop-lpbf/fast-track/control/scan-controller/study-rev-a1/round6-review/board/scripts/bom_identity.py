"""Every BOM line against LCSC's own record for its part number (this review's own code).

    python3 -I bom_identity.py BOM.csv LCSC_DIR DUMP.json [OUT.csv]

LCSC_DIR holds <C number>.lcsc.json from https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=<C number>.
Prints one line per BOM row: what the design asks for (value, KiCad footprint) and what the number buys, plus the
highest working voltage across each capacitor from the nets on its pads.
"""
import csv
import json
import re
import sys
from pathlib import Path

bom_f, ldir, dump = sys.argv[1:4]
d = json.load(open(dump))
fp = {f["ref"]: f for f in d["footprints"]}
RAIL = {"+24V": 28.8, "+24V_IN": 28.8, "+24V_F": 28.8, "+5V": 5.25, "VSYS": 5.25, "+3V3": 3.3, "+5V_H": 6.0, "+3V3_H": 3.3, "+12V_L": 15.0, "+5V_L": 5.0,
        "+3V3_AUX": 3.3, "BUCK_SW": 28.8, "BUCK_BST": 28.8, "BUCK_EN": 28.8, "AOUT": 12, "GATE_OUT": 15, "GATE_DRV_L": 15, "OPA_OUT": 15, "OPA_IN": 5, "OPA_FB": 12}
rows = list(csv.DictReader(open(bom_f)))
out = []
for r in rows:
    c = r["LCSC Part #"]
    j = json.load(open(Path(ldir) / f"{c}.lcsc.json"))
    j = j.get("result", j) or {}
    params = {p.get("paramNameEn"): p.get("paramValueEn") for p in (j.get("paramVOList") or [])}
    refs = r["Designator"].replace(" ", "").split(",")
    vmax = ""
    if refs[0][0] == "C":
        worst = 0
        for ref in refs:
            ns = [p["net"] for p in fp[ref]["pads"]]
            v = max(RAIL.get(n, 3.3 if n and not n.startswith(("GND", "0V", "CHASSIS")) else 0) for n in ns)
            if set(ns) & {"CHASSIS", "CHASSIS_E"} and len(set(ns)) > 1:
                v = max(v, 999)  # across an isolation gap: rating matters, flag it
            worst = max(worst, v)
        vmax = worst
    out.append({"refs": r["Designator"], "n": len(refs), "design value": r["Comment"], "design footprint": r["Footprint"], "lcsc": c, "maker": j.get("brandNameEn", ""),
                "mpn": j.get("productModel", ""), "package": j.get("encapStandard", ""), "what it is": j.get("productIntroEn", "") or j.get("productDescEn", ""),
                "voltage": params.get("Voltage Rating") or params.get("Voltage - Rated") or "", "tolerance": params.get("Tolerance", ""), "tempco": params.get("Temperature Coefficient", ""),
                "highest voltage on its nets": vmax})
for o in out:
    print(f"{o['refs'][:26]:26} | {o['design value'][:20]:20} | {o['design footprint'][:30]:30} | {o['lcsc']:9} | {o['maker'][:14]:14} | {o['mpn'][:22]:22} | {o['package'][:14]:14} | {o['what it is'][:62]:62} | {o['highest voltage on its nets']}")
if len(sys.argv) > 4:
    with open(sys.argv[4], "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
