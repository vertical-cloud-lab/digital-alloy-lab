#!/usr/bin/env bash
# The whole check chain on one candidate board, in a scratch folder.
#
#   check_board.sh <board.kicad_pcb> <work dir> <schematic dir> <schematic netlist .net> [reference dump json]
#
# <schematic dir> holds scan-controller.kicad_sch and its sheets, the project file and the rule file the board is
# checked with (copied, never changed). <schematic netlist> is what the copper is compared with: a netlist exported
# from that schematic, or one written for a changed circuit. Steps:
#   1. KiCad DRC with schematic parity (the board is copied in under the schematic's name);
#   2. Gerbers and drill files plotted with export.py's options;
#   3. the netlist rebuilt from those Gerbers alone and compared with the netlist given;
#   4. via-to-pad distances, vias beside other nets' pads, vias between a two-pad part's pads;
#   5. if a reference dump is given: every difference from it;
#   6. JLCPCB's published limits, twice: each row measured from the board (jlc_table.py), and KiCad's rule engine with
#      the limits as its rule file (jlc_drc.py with jlc_limits.kicad_dru);
#   7. copper near the mounting holes, sharp track corners, and whether the pours are current (a refill changes nothing).
# Results go to <work dir>/out; a short summary is printed.
set -euo pipefail
PCB=$(realpath "$1"); W=$(realpath -m "$2"); SCH=$(realpath "$3"); NET=$(realpath "$4"); REF=${5:-}
HERE=$(cd "$(dirname "$0")" && pwd)
rm -rf "$W/proj" "$W/gerbers" "$W/out"; mkdir -p "$W/proj" "$W/gerbers" "$W/out"
cp -r "$SCH"/*.kicad_sch "$SCH"/scan-controller.kicad_pro "$W/proj/" 2>/dev/null
[ -e "$SCH/fp-lib-table" ] && cp "$SCH/fp-lib-table" "$W/proj/"; [ -d "$SCH/lib" ] && cp -r "$SCH/lib" "$W/proj/"
DRU=$(dirname "$PCB")/$(basename "$PCB" .kicad_pcb).kicad_dru
[ -e "$DRU" ] || DRU="$SCH/scan-controller.kicad_dru"
cp "$DRU" "$W/proj/scan-controller.kicad_dru"
cp "$PCB" "$W/proj/scan-controller.kicad_pcb"
B="$W/proj/scan-controller.kicad_pcb"
kicad-cli pcb drc --schematic-parity --all-track-errors --severity-all --format json -o "$W/out/drc.json" "$B" > "$W/out/drc.log" 2>&1 || true
L="F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
kicad-cli pcb export gerbers --layers "$L" --subtract-soldermask --no-x2 --no-netlist -o "$W/gerbers/" "$B" > "$W/out/plot.log" 2>&1
kicad-cli pcb export drill --format excellon --excellon-separate-th --excellon-units mm -o "$W/gerbers/" "$B" >> "$W/out/plot.log" 2>&1
python3 "$HERE/dump_board.py" "$PCB" "$W/out/board.json" > /dev/null 2>&1
python3 "$HERE/gerber_netlist.py" "$W/gerbers" scan-controller "$W/out/board.json" "$NET" "$W/out/gerber_netlist.json" > "$W/out/gerber_netlist.log" 2>&1 || true
python3 "$HERE/via_pad_distance.py" "$W/gerbers" scan-controller "$W/out/board.json" "$W/out/via_pad.json" > "$W/out/via_pad.log" 2>&1 || true
python3 "$HERE/via_other_net.py" "$W/out/board.json" "$W/out/board.json" "$W/out/via_other_net.json" 0.30 > "$W/out/via_other_net.log" 2>&1 || true
python3 "$HERE/vias_between_pads.py" "$W/out/board.json" "$W/out/vias_between_pads.json" > "$W/out/vias_between_pads.log" 2>&1 || true
if [ -n "$REF" ]; then python3 "$HERE/compare_boards.py" "$REF" "$W/out/board.json" "$W/out/compare.json" > "$W/out/compare.log" 2>&1 || true; fi
python3 "$HERE/jlc_table.py" "board=$W/out/board.json" "$W/out/jlc_table.json" > "$W/out/jlc_table.log" 2>&1 || true
python3 "$HERE/jlc_drc.py" "$HERE/jlc_limits.kicad_dru" "board=$B" "$W/out/jlc_drc.json" > "$W/out/jlc_drc.log" 2>&1 || true
python3 "$HERE/mounting_holes.py" "$W/out/board.json" "$W/out/mounting_holes.json" > "$W/out/mounting_holes.log" 2>&1 || true
python3 "$HERE/sharp_corners.py" "board=$W/out/board.json" "$W/out/sharp_corners.json" > "$W/out/sharp_corners.log" 2>&1 || true
mkdir -p "$W/refill" && cp "$B" "$W/refill/board.kicad_pcb" && cp "$W/proj/scan-controller.kicad_pro" "$W/refill/board.kicad_pro"
python3 "$HERE/refill_check.py" "$W/refill/board.kicad_pcb" "$W/out/refill_check.json" > "$W/out/refill_check.log" 2>&1 || true
python3 "$HERE/check_summary.py" "$W"
