#!/usr/bin/env bash
# Is an order zip exactly a plot of the board file beside it?
#
#   zip_vs_fresh_plot.sh <board.kicad_pcb> <gerbers.zip> <work dir> [out.json]
#
# Plots the board afresh with the order export's options (the eleven layers, mask subtracted from silkscreen,
# attributes as comments, no netlist attributes; Excellon in mm with plated and unplated holes apart) and compares
# every file in the zip with the fresh one, line by line. Three things are left out of the comparison, because they
# differ between two plots of one board: line endings, the creation date, and KiCad's build string. A zip made from
# an older state of the board, or edited after plotting, shows up as differing lines. Nothing is written beside the
# board or the zip.
set -euo pipefail
PCB=$(realpath "$1"); ZIP=$(realpath "$2"); W=$(realpath -m "$3"); OUT=${4:-}
rm -rf "$W"; mkdir -p "$W/zip" "$W/fresh" "$W/proj"
N=$(basename "$PCB" .kicad_pcb)
cp "$PCB" "$W/proj/"; for e in kicad_pro kicad_dru; do [ -e "$(dirname "$PCB")/$N.$e" ] && cp "$(dirname "$PCB")/$N.$e" "$W/proj/"; done
(cd "$W/zip" && unzip -q "$ZIP")
L="F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
kicad-cli pcb export gerbers --layers "$L" --subtract-soldermask --no-x2 --no-netlist -o "$W/fresh/" "$W/proj/$N.kicad_pcb" > "$W/plot.log" 2>&1
kicad-cli pcb export drill --format excellon --excellon-separate-th --excellon-units mm -o "$W/fresh/" "$W/proj/$N.kicad_pcb" >> "$W/plot.log" 2>&1
python3 - "$W" "$ZIP" "$PCB" "$OUT" <<'PYEOF'
import hashlib, json, os, re, sys
W, ZIP, PCB, OUT = sys.argv[1:5]
skip = re.compile(r'CreationDate|^G04 Created|^; DRILL file|GenerationSoftware|"Version"')
def lines(p):
    return [l for l in open(p, newline="").read().replace("\r\n", "\n").split("\n") if not skip.search(l)]
rows, total = [], 0
zf, ff = sorted(os.listdir(f"{W}/zip")), sorted(os.listdir(f"{W}/fresh"))
for f in zf:
    if f not in ff:
        rows.append({"file": f, "in_fresh_plot": False}); total += 1; continue
    a, b = lines(f"{W}/zip/{f}"), lines(f"{W}/fresh/{f}")
    n = sum(1 for x, y in zip(a, b) if x != y) + abs(len(a) - len(b))
    total += n
    rows.append({"file": f, "lines_compared": len(a), "differing_lines": n})
res = {"board_sha256": hashlib.sha256(open(PCB, "rb").read()).hexdigest(), "zip_sha256": hashlib.sha256(open(ZIP, "rb").read()).hexdigest(),
       "files_in_zip": len(zf), "files_in_fresh_plot": len(ff), "only_in_fresh_plot": [f for f in ff if f not in zf],
       "left_out_of_the_comparison": ["line endings", "creation date", "KiCad build string"],
       "differing_lines_total": total, "files": rows}
for r in rows:
    print("  ", r)
print("files in zip", len(zf), "| in fresh plot", len(ff), "| differing lines in all:", total)
if OUT:
    json.dump(res, open(OUT, "w"), indent=1)
PYEOF
