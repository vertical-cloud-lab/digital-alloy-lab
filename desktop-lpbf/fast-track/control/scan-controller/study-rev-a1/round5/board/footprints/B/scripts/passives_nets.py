import json, sys, re, csv
b = json.load(open("/tmp/r5/board.json"))
bom = {}
for row in csv.DictReader(open(sys.argv[1])):
    for d in row["Designator"].split(","):
        bom[d.strip()] = (row["Comment"], row["Footprint"], row["LCSC Part #"])
def key(r):
    m = re.match(r"([A-Z]+)(\d+)", r); return (m.group(1), int(m.group(2)))
for ref in sorted(b["parts"], key=key):
    if not re.match(r"^(C|R)\d+$", ref): continue
    p = b["parts"][ref]
    nets = [(pd["num"], pd["net"]) for pd in p["pads"]]
    dnp = p.get("attrs", {}).get("dnp")
    bl = bom.get(ref)
    val = p["fields"].get("Value") if "fields" in p else None
    print("%-4s %-14s %-22s %-9s %s %s" % (ref, val, p["fpid"].split(":")[-1], bl[2] if bl else "-", " | ".join("%s=%s" % n for n in nets), "DNP" if dnp else ("" if bl else "NOT IN BOM")))
