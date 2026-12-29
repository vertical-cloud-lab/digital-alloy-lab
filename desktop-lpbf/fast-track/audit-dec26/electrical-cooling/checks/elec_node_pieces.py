"""Audit check (FT-1 audit Dec 26, electrical): with the terminal bridges counted, is every node of PR 506's wire
list one connected piece, and do any two node numbers share a conductor?

Reads wire-list.csv and terminals.csv (the "bridged a-b" notes) and nothing else from the repo.
Run: python elec_node_pieces.py <wiring/out dir> > out/elec_node_pieces.txt

Reading the result (2837a3a): node 206's second piece is wire 206-1, which carries +5 V under the Pi ground's
node number (a label error); GND's two pieces are two ground pins of the Pi's header; PE's three pieces are joined
by the DIN rail's earth blocks. The pull-up wires (PU) are resistors, so the group of nodes 621-630 is not a short.
Nodes 206 and 709 share a conductor and reach node 201 nowhere: that is finding S1.
"""
import csv, re, sys
from collections import defaultdict
src = sys.argv[1]
wires = list(csv.DictReader(open(f"{src}/wire-list.csv")))
terms = list(csv.DictReader(open(f"{src}/terminals.csv")))
parent = {}
def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
def union(a, b):
    parent[find(a)] = find(b)
bridges = []
for t in terms:
    for m in re.finditer(r"bridged (\d+)-(\d+)", t["use"]):
        lo, hi = int(m.group(1)), int(m.group(2))
        bridges.append((t["strip"], lo, hi))
        for p in range(lo, hi):
            union(f"{t['strip']}:{p}", f"{t['strip']}:{p+1}")
# device-internal bridges named in wire functions ("bridged U1-U8", "bridged KA1-KA8")
for w in wires:
    union(w["from"].strip(), w["to"].strip())
by_node = defaultdict(set)
for w in wires:
    by_node[w["node"]].add(find(w["from"].strip()))
print("bridges:", sorted(set(bridges)))
for node, comps in sorted(by_node.items()):
    if len(comps) > 1:
        print(f"node {node}: {len(comps)} pieces")
        for c in sorted(comps):   # sorted so that the output does not depend on hash order
            members = sorted({e for w in wires if w["node"] == node for e in (w["from"].strip(), w["to"].strip()) if find(e) == c})
            print("    ", members[:10], "..." if len(members) > 10 else "")
# the reverse: two different node numbers joined by a wire or bridge
comp_nodes = defaultdict(set)
for w in wires:
    comp_nodes[find(w["from"].strip())].add(w["node"])
print("components holding more than one node number:")
for c, ns in comp_nodes.items():
    if len(ns) > 1:
        print("   ", sorted(ns))
