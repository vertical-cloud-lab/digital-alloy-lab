#!/usr/bin/env bash
# Round 6 order-file review: run everything from a clean checkout.
#   run_all.sh STUDY_DIR SCRATCH_DIR [OUT_DIR]
# STUDY_DIR is .../scan-controller/study-rev-a1 (the order is read from STUDY_DIR/round6, nothing is written there),
# SCRATCH_DIR is a new or empty folder (the zip is unpacked in it), OUT_DIR gets results.json and img/ (default:
# the folder above this script). Needs python3 with numpy, scipy, shapely and Pillow, plus kicad-cli and gerbv.
# The EasyEDA step only uses records that are already in SCRATCH_DIR/easyeda (one JSON per LCSC number). To get
# them (network, public endpoint, no sign-in; it stops at the first refusal, so it may need several runs):
#   python3 -I -B fetch_easyeda.py --bom STUDY_DIR/round6/order/jlc/scan-controller-bom.csv --out-dir SCRATCH_DIR/easyeda
set -euo pipefail
S=$(cd "$1" && pwd); W=$2; HERE=$(cd "$(dirname "$0")" && pwd); OUT=${3:-$HERE/..}
PY="python3 -I -B"
mkdir -p "$W"; W=$(cd "$W" && pwd)
mkdir -p "$W/sch" "$W/json" "$W/planted" "$W/raster" "$W/views" "$W/easyeda"
rm -rf "$W/zip"; mkdir "$W/zip"
O=$S/round6/order
kicad-cli sch export netlist --format kicadsexpr --output "$W/sch/netlist.net" "$S/round6/scan-controller.kicad_sch" >/dev/null
$PY "$HERE/inventory.py" --zip "$O/scan-controller-gerbers.zip" --sums "$O/SHA256SUMS" --gerber-dir "$O/gerbers" \
    --bom "$O/jlc/scan-controller-bom.csv" --cpl "$O/jlc/scan-controller-cpl.csv" --scratch "$W/zip" --out "$W/json/inventory.json"
C=(--gerbers "$W/zip" --netlist "$W/sch/netlist.net" --cpl "$O/jlc/scan-controller-cpl.csv" --bom "$O/jlc/scan-controller-bom.csv"
   --lib /usr/share/kicad/footprints --lib "$S/round6/lib" --board-file "$S/round6/scan-controller.kicad_pcb")
$PY "$HERE/netlist_check.py" "${C[@]}" --out "$W/json/netlist_result.json"
$PY "$HERE/raster_check.py" "${C[@]}" --scratch "$W/raster" --out "$W/json/raster_result.json"
for t in "erode 2" "erode 4" "erode 5" "dilate 3" "dilate 4"; do
  set -- $t
  $PY "$HERE/raster_check.py" "${C[@]}" --scratch "$W/raster" --"$1" "$2" --out "$W/json/raster_$1$2.json" >/dev/null || true
done
$PY "$HERE/plant_faults.py" "${C[@]}" --scratch "$W/planted" --out "$W/json/planted.json"
$PY "$HERE/clearances.py" --gerbers "$W/zip" --out "$W/json/clearances.json" >/dev/null
$PY "$HERE/bom_cpl_check.py" "${C[@]}" --design "$S/round6/design.py" --out "$W/json/bom_cpl.json" >/dev/null
$PY "$HERE/easyeda_check.py" "${C[@]}" --easyeda "$W/easyeda" --out "$W/json/easyeda.json" >/dev/null
$PY "$HERE/boardfile_crosscheck.py" "${C[@]}" --out "$W/json/crosscheck.json" >/dev/null
$PY "$HERE/render_views.py" --gerbers "$W/zip" --scratch "$W/views" --out-dir "$OUT/img"
$PY "$HERE/make_results.py" --work "$W/json" --out "$OUT/results.json"
