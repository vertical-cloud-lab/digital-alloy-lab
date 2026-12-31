"""Step 3: JLC pin names (EasyEDA symbol) against our pin functions (fresh schematic export), for the
pads each JLC pad lands on under the proven convention (CCW, origin = head).

Writes out/pin_table.csv and prints one line per polarized part.
"""
import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plib  # noqa: E402

land = json.load(open(plib.OUT + "/out/landing_ccw_head.json"))
bom = plib.read_bom()
sch = json.load(open("/tmp/review/schematic.json"))["components"]

POLARIZED = (["D1", "D2", "D3", "D10", "D11", "D20", "D21", "D22", "D23", "D25", "D51", "D52", "D53", "D54",
              "D4", "D5", "D6", "D7", "D8", "D9", "D41", "D42", "D43", "D60", "D61", "D62", "C1",
              "U1", "U10", "U11", "U12", "U13", "U20", "U21", "U22", "U23", "U24", "U25", "U26", "U27",
              "U30", "U31", "U32", "U33", "U34", "U35", "U36", "U38", "U41", "U42", "U43", "U44",
              "U50", "U51", "U52", "U53", "U54", "U55", "U56", "U57", "PS1", "PS2", "A1", "Q1", "Q2",
              "J1", "J2", "J3", "J4", "J9", "JP1", "JP2", "SW2", "F1", "L1"])


def norm(s):
    return re.sub(r"[^A-Z0-9+\-]", "", (s or "").upper())


# names that mean the same pin (JLC symbol name -> set of our function names); judged by hand from
# each part's data sheet pin table, listed in REPORT.md
SYN = {
    "C": {"K"}, "-": {"K"}, "+": {"A"}, "AN": {"A"}, "CA": {"K"}, "CAT": {"K"},
    "OUT": {"VO", "VOUT", "OUT"}, "VOUT": {"VO", "VOUT", "OUT"}, "IN": {"VI", "VIN", "IN"},
    "VIN": {"VI", "VIN", "IN"},
}

rows = []
for ref in POLARIZED:
    v = land[ref]
    lcsc = bom[ref]["lcsc"]
    pins = dict()
    for num, name in plib.easyeda_symbol_pins(lcsc):
        pins.setdefault(num, name)
    parts = []
    for r in sorted(v["res"], key=lambda r: (len(r["jpad"]), r["jpad"])):
        jn = pins.get(r["jpad"], "")
        of = r.get("on_func") or ""
        same = norm(jn) == norm(of) or norm(of) in SYN.get(norm(jn), set())
        rows.append(dict(ref=ref, lcsc=lcsc, cpl_row=v["row"]["row"], rot=v["row"]["rot"], jlc_pad=r["jpad"],
                         jlc_name=jn, our_pad=r["on_pad"], our_function=of, our_net=r.get("on_net"),
                         d_mm=round(r["d"], 3), overlap=round(r["overlap"], 2), name_match=same))
        parts.append(f"{r['jpad']}:{jn}->{r['on_pad']}:{of}({r.get('on_net')}){'' if same else ' <>'}")
    print(f"{ref:5s} {lcsc:10s} row{v['row']['row']:4d} rot{int(v['row']['rot']):4d}  " + "  ".join(parts)[:900])

with open(plib.OUT + "/out/pin_table.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
