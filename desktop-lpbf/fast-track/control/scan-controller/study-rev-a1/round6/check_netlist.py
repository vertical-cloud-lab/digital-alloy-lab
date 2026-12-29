#!/usr/bin/env python3
"""Check the schematic's exported netlist against design.py, net by net and pin by pin (issue 551).

    kicad-cli sch export netlist --format kicadsexpr -o out/scan-controller.net scan-controller.kicad_sch
    python3 check_netlist.py [out/scan-controller.net]

Passes only if every design net exists with exactly the same (ref, pin) set, there are no other nets with pins,
every pin design.py leaves unconnected ("") is on its own unconnected-(...) net, and every part is in the netlist with
the same value and footprint. KiCad prefixes nets named by local labels on a sub-sheet with the sheet path
("/Laser/OPA_FB"); those prefixes are stripped before comparing. Power-flag symbols (#FLG) are ignored.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import design  # noqa: E402
from gen_sch import find, findall, parse  # noqa: E402


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out" / "scan-controller.net"
    tree = parse(path.read_text())
    errors = []

    comps = {}
    for c in findall(find(tree, "components"), "comp"):
        ref = str(find(c, "ref")[1])
        if ref.startswith("#"):
            continue
        fp = find(c, "footprint")
        comps[ref] = (str(find(c, "value")[1]), str(fp[1]) if fp else "")
    want_parts = {p.ref: p for p in design.PARTS}
    for ref in sorted(set(want_parts) - set(comps)):
        errors.append(f"part {ref} missing from the netlist")
    for ref in sorted(set(comps) - set(want_parts)):
        errors.append(f"extra part {ref} in the netlist")
    for ref in sorted(set(comps) & set(want_parts)):
        p = want_parts[ref]
        if comps[ref] != (p.value, p.footprint):
            errors.append(f"{ref}: value/footprint {comps[ref]} != design ({p.value}, {p.footprint})")

    got, unconnected, raw_names = {}, set(), {}
    for n in findall(find(tree, "nets"), "net"):
        name = str(find(n, "name")[1])
        nodes = {(str(find(x, "ref")[1]), str(find(x, "pin")[1])) for x in findall(n, "node")}
        nodes = {nd for nd in nodes if not nd[0].startswith("#")}
        if not nodes:
            continue
        if name.startswith("unconnected-("):
            if len(nodes) != 1:
                errors.append(f"unconnected net {name} has {len(nodes)} pins")
            unconnected |= nodes
            continue
        norm = name.rsplit("/", 1)[-1]
        if norm in got:
            errors.append(f"net {norm} appears twice ({raw_names[norm]} and {name})")
            got[norm] |= nodes
        else:
            got[norm], raw_names[norm] = nodes, name

    want = {k: set(v) for k, v in design.nets().items()}
    for net in sorted(set(want) - set(got)):
        errors.append(f"net {net} missing ({len(want[net])} pins)")
    for net in sorted(set(got) - set(want)):
        errors.append(f"extra net {raw_names[net]}: {sorted(got[net])}")
    for net in sorted(set(want) & set(got)):
        if want[net] != got[net]:
            errors.append(f"net {net}: missing {sorted(want[net] - got[net])}, extra {sorted(got[net] - want[net])}")
    want_nc = {(p.ref, pin) for p in design.PARTS for pin, n in p.pins.items() if not n}
    if want_nc != unconnected:
        errors.append(f"unconnected pins differ: missing {sorted(want_nc - unconnected)}, "
                      f"extra {sorted(unconnected - want_nc)}")

    npins = sum(len(v) for v in want.values())
    if errors:
        print(f"NETLIST CHECK FAILED: {len(errors)} problem(s)")
        for e in errors[:60]:
            print("  " + e)
        return 1
    print(f"NETLIST CHECK PASSED: {len(comps)} parts, {len(want)} nets, {npins} connected pins and {len(want_nc)} "
          f"unconnected pins match design.py exactly")
    return 0


if __name__ == "__main__":
    sys.exit(main())
