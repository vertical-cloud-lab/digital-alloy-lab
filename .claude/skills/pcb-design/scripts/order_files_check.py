"""Quick checks of a KiCad board against its order files. Reads only; run with KiCad's Python.

    <KiCad's python> order_files_check.py board.kicad_pcb [gerbers.zip] [cpl.csv] [bom.csv] [--gap 0.10]

The files can come in any order. Placement files from KiCad (Ref, PosX, ...) and from assemblers (Designator, Mid X, ...)
both work. Prints FAIL or LOOK for: parts outside the Gerber outline (wrong Y sign or offset), rotations identical to
KiCad's, part centers that differ from the board, BOM and placement files that disagree, and via holes in or within
--gap mm of SMD pads (all of them: kicad-cli stops at 199). Lists through-hole sizes to compare with data sheets. Exit 1 if any FAIL.
"""
import argparse
import csv
import re
import sys
import zipfile

import pcbnew

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("files", nargs="+")
ap.add_argument("--gap", type=float, default=0.10, help="smallest gap in mm between a via hole and an SMD pad")
A = ap.parse_args()
REF, X, Y, ROT = ("Designator", "Ref", "Reference", "RefDes", "Reference Designator"), ("Mid X", "PosX", "X", "Center-X(mm)"), ("Mid Y", "PosY", "Y", "Center-Y(mm)"), ("Rotation", "Rot", "Angle")


def table(path):
    text = open(path, encoding="utf-8-sig", errors="replace").read()
    return list(csv.DictReader(text.splitlines(), dialect=csv.Sniffer().sniff(text.splitlines()[0], ",;\t")))


def col(row, names):
    low = {(k or "").strip().lower(): v for k, v in row.items()}
    return next((low[n.lower()] for n in names if n.lower() in low), None)


board = zf = parts = bom = None
num = lambda s: float(re.sub(r"[^\d.eE+-]", "", s.lower().replace("mm", "")))
for f in A.files:
    if f.endswith(".kicad_pcb"):
        board = pcbnew.LoadBoard(f)
    elif f.endswith(".zip"):
        zf = zipfile.ZipFile(f)
    else:
        t = table(f)
        if t and col(t[0], X) is not None:
            parts = {col(r, REF): (num(col(r, X)), num(col(r, Y)), num(col(r, ROT))) for r in t if col(r, X)}
        else:
            bom = {x.strip() for r in t for x in re.split(r"[,\s]+", col(r, REF) or "") if x.strip()}
if board is None:
    sys.exit("give the .kicad_pcb file")
mm = pcbnew.ToMM
fails = 0


def say(bad, text):
    global fails
    fails += bad == "FAIL"
    print(f"{bad:5}{text}")


# 1. the placement file and the Gerbers share one frame
if zf and parts:
    pat = r"(Edge[_.]Cuts|\.gm1$|\.gko$|\.gm$|outline|profile|contour)"
    name = next((n for n in zf.namelist() if re.search(pat, n, re.I)), None)
    if name is None:
        say("LOOK", "no outline Gerber found in the zip, so the placement file's origin wasn't checked")
    else:
        g = zf.read(name).decode(errors="replace")
        scale = 10 ** int(re.search(r"%FS[LT][AI]X\d(\d)", g).group(1)) / (25.4 if "%MOIN*%" in g else 1)
        xs = [int(v) / scale for v in re.findall(r"^(?:G0[1-3])?X(-?\d+)", g, re.M)]
        ys = [int(v) / scale for v in re.findall(r"^(?:G0[1-3])?(?:X-?\d+)?Y(-?\d+)", g, re.M)]
        out = [r for r, (x, y, _) in parts.items() if not (min(xs) - 5 < x < max(xs) + 5 and min(ys) - 5 < y < max(ys) + 5)]
        say("FAIL" if out else "ok", f"{len(out)} of {len(parts)} placed parts lie outside the Gerber outline "
            f"(X {min(xs):g} to {max(xs):g}, Y {min(ys):g} to {max(ys):g}) {out[:5]}")

# 2. rotations and centers against the board
fps = {f.GetReference(): f for f in board.GetFootprints()}
if parts:
    missing = [r for r in parts if r not in fps]
    say("FAIL" if missing else "ok", f"{len(missing)} placed parts are not on the board {missing[:5]}")
    both = [r for r in parts if r in fps]
    turned = [r for r in both if abs((parts[r][2] - fps[r].GetOrientationDegrees() + 180) % 360 - 180) > .5]
    say("ok" if turned else "LOOK", f"{len(turned)} of {len(both)} rotations differ from KiCad's"
        + ("" if turned else ": fine for some assemblers, but JLCPCB's library needs corrections for many parts"))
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
if parts and bom:
    say("FAIL" if set(parts) != bom else "ok", f"BOM and placement file: {sorted(bom - set(parts))[:8]} only in the BOM, "
        f"{sorted(set(parts) - bom)[:8]} only in the placement file")

# 3. via holes in SMD pads
smd = [p for p in board.GetPads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
hits, locked = [], 0
for v in (t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"):
    r = v.GetDrillValue() // 2 + pcbnew.FromMM(A.gap)
    on = [p for p in smd for lay in (pcbnew.F_Cu, pcbnew.B_Cu)
          if p.IsOnLayer(lay) and p.GetEffectiveShape(lay).Collide(v.GetPosition(), r)]
    if on and v.IsLocked():
        locked += 1
    elif on:
        hits.append(on[0].GetParentFootprint().GetReference() + "." + on[0].GetNumber())
say("FAIL" if hits else "ok", f"{len(hits)} via holes in or within {A.gap:g} mm of an SMD pad, plus {locked} locked ones {hits[:8]}")

# 4. holes to compare with data sheets
print("LOOK compare with each data sheet's recommended hole; a square pin needs its diagonal (1.41 x side) plus clearance:")
for r, f in sorted(fps.items()):
    d = sorted({round(mm(min(p.GetDrillSize())), 2) for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH})
    if d:
        print(f"     {r} {f.GetValue()}: {', '.join(map(str, d))} mm")
sys.exit(fails > 0)
