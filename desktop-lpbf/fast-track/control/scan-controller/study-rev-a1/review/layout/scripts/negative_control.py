#!/usr/bin/env python3
"""Prove the Gerber netlist check can fail: break one track and bridge two nets in a copy of the Gerbers, then rerun it.

    python3 negative_control.py <gerber dir> <prefix> <board dump> <schematic .net> <work dir>
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys

gdir, prefix, dump, net, work = sys.argv[1:6]
here = pathlib.Path(__file__).resolve().parent
work = pathlib.Path(work)
B = json.load(open(dump))


def run(d, tag):
    out = work / f"{tag}.json"
    subprocess.run([sys.executable, str(here / "gerber_netlist.py"), str(d), prefix, dump, net, str(out)],
                   check=True, capture_output=True)
    r = json.load(open(out))
    return len(r["shorts"]), len(r["opens"]), r


# (a) open: delete every top-layer draw of one two-pad signal net's longest F.Cu track
t = max((t for t in B["tracks"] if t["layer"] == "F.Cu" and t["net"] == "GATE_OUT"),
        key=lambda t: abs(t["start"][0] - t["end"][0]) + abs(t["start"][1] - t["end"][1]))
d = work / "open"
shutil.rmtree(d, ignore_errors=True)
shutil.copytree(gdir, d)
f = d / f"{prefix}-F_Cu.gtl"
lines = f.read_text().replace("\r", "").split("\n")
ex = "X%dY%dD01*" % (round(t["end"][0] * 1e6), round(-t["end"][1] * 1e6))
sx = "X%dY%dD01*" % (round(t["start"][0] * 1e6), round(-t["start"][1] * 1e6))
n = 0
for i, l in enumerate(lines):
    if l in (ex, sx) and lines[i - 1].endswith("D02*"):
        m = re.match(r"X(-?\d+)Y(-?\d+)D02", lines[i - 1])
        a = (int(m.group(1)), int(m.group(2)))
        ends = {(round(t["start"][0] * 1e6), round(-t["start"][1] * 1e6)), (round(t["end"][0] * 1e6), round(-t["end"][1] * 1e6))}
        if a in ends:
            lines[i] = lines[i].replace("D01", "D02")
            n += 1
f.write_text("\n".join(lines))
s, o, r = run(d, "open")
print("open control: removed %d draw(s) of GATE_OUT at %s-%s -> shorts %d, opens %d %s" % (
    n, t["start"], t["end"], s, o, [x["net"] for x in r["opens"]]))

# (b) short: add a 0.2 mm draw between two neighboring pads on different nets (U57 pins 4 and 5)
u = next(f for f in B["footprints"] if f["ref"] == "U57")
p4 = next(p for p in u["pads"] if p["num"] == "4")
p5 = next(p for p in u["pads"] if p["num"] == "5")
d = work / "short"
shutil.rmtree(d, ignore_errors=True)
shutil.copytree(gdir, d)
f = d / f"{prefix}-F_Cu.gtl"
txt = f.read_text().replace("\r", "")
ap = re.search(r"%ADD(\d+)C,0\.200000\*%", txt).group(1)
bridge = "D%s*\nX%dY%dD02*\nX%dY%dD01*\n" % (ap, round(p4["pos"][0] * 1e6), round(-p4["pos"][1] * 1e6),
                                              round(p5["pos"][0] * 1e6), round(-p5["pos"][1] * 1e6))
txt = txt.replace("M02*", bridge + "M02*")
f.write_text(txt)
s, o, r = run(d, "short")
print("short control: bridged U57.4 (%s) and U57.5 (%s) -> shorts %d %s, opens %d" % (
    p4["net"], p5["net"], s, [sorted(x["nets"]) for x in r["shorts"]], o))
