#!/usr/bin/env bash
# Rerun the repo's own crosstalk model (sim/si/) on any board, in a scratch copy so that sim/si/out is not touched.
#
#   scripts/crosstalk_rerun.sh <scan-controller folder> <name>=<board.kicad_pcb> [<name>=<board.kicad_pcb> ...] <out.json>
#
# For each board: extract_board.py (pcbnew) -> routed_geometry.py -> crosstalk.py (fieldsolve2d and ngspice), then
# pairs.py, rs422_routed.py, ringing.py and barrier.py. crosstalk_compare.py lists the worst pairs and what changed
# between the first board and the others; si_compare.py does the same for the RS-422 pairs, ringing and the barrier
# (it writes <out>.si.json).
# Needs KiCad's python, numpy, scipy, shapely, matplotlib and ngspice. Under a minute per board.
set -euo pipefail
SC=$(realpath "$1"); shift
OUT=$(realpath -m "${@: -1}")
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=$(mktemp -d /tmp/xtalk.XXXXXX)
args=(); si=()
for pair in "${@:1:$#-1}"; do
  name=${pair%%=*}; board=$(realpath "${pair#*=}")
  T=$WORK/$name/scan-controller
  mkdir -p "$T/sim" "$T/kicad" "$T/enclosure/out" "$WORK/$name/scratch"
  cp "$SC/enclosure/out/enclosure.json" "$T/enclosure/out/"
  cp -r "$SC/sim/si" "$T/sim/si"
  cp "$SC"/kicad/*.py "$SC"/kicad/*.json "$T/kicad/"
  cp "$board" "$WORK/$name/board.kicad_pcb"
  ( cd "$T/sim/si" && export SCX_SI_SCRATCH=$WORK/$name/scratch MPLBACKEND=Agg \
      && python3 extract_board.py "$WORK/$name/board.kicad_pcb" > "$WORK/$name/extract.log" 2>&1 \
      && python3 routed_geometry.py > "$WORK/$name/geometry.log" 2>&1 \
      && python3 crosstalk.py > "$WORK/$name/crosstalk.log" 2>&1 \
      && for s in pairs.py rs422_routed.py ringing.py barrier.py; do python3 $s > "$WORK/$name/${s%.py}.log" 2>&1; done )
  args+=("$name=$T/sim/si/out/crosstalk.json=$WORK/$name/scratch/board_geom.json")
  si+=("$name=$T/sim/si/out")
done
python3 "$HERE/crosstalk_compare.py" "$SC/sim/si/out/crosstalk.json" "${args[@]}" "$OUT"
python3 "$HERE/si_compare.py" "$SC/sim/si/out" "${si[@]}" "${OUT%.json}.si.json"
echo "scratch: $WORK"
