#!/usr/bin/env python3
"""Round 5 circuit review: is round 4's circuit the same in its three descriptions?

  1. design.py (the source the reviewers read),
  2. the netlist KiCad exported from the schematic sheets (out/scan-controller.net),
  3. the pads' nets in the board file (scan-controller.kicad_pcb).

Written for this review; it shares no code with round 4's own checks. It parses the two KiCad files with a small
s-expression reader and compares, for every part, each pin's net. Run from anywhere:

    python3 netlist_three_ways.py [path to round4]

Exit code 0 if the three agree on every fitted part's pins; it prints every difference otherwise.
"""
import importlib.util
import pathlib
import sys

R4 = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[3] / "round4"


def sexp(text):
    """A minimal s-expression reader: nested lists of strings."""
    out, stack, i, n = [], [], 0, len(text)
    cur = out
    while i < n:
        c = text[i]
        if c == "(":
            new = []
            cur.append(new)
            stack.append(cur)
            cur = new
            i += 1
        elif c == ")":
            cur = stack.pop()
            i += 1
        elif c == '"':
            j = i + 1
            buf = []
            while text[j] != '"':
                if text[j] == "\\":
                    j += 1
                buf.append(text[j])
                j += 1
            cur.append("".join(buf))
            i = j + 1
        elif c.isspace():
            i += 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in "()":
                j += 1
            cur.append(text[i:j])
            i = j
    return out[0]


def find(node, key):
    return [x for x in node if isinstance(x, list) and x and x[0] == key]


def one(node, key):
    f = find(node, key)
    return f[0][1] if f and len(f[0]) > 1 else None


def norm(net):
    net = (net or "").strip()
    if net.startswith("/"):
        net = net.rsplit("/", 1)[-1]
    if net.startswith("unconnected-") or net.startswith("Net-("):
        return ""
    return net


# 1. design.py
spec = importlib.util.spec_from_file_location("design", R4 / "design.py")
design = importlib.util.module_from_spec(spec)
sys.modules["design"] = design          # dataclasses looks the module up by name
spec.loader.exec_module(design)
d_pins = {}
for p in design.PARTS:
    for pin, net in p.pins.items():
        d_pins[(p.ref, pin)] = net
dnp = {p.ref for p in design.PARTS if p.dnp}

# 2. the schematic's netlist
net = sexp((R4 / "out" / "scan-controller.net").read_text())
s_pins = {}
for nets in find(net, "nets"):
    for n in find(nets, "net"):
        name = norm(one(n, "name"))
        for node in find(n, "node"):
            s_pins[(one(node, "ref"), one(node, "pin"))] = name

# 3. the board
pcb = sexp((R4 / "scan-controller.kicad_pcb").read_text())
b_pins = {}
for fp in find(pcb, "footprint"):
    ref = None
    for prop in find(fp, "property"):
        if prop[1] == "Reference":
            ref = prop[2]
    for pad in find(fp, "pad"):
        num = pad[1]
        nn = find(pad, "net")
        name = norm(nn[0][2]) if nn and len(nn[0]) > 2 else ""
        if num == "":
            continue
        prev = b_pins.get((ref, num))
        if prev is None or (not prev and name):
            b_pins[(ref, num)] = name
        elif name and prev != name:
            print(f"BOARD: {ref} pad {num} carries two nets: {prev} and {name}")

bad = 0
keys = sorted(set(d_pins) | set(s_pins), key=lambda k: (k[0], k[1].zfill(3)))
only_d = [k for k in keys if k not in s_pins and d_pins.get(k)]
only_s = [k for k in keys if k not in d_pins and s_pins.get(k)]
for k in keys:
    d, s, b = d_pins.get(k), s_pins.get(k), b_pins.get(k)
    row = {"design.py": d, "schematic": s, "board": b}
    vals = {v for v in row.values() if v is not None}
    named = {v for v in vals if v}
    if len(named) > 1 or (named and "" in vals and d):
        # a pin with no net in design.py may get an auto-named single-pin net elsewhere: only flag real differences
        if len(named) > 1 or (d and (s == "" or b == "")):
            bad += 1
            print(f"DIFF {k[0]} pin {k[1]}: {row}")
print(f"parts in design.py: {len(design.PARTS)} ({len(dnp)} not fitted); pins compared: {len(keys)}")
print(f"pins with a net in design.py but missing from the schematic netlist: {only_d}")
print(f"pins in the schematic netlist but not in design.py: {only_s}")
print("three descriptions agree" if not bad and not only_d and not only_s else f"{bad} differences")
sys.exit(1 if bad or only_d or only_s else 0)
