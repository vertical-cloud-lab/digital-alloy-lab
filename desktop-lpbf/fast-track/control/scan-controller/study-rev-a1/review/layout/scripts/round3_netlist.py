#!/usr/bin/env python3
"""The round 3 netlist, written from kicad/design.py and round3/circuit_a1.py alone, as a reference to check a
round 3 board against. It does not read any board.

    python3 round3_netlist.py <scan-controller dir> <out dir> [<schematic netlist of rev A, to prove the method>]

Writes round2.net and round3.net (KiCad netlist form, nets and nodes only), round3_parts.json (every part with its
value, footprint, fitted or not, and pins) and round3_changes.json (what circuit_a1.py changes). With a schematic
netlist given, it first checks that design.py's own part list gives exactly that netlist: same pins, same grouping.
"""
import copy
import json
import pathlib
import re
import sys

SC = pathlib.Path(sys.argv[1]).resolve()
OUT = pathlib.Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(SC / "kicad"))
import design as D  # noqa: E402


def table():
    return {p.ref: dict(value=p.value, footprint=p.footprint, dnp=bool(p.dnp), lcsc=p.lcsc, domain=p.domain,
                        pins={k: v for k, v in p.pins.items()}) for p in D.PARTS}


def write_net(parts, path):
    nets = {}
    for ref, p in parts.items():
        for pin, n in p["pins"].items():
            if n:
                nets.setdefault(n, []).append((ref, pin))
    with open(path, "w") as f:
        f.write('(export (version "E")\n  (nets\n')
        for i, (n, nodes) in enumerate(sorted(nets.items()), 1):
            f.write(f'    (net (code "{i}") (name "{n}")\n')
            for ref, pin in sorted(nodes):
                f.write(f'      (node (ref "{ref}") (pin "{pin}"))\n')
            f.write("    )\n")
        f.write("  ))\n")
    return nets


def read_net(path):
    text = open(path).read()
    part = text[text.index("(nets"):]
    out = {}
    for m in re.finditer(r'\(net \(code "?(\d+)"?\) \(name "([^"]*)"\)(.*?)(?=\n\s*\(net \(code|\Z)', part, re.S):
        for n in re.finditer(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', m.group(3)):
            out[(n.group(1), n.group(2))] = m.group(2)
    return out


def groups(pin_net):
    g = {}
    for pin, n in pin_net.items():
        g.setdefault(n, set()).add(pin)
    return {frozenset(v) for v in g.values()}


base = copy.deepcopy(table())
nets2 = write_net(base, OUT / "round2.net")
print(f"design.py: {len(base)} parts, {sum(len(v) for v in nets2.values())} pins on {len(nets2)} nets")
if len(sys.argv) > 3:
    sch = read_net(sys.argv[3])
    mine = {(ref, pin): n for n, nodes in nets2.items() for ref, pin in nodes}
    named = {k: v for k, v in sch.items() if not v.startswith("unconnected-")}
    only_sch, only_mine = sorted(set(named) - set(mine)), sorted(set(mine) - set(named))
    same_groups = groups(named) == groups(mine)
    wrong_name = sorted(k for k in set(named) & set(mine) if named[k].lstrip("/") != mine[k])
    print(f"against the schematic's netlist: {len(named)} connected pins there, {len(mine)} here; only in the schematic "
          f"{len(only_sch)} {only_sch[:6]}, only in design.py {len(only_mine)} {only_mine[:6]}; same grouping: {same_groups}; "
          f"pins whose net name differs: {len(wrong_name)} {wrong_name[:6]}")

src = (SC / "study-rev-a1" / "round3" / "circuit_a1.py").read_text()
exec(compile(src, "circuit_a1.py", "exec"), {"__file__": str(SC / "circuit_a1.py"), "__name__": "circuit_a1"})
r3 = table()
nets3 = write_net(r3, OUT / "round3.net")
added = sorted(set(r3) - set(base), key=lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r) or 0)))
changed_pins = {f"{ref}.{pin}": [base[ref]["pins"].get(pin, ""), n] for ref in base for pin, n in r3[ref]["pins"].items()
                if base[ref]["pins"].get(pin, "") != n}
changed_values = {ref: [base[ref]["value"], r3[ref]["value"]] for ref in base if base[ref]["value"] != r3[ref]["value"]}
new_nets = sorted(set(nets3) - set(nets2))
gone_nets = sorted(set(nets2) - set(nets3))
json.dump(r3, open(OUT / "round3_parts.json", "w"), indent=1)
json.dump(dict(added_parts={r: r3[r] for r in added}, changed_pins=changed_pins, changed_values=changed_values,
               new_nets=new_nets, nets_gone=gone_nets), open(OUT / "round3_changes.json", "w"), indent=1)
print(f"round 3: {len(r3)} parts, {sum(len(v) for v in nets3.values())} pins on {len(nets3)} nets")
print(f"  added parts {len(added)}: {' '.join(added)}")
print(f"  pins moved to another net {len(changed_pins)}: {changed_pins}")
print(f"  values changed: {changed_values}")
print(f"  new nets {len(new_nets)}: {' '.join(new_nets)}; nets gone: {gone_nets}")
