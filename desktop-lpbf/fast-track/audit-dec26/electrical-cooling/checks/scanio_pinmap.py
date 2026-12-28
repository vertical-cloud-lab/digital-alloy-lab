"""Audit check (scan-controller connections): round 6's connector pins against the makers' tables.

Reads round 6's KiCad netlist (the file KiCad wrote, not design.py) and builds, for J1-J4 and the RS-422 parts,
pin -> net. Compares J2 with SCANLAB's "hurrySCAN 20, 25, 30 Standard Connector Positions and Pin-Outs"
(XY2-100 interface, DIGITAL IN, 25-pin female; (c) SCANLAB GmbH 2021), typed in here by hand from the sheet.
Usage: python3 scanio_pinmap.py <scan-controller.net> <out json>
"""
import json, re, sys

net_file, out = sys.argv[1], sys.argv[2]
txt = open(net_file, encoding="utf-8").read()

# ---- nets: (net (code ..) (name "X") ... (node (ref "J2") (pin "1") ...))
pin_net = {}
for m in re.finditer(r'\(net\s+\(code\s+"?\d+"?\)\s+\(name\s+"([^"]*)"\)(.*?)(?=\n\s*\(net\s+\(code|\Z)', txt, re.S):
    name, body = m.group(1), m.group(2)
    for n in re.finditer(r'\(node\s+\(ref\s+"([^"]+)"\)\s+\(pin\s+"([^"]+)"\)', body):
        pin_net[(n.group(1), n.group(2))] = name

def pins(ref):
    d = {p: n for (r, p), n in pin_net.items() if r == ref}
    return dict(sorted(d.items(), key=lambda kv: (len(kv[0]), kv[0])))

# ---- SCANLAB's sheet: DIGITAL IN on the head, by pin
SCANLAB = {1: "CLOCK-", 2: "SYNC-", 3: "CHAN1-", 4: "CHAN2-", 5: "CHAN3- (do not connect without z-out)", 6: "STATUS-",
           14: "CLOCK+", 15: "SYNC+", 16: "CHAN1+", 17: "CHAN2+", 18: "CHAN3+ (do not connect without z-out)",
           19: "STATUS+"}
for p in list(range(7, 14)) + list(range(20, 26)):
    SCANLAB[p] = "DO NOT CONNECT"
# what the board's net must be for each head pin (a straight 1:1 male-male cable)
WANT = {1: "CLK_N", 14: "CLK_P", 2: "SYNC_N", 15: "SYNC_P", 3: "X_N", 16: "X_P", 4: "Y_N", 17: "Y_P",
        6: "ST_N", 19: "ST_P"}

j2 = pins("J2")
rows, bad = [], []
for p in range(1, 26):
    got = j2.get(str(p), "(no net)")
    got_s = got.strip("/")
    want = WANT.get(p)
    if want:
        ok = got_s == want
    elif p in (5, 18):
        # CHAN3: the net may exist on the board, but nothing may drive it (U37 and D24 not fitted)
        ok = True
    else:
        ok = got == "(no net)" or got_s.startswith("unconnected")
    rows.append(dict(pin=p, scanlab=SCANLAB[p], board_net=got, ok=ok))
    if not ok:
        bad.append(p)

# ---- RS-422 parts: SP3485 pin 6 = A (non-inverting), pin 7 = B (inverting), pin 4 = DI, pin 1 = RO, 2 = /RE, 3 = DE
xcvr = {}
for ref in ["U33", "U34", "U35", "U36", "U37", "U38"]:
    d = pins(ref)
    xcvr[ref] = {k: d.get(k, "(no net)") for k in ["1", "2", "3", "4", "6", "7", "8", "5"]}
checks = []
for ref, sig in [("U33", "CLK"), ("U34", "SYNC"), ("U35", "X"), ("U36", "Y")]:
    d = xcvr[ref]
    checks.append(dict(part=ref, signal=sig,
                       A_on_plus=d["6"].strip("/") == f"{sig}_P", B_on_minus=d["7"].strip("/") == f"{sig}_N",
                       driver_enabled=d["3"].strip("/") == "+3V3_H", receiver_disabled=d["2"].strip("/") == "+3V3_H",
                       DI=d["4"]))
d = xcvr["U38"]
checks.append(dict(part="U38", signal="STATUS (receiver)", A_on_plus=d["6"].strip("/") == "ST_P",
                   B_on_minus=d["7"].strip("/") == "ST_N", driver_disabled=d["3"].strip("/") == "GND_H",
                   receiver_enabled=d["2"].strip("/") == "GND_H", RO=d["1"]))

res = dict(netlist=net_file, J1=pins("J1"), J3=pins("J3"), J4=pins("J4"), J9=pins("J9"),
           J2_rows=rows, J2_pins_that_disagree_with_SCANLAB=bad, rs422=checks,
           U37_fitted_in_netlist=("U37", "6") in pin_net,
           shell=j2.get("0", j2.get("MH", "(no net)")))
json.dump(res, open(out, "w"), indent=1)
print("J1", res["J1"]); print("J3", res["J3"]); print("J4", res["J4"]); print("J9", res["J9"])
print("J2 shell:", res["shell"])
for r in rows:
    print(f"  J2-{r['pin']:>2}  {r['scanlab']:<40} board: {r['board_net']:<22} {'ok' if r['ok'] else 'MISMATCH'}")
print("disagree:", bad)
for c in checks:
    print(c)
