#!/usr/bin/env python3
"""board_pads.py <board.kicad_pcb> REF [REF ...]: each footprint's library name, position, rotation and pads
(number, center relative to the footprint origin in the footprint's own frame, size, net), read with a small
s-expression walk (no KiCad needed)."""
import json
import re
import sys


def blocks(text, head):
    """Yield top-level '(head ...' blocks of text."""
    i = 0
    key = "(" + head
    while True:
        i = text.find(key, i)
        if i < 0:
            return
        if text[i + len(key)] not in " \n\t":
            i += 1
            continue
        d, j = 0, i
        instr = False
        while j < len(text):
            ch = text[j]
            if ch == '"' and text[j - 1] != "\\":
                instr = not instr
            elif not instr:
                if ch == "(":
                    d += 1
                elif ch == ")":
                    d -= 1
                    if d == 0:
                        break
            j += 1
        yield text[i:j + 1]
        i = j + 1


text = open(sys.argv[1]).read()
want = set(sys.argv[2:])
out = {}
for fp in blocks(text, "footprint"):
    m = re.search(r'\(property\s+"Reference"\s+"([^"]+)"', fp)
    if not m or m.group(1) not in want:
        continue
    ref = m.group(1)
    name = re.match(r'\(footprint\s+"([^"]+)"', fp).group(1)
    at = re.search(r'\n\s*\(at\s+([-\d.]+)\s+([-\d.]+)(?:\s+([-\d.]+))?\)', fp)
    layer = re.search(r'\(layer\s+"([^"]+)"\)', fp).group(1)
    pads = []
    for pd in blocks(fp, "pad"):
        h = re.match(r'\(pad\s+"([^"]*)"\s+(\w+)\s+(\w+)', pd)
        pat = re.search(r'\(at\s+([-\d.]+)\s+([-\d.]+)(?:\s+([-\d.]+))?\)', pd)
        sz = re.search(r'\(size\s+([-\d.]+)\s+([-\d.]+)\)', pd)
        net = re.search(r'\(net\s+\d+\s+"([^"]*)"\)', pd)
        pads.append({"num": h.group(1), "type": h.group(2), "shape": h.group(3), "x": float(pat.group(1)), "y": float(pat.group(2)),
                     "rot": float(pat.group(3) or 0), "w": float(sz.group(1)), "h": float(sz.group(2)), "net": net.group(1) if net else ""})
    out[ref] = {"footprint": name, "x": float(at.group(1)), "y": float(at.group(2)), "rot": float(at.group(3) or 0), "layer": layer, "pads": pads}
json.dump(out, sys.stdout, indent=1)
