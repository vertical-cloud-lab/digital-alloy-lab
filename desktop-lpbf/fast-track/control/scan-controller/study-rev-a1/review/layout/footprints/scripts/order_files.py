#!/usr/bin/env python3
"""Do the order files carry round 2's changes? Reads the unzipped Gerber set, not the KiCad board.

    python3 order_files.py r2.json <dir with the unzipped round 2 Gerbers> > order_files.txt

- the plated-hole drill file: tool sizes and counts, and the tool under every through-hole pad of the connectors and
  the two DC-DC modules;
- the copper and mask apertures flashed at J1, J3 and J4;
- paste apertures at the Pico's six test pads (round 2 removed paste from TP2 and TP3).
"""
import collections
import json
import math
import re
import sys
from pathlib import Path


def drill(path):
    tools, hits, cur = {}, [], None
    for line in open(path):
        line = line.strip()
        m = re.match(r"T(\d+)C([\d.]+)", line)
        if m:
            tools[m.group(1)] = float(m.group(2))
            continue
        m = re.match(r"T(\d+)$", line)
        if m:
            cur = m.group(1)
            continue
        m = re.match(r"X(-?[\d.]+)Y(-?[\d.]+)", line)
        if m and cur:
            hits.append((float(m.group(1)), float(m.group(2)), tools[cur]))
    return hits


def flashes(path):
    aps, cur, out, x, y = {}, None, [], 0.0, 0.0
    for line in open(path):
        line = line.strip()
        m = re.match(r"%ADD(\d+)([A-Za-z]+),([^*]*)\*%", line)
        if m:
            aps[m.group(1)] = f"{m.group(2)} {m.group(3)}"
            continue
        m = re.match(r"D(\d+)\*$", line)
        if m and int(m.group(1)) >= 10:
            cur = m.group(1)
            continue
        m = re.match(r"(?:X(-?\d+))?(?:Y(-?\d+))?D0([123])\*", line)
        if m:
            if m.group(1):
                x = int(m.group(1)) / 1e6
            if m.group(2):
                y = int(m.group(2)) / 1e6
            if m.group(3) == "3":
                out.append((x, y, aps.get(cur, "?")))
    return out


def main():
    board, gdir = json.load(open(sys.argv[1])), Path(sys.argv[2])
    fps = {f["ref"]: f for f in board["footprints"]}
    name = lambda suffix: next(gdir.glob(f"*{suffix}"))
    hits = drill(name("-PTH.drl"))
    print("Plated holes in the drill file:")
    for d, n in sorted(collections.Counter(h[2] for h in hits).items()):
        print(f"  {d} mm x {n}")
    print("Tool under each through-hole pad:")
    for ref in ("J1", "J3", "J4", "J2", "J9", "JP1", "JP2", "PS1", "PS2"):
        got, worst = set(), 0.0
        for p in fps[ref]["pads"]:
            if p["drill"][0] <= 0:
                continue
            x, y = p["pos"][0], -p["pos"][1]
            h = min(hits, key=lambda h: math.hypot(h[0] - x, h[1] - y))
            got.add(h[2])
            worst = max(worst, math.hypot(h[0] - x, h[1] - y))
        print(f"  {ref}: board {sorted({p['drill'][0] for p in fps[ref]['pads'] if p['drill'][0] > 0})}, drill file {sorted(got)}, "
              f"largest center offset {worst:.3f} mm")
    print("Apertures flashed at the connector pads (pad 2 of each):")
    for suffix in ("-F_Cu.gtl", "-In1_Cu.g1", "-In2_Cu.g2", "-B_Cu.gbl", "-F_Mask.gts", "-B_Mask.gbs"):
        fl = flashes(name(suffix))
        for ref in ("J1", "J3", "J4"):
            p = fps[ref]["pads"][1]
            x, y = p["pos"][0], -p["pos"][1]
            print(f"  {suffix[1:]:12s} {ref}: {sorted({f[2] for f in fl if math.hypot(f[0] - x, f[1] - y) < 0.05})}")
    fl = flashes(name("-F_Paste.gtp"))
    print("Paste apertures at the Pico's test pads:")
    for p in fps["A1"]["pads"]:
        if p["num"].startswith("TP"):
            x, y = p["pos"][0], -p["pos"][1]
            n = sum(1 for f in fl if abs(f[0] - x) < 0.9 and abs(f[1] - y) < 0.9)
            print(f"  {p['num']} at ({x:.2f}, {y:.2f}): {n}")


if __name__ == "__main__":
    main()
