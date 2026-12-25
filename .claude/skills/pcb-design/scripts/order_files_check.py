"""Quick checks of a KiCad 9 board against the order files. Reads only; run with KiCad's Python.

    <KiCad's python> order_files_check.py board.kicad_pcb gerbers.zip cpl.csv

Prints FAIL or LOOK lines for: parts outside the Gerber outline (wrong Y sign or offset), rotations never corrected
for the assembler, part centers that differ from the board, via holes in or within 0.10 mm of SMD pads (all of them:
kicad-cli stops at 199), and every through-hole part's hole size, to compare with its data sheet. Exit 1 if any FAIL.
"""
import csv
import re
import sys
import zipfile

import pcbnew

board, zf, cpl = pcbnew.LoadBoard(sys.argv[1]), zipfile.ZipFile(sys.argv[2]), sys.argv[3]
mm = pcbnew.ToMM
fails = 0


def say(bad, text):
    global fails
    fails += bad == "FAIL"
    print(f"{bad:5}{text}")


rows = list(csv.DictReader(open(cpl, encoding="utf-8-sig")))
num = lambda s: float(re.sub(r"[^\d.+-]", "", s))
parts = {r["Designator"]: (num(r["Mid X"]), num(r["Mid Y"]), num(r["Rotation"])) for r in rows}

# 1. the CPL and the Gerbers share one frame
name = next((n for n in zf.namelist() if re.search(r"(Edge_Cuts|\.gm1$|\.gko$|outline)", n, re.I)), None)
if name is None:
    sys.exit("no outline Gerber found in the zip")
g = zf.read(name).decode()
if "%MOMM*%" not in g:
    sys.exit(name + ": only metric Gerbers are handled")
scale = 10 ** int(re.search(r"%FSLAX\d(\d)", g).group(1))
xs = [int(v) / scale for v in re.findall(r"^X(-?\d+)", g, re.M)]
ys = [int(v) / scale for v in re.findall(r"^(?:X-?\d+)?Y(-?\d+)", g, re.M)]
out = [r for r, (x, y, _) in parts.items() if not (min(xs) - 5 < x < max(xs) + 5 and min(ys) - 5 < y < max(ys) + 5)]
say("FAIL" if out else "ok", f"{len(out)} of {len(parts)} CPL parts lie outside the Gerber outline "
    f"(X {min(xs):g} to {max(xs):g}, Y {min(ys):g} to {max(ys):g}) {out[:5]}")

# 2. rotations and centers against the board
fps = {f.GetReference(): f for f in board.GetFootprints()}
missing = [r for r in parts if r not in fps]
say("FAIL" if missing else "ok", f"{len(missing)} CPL parts are not on the board {missing[:5]}")
both = [r for r in parts if r in fps]
turned = [r for r in both if abs((parts[r][2] - fps[r].GetOrientationDegrees() + 180) % 360 - 180) > .5]
say("ok" if turned else "FAIL", f"{len(turned)} of {len(both)} rotations differ from KiCad's"
    + ("" if turned else ": corrections for the assembler's library were probably never applied"))
if both:
    dx = sorted(parts[r][0] - mm(fps[r].GetPosition().x) for r in both)[len(both) // 2]
    dy = sorted(parts[r][1] + mm(fps[r].GetPosition().y) for r in both)[len(both) // 2]
    print(f"     typical offset from the board's own coordinates: X {dx:.2f}, Y {dy:.2f} mm")
    far = []
    for r in both:
        ps = [p.GetPosition() for p in fps[r].Pads()]
        if ps:
            cx = (min(p.x for p in ps) + max(p.x for p in ps)) / 2
            cy = (min(p.y for p in ps) + max(p.y for p in ps)) / 2
            d = max(abs(parts[r][0] - dx - mm(cx)), abs(parts[r][1] - dy + mm(cy)))
            if d > 1:
                far.append(f"{r} {d:.1f}")
    say("LOOK" if far else "ok", f"{len(far)} parts are placed over 1 mm from the center of their pads: {', '.join(far)}")

# 3. via holes in SMD pads
smd = [p for p in board.GetPads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
hits, locked = [], 0
for v in (t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"):
    r = v.GetDrillValue() // 2 + pcbnew.FromMM(0.10)
    on = [p for p in smd for lay in (pcbnew.F_Cu, pcbnew.B_Cu)
          if p.IsOnLayer(lay) and p.GetEffectiveShape(lay).Collide(v.GetPosition(), r)]
    if on and v.IsLocked():
        locked += 1
    elif on:
        hits.append(on[0].GetParentFootprint().GetReference() + "." + on[0].GetNumber())
say("FAIL" if hits else "ok", f"{len(hits)} via holes in or within 0.10 mm of an SMD pad, plus {locked} locked ones {hits[:8]}")

# 4. holes to compare with data sheets
print("LOOK compare with each data sheet's recommended hole; a square pin needs its diagonal (1.41 x side) plus clearance:")
for r, f in sorted(fps.items()):
    d = sorted({round(mm(min(p.GetDrillSize())), 2) for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH})
    if d:
        print(f"     {r} {f.GetValue()}: {', '.join(map(str, d))} mm")
sys.exit(fails > 0)
