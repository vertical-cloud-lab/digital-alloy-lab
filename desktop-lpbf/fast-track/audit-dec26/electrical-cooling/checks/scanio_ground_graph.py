"""Audit check (scan-controller connections): is the Pi's ground tied to the cabinet's control 0 V by a wire?

Reads PR 506's wire list and terminal table (2837a3a) and builds the graph of conductors and terminal bridges.
It then asks which supply minus each 0 V group can reach, and through what. Nothing here is taken from the
repo's own checks. Usage: python3 scanio_ground_graph.py <wiring/out dir> <out json>
"""
import csv, json, re, sys
from collections import defaultdict

src, out = sys.argv[1], sys.argv[2]
wires = list(csv.DictReader(open(f"{src}/wire-list.csv")))
terms = list(csv.DictReader(open(f"{src}/terminals.csv")))

adj = defaultdict(set)
def link(a, b, why):
    adj[a].add((b, why)); adj[b].add((a, why))

def norm(s):
    return s.strip()

for w in wires:
    a, b = norm(w["from"]), norm(w["to"])
    link(a, b, f"wire {w['wire']}")

# terminal bridges: "bridged a-b" in the use column, on the strip of that row
for t in terms:
    m = re.search(r"bridged (\d+)-(\d+)", t["use"])
    if m:
        lo, hi = int(m.group(1)), int(m.group(2))
        for p in range(lo, hi):
            link(f"{t['strip']}:{p}", f"{t['strip']}:{p+1}", f"bridge {t['strip']}:{lo}-{hi}")

def comp(start, block=()):
    seen, stack = {start}, [start]
    while stack:
        n = stack.pop()
        for m, why in adj[n]:
            if m in seen or m in block:
                continue
            seen.add(m); stack.append(m)
    return seen

def path(a, b):
    prev, stack = {a: None}, [a]
    while stack:
        n = stack.pop(0)
        if n == b:
            break
        for m, why in adj[n]:
            if m not in prev:
                prev[m] = (n, why); stack.append(m)
    if b not in prev:
        return None
    p, n = [], b
    while prev[n]:
        p.append((prev[n][0], prev[n][1], n)); n = prev[n][0]
    return p[::-1]

res = {}
ctrl = comp("G1:-V")
res["control_0V_component_size"] = len(ctrl)
for name, node in [("Pi ground (G4:-V)", "G4:-V"), ("X2:16", "X2:16"), ("MCC 128 AGND", "A2:MCC128 AGND"),
                   ("instruments' 0V-AI (X3:41)", "X3:41"), ("X3:39", "X3:39"), ("scan controller 0 V (X4:32)", "X4:32"),
                   ("PE bond (X1:9)", "X1:9"), ("+-15 V midpoint (X2:11)", "X2:11"), ("heater supply minus (G5:-V)", "G5:-V"),
                   ("USB-RS485 adapter GND (U11:GND)", "U11:GND")]:
    p = path("G1:-V", node)
    res[name] = {"reaches_G1_minus": p is not None,
                 "path": [f"{a} --[{why}]--> {b}" for a, b, why2 in [] ] if p is None else [f"{a} --[{why}]--> {b}" for a, why, b in p]}
# is the Pi ground tied to control 0 V without going through the USB-RS485 adapter?
p2 = None
blocked = {"U11:GND"}
seen = comp("G1:-V", block=blocked)
res["Pi ground reaches control 0 V without U11 (the USB-RS485 adapter's own ground)"] = "G4:-V" in seen
res["0V-AI reaches control 0 V without U11"] = "X3:41" in seen
res["+-15 V midpoint tied to control 0 V or PE by a wire"] = "X2:11" in comp("G1:-V") or "X2:11" in comp("X1:9")
# Second pass: add the links that exist inside devices and are not rows of the wire list, each labeled, and show the
# path the instruments' supply return then takes. Wire USB-1 joins U11's USB plug to a Pi USB port.
inside = [("A2:USB-A", "A2:USB-C -", "inside the Pi: a USB port's ground is the Pi's ground"),
          ("U11:USB", "U11:GND", "inside the USB-RS485 adapter, if it is not an isolated type")]
for a, b, why in inside:
    link(a, b, why)
p3 = path("X3:41", "G1:-V")
res["with the links inside the Pi and a non-isolated adapter added: return path from X3:41 to G1's minus"] = (
    None if p3 is None else [f"{a} --[{why}]--> {b}" for a, why, b in p3])
# how the Pi's supply is fed: an AC-fed supply has a floating output
res["G4 (the Pi's supply) input terminals in the wire list"] = sorted(
    {x for w in wires for x in (norm(w["from"]), norm(w["to"])) if x.startswith("G4:")})
json.dump(res, open(out, "w"), indent=1)
for k, v in res.items():
    if isinstance(v, dict):
        print(k, "->", v["reaches_G1_minus"])
        for step in v["path"]:
            print("     ", step)
    elif isinstance(v, list):
        print(k, "->")
        for step in v:
            print("     ", step)
    else:
        print(k, "->", v)
