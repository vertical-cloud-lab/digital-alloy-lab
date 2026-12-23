#!/usr/bin/env bash
# Reproduce the netlist review from the released Gerber zip (issue 551, 2026-12-23).
# Data goes to fresh directories under /tmp; this folder only holds the scripts and their outputs.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SC="$HERE/../../.."                       # scan-controller/
PY="${PY:-/tmp/venv/bin/python}"           # numpy, scipy, shapely, gerbonara, sexpdata, matplotlib, pillow
SCH="${SCH:-/tmp/review/schematic.json}"   # kicad-cli 9.0.8 netlist export of kicad/scan-controller.kicad_sch
G=/tmp/review/netlist/gerb W=/tmp/review/netlist/work R=/tmp/review/netlist/raster
mkdir -p "$G" "$W" "$R" /tmp/review/netlist/controls
sha256sum "$SC/kicad/out/scan-controller-gerbers.zip"   # expect 5414f062...8828
(cd "$G" && unzip -o -q "$SC/kicad/out/scan-controller-gerbers.zip")
"$PY" -I "$HERE/parse_gerbers.py" "$G" "$W"
"$PY" -I "$HERE/parse_pcb.py" "$SC/kicad/scan-controller.kicad_pcb" "$W"
"$PY" -I "$HERE/connectivity.py" "$W" "$SCH" "$HERE"
"$PY" -I "$HERE/barrier.py" "$W" "$SCH" "$HERE"
"$PY" -I "$HERE/mfg.py" "$W" "$HERE"
"$PY" -I "$HERE/via_in_pad.py" "$G" "$W" "$HERE"
for L in F_Cu.gtl In1_Cu.g1 In2_Cu.g2 B_Cu.gbl; do
  gerbv -x png -D 1270 -B 0 -b "#000000" -f "#FFFFFFFF" -o "$R/${L%%.*}.png" "$G/scan-controller-$L"
done
"$PY" -I "$HERE/raster_crosscheck.py" "$R" "$W" "$HERE"
"$PY" -I "$HERE/controls.py" "$W" "$SCH" /tmp/review/netlist/controls
"$PY" -I "$HERE/plot.py" "$W" "$HERE"
