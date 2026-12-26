#!/usr/bin/env bash
# Round 2 with the via fixes of ../REPORT.md (findings 3 and 4) made, as a candidate board with its order files.
#
#   bash make_round2b.sh [out dir]          (default: round2b/ beside this script)
#
# 1. The pcb-design skill's via mover (PR 650) once more, at 0.20 mm. Round 2 ran it at 0.10 mm, which left 18 via
#    holes 0.10 to 0.16 mm from a soldered pad.
# 2. move_between_pad_vias.py for the 10 vias the mover leaves between the two pads of a fitted 0603 or 0805.
# 3. Gerbers and drill files with kicad/export.py's options, zipped.
# ../../../round2/ is read and never written. Needs KiCad 9 (kicad-cli and its Python) and a fetched origin/skill/pcb-design.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
STUDY=$(cd "$HERE/../../.." && pwd)
OUT=$(realpath -m "${1:-$HERE/round2b}")
WORK=$(mktemp -d)
mkdir -p "$OUT"
SKILL=6d2e137f4147724a1a5357e0a21d3467107eaab2      # head of skill/pcb-design (PR 650) on 2026-12-25
git -C "$HERE" show "$SKILL:.claude/skills/pcb-design/scripts/move_vias_off_pads.py" > "$WORK/move_vias_off_pads.py"
echo "655ad0c3655a0ffb4829dcbbb7fe3fa4d4c663cafcb2ece474399e0bb75301f7  $WORK/move_vias_off_pads.py" | sha256sum -c - > /dev/null
cp "$STUDY/round2/round2.kicad_pcb" "$WORK/round2.kicad_pcb"
cp "$STUDY/round2/round2.kicad_pro" "$WORK/round2.kicad_pro"
(cd "$WORK" && python3 move_vias_off_pads.py round2.kicad_pcb step1.kicad_pcb --gap 0.20 2>&1 | grep -v "Debug: Adding" | tail -6)
python3 "$HERE/move_between_pad_vias.py" "$WORK/step1.kicad_pcb" "$WORK/round2b.kicad_pcb" 2>&1 | grep -v "Debug: Adding"
cp "$WORK/round2b.kicad_pcb" "$OUT/"
cp "$STUDY/round2/round2.kicad_pro" "$OUT/round2b.kicad_pro"      # the project is round 2's, unchanged
cp "$WORK/step1.moves.json" "$OUT/moves-1-mover-at-0.20.json"
cp "$WORK/round2b.moves.json" "$OUT/moves-2-between-pads.json"
# round 2's rule, raised from 0.10 to 0.20 mm, so KiCad's DRC holds the board to what was fixed
sed 's/(min 0.1mm)/(min 0.2mm)/' "$STUDY/round2/round2.kicad_dru" > "$OUT/round2b.kicad_dru"
G="$WORK/gerbers"; mkdir -p "$G"
L="F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
kicad-cli pcb export gerbers --layers "$L" --subtract-soldermask --no-x2 --no-netlist -o "$G/" "$WORK/round2b.kicad_pcb" > /dev/null
kicad-cli pcb export drill --format excellon --excellon-separate-th --excellon-units mm -o "$G/" "$WORK/round2b.kicad_pcb" > /dev/null
rm -f "$OUT/rev-a1-round2b-gerbers.zip"
(cd "$G" && zip -q -X "$OUT/rev-a1-round2b-gerbers.zip" round2b-*)
rm -f "$OUT"/*.kicad_prl
rm -rf "$WORK"
echo "wrote $OUT: $(ls "$OUT" | tr '\n' ' ')"
