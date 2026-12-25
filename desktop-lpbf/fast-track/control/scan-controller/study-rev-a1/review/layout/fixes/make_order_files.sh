#!/usr/bin/env bash
# Order files (Gerber zip, BOM, placement file) for any candidate board, written by the repo's own export through
# its order gate, in a scratch copy. Nothing in kicad/ or beside the board is changed.
#
#   bash make_order_files.sh <board.kicad_pcb> <work dir> [<cache of JLC library records>]
#
# Steps, each of which was found to be needed on 2026-12-25:
#   1. A scratch copy of kicad/ with the candidate as scan-controller.kicad_pcb, and its rule and project files
#      (same name as the board, beside it) in place of rev A's.
#   2. Patches 01 and 02. Patch 01 changes U50's number in the BOM, in jlc_parts.py, in jlc_bodies.json and in
#      out/jlc_parts.json. The last one matters: export.py writes the BOM from that stored table, so without it a
#      rerun of the export puts C16360 back.
#   2b. With RESOLVE=1 in the environment: kicad/jlc_parts.py is run in the scratch copy (it needs the network). It
#      writes the stored table again from JLC's live library and checks every line's stock, as on the day of an
#      order. For a board whose part numbers changed (round 4: U20, U21, Q2) this is the step that puts the new
#      numbers into the BOM, after design.py and the resolver's PICKS have them; without it the export writes the
#      numbers of the stored table.
#   3. If a cache of JLC's library records is given (one <LCSC>.json per part number, as
#      kicad/jlc_footprint_check.py --fetch saves them; it must hold every number in the patched BOM, C2859595
#      included, or that part's row falls back to KiCad's rotation and the gate refuses it): the footprint fit is
#      run again on the candidate. export.py
#      takes each placement row's rotation and origin from that stored fit, which is rev A's. A part that was turned
#      keeps its old rotation otherwise, and the gate then refuses the files (cpl_landing). A board with no part
#      moved or turned (round 2, round 2b) does not need this step.
#   4. python3 export.py gerbers jlc --dest <work dir>/order: the files are written only if the gate passes.
# Prints the gate's table, and the placement and BOM rows that differ from the released files.
set -euo pipefail
PCB=$(realpath "$1"); W=$(realpath -m "$2"); CACHE=${3:-}
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE" && git rev-parse --show-toplevel)
SC=desktop-lpbf/fast-track/control/scan-controller
N=$(basename "$PCB" .kicad_pcb); D=$(dirname "$PCB")
rm -rf "$W"; mkdir -p "$W/root/$SC/design"
cp -r "$ROOT/$SC/kicad" "$W/root/$SC/"; rm -rf "$W/root/$SC/kicad/renders" "$W/root/$SC/kicad/__pycache__"
cp "$ROOT/$SC/design/board_spec.json" "$W/root/$SC/design/"
K="$W/root/$SC/kicad"
cp "$PCB" "$K/scan-controller.kicad_pcb"
for e in kicad_dru kicad_pro; do [ -e "$D/$N.$e" ] && cp "$D/$N.$e" "$K/scan-controller.$e"; done
(cd "$W/root" && git apply -p1 "$HERE/01-u50-part-number.patch" && git apply -p1 "$HERE/02-order-gate-bare-test-pads.patch")
cd "$K"
if [ "${RESOLVE:-0}" = 1 ]; then
  cp out/jlc_parts.json "$W/jlc_parts.before.json"
  python3 jlc_parts.py > "$W/resolve.log" 2>&1
  echo "jlc_parts.py, read at $(date -u +%H:%M:%S) UTC:"; cut -c1-200 "$W/resolve.log"
  python3 - "$W/jlc_parts.before.json" out/jlc_parts.json <<'PY'
import json, sys
a, b = (json.load(open(f))["refs"] for f in sys.argv[1:3])
d = sorted(r for r in set(a) | set(b) if (a.get(r) or {}).get("lcsc") != (b.get(r) or {}).get("lcsc"))
print("part numbers the fresh table has differently from the stored one:", len(d),
      " ".join(f"{r}:{(a.get(r) or {}).get('lcsc')}->{(b.get(r) or {}).get('lcsc')}" for r in d))
PY
fi
if [ -n "$CACHE" ]; then
  python3 jlc_footprint_check.py scan-controller.kicad_pcb out/jlc/scan-controller-bom.csv out/jlc_footprint_check \
      --cpl out/jlc/scan-controller-cpl.csv --cache "$(realpath "$CACHE")" --sch-dir . > "$W/fit.log" 2>&1
  tail -1 "$W/fit.log"
fi
set +e
python3 export.py gerbers jlc --dest "$W/order" > "$W/export.log" 2>&1; RC=$?
set -e
grep -v "Debug: Adding duplicate" "$W/export.log" | sed -n '/kicad_drc/,$p' | cut -c1-300
if [ $RC -ne 0 ]; then echo "no order files written (export.py returned $RC)"; exit $RC; fi
for f in cpl bom; do
  [ $f = cpl ] && echo "placement rows that differ from the released file:" || echo "BOM rows that differ from the released file:"
  d=$(diff <(sort "$ROOT/$SC/kicad/out/jlc/scan-controller-$f.csv") <(sort "$W/order/jlc/scan-controller-$f.csv") | grep '^[<>]' || true)
  [ -n "$d" ] && echo "$d" || echo "  none"
done
sed -i "s#$W/#<work dir>/#g" "$W/order/jlc/ORDER-CHECKS.md" "$W/order/jlc/order-checks.json" 2>/dev/null || true
echo "order files: $W/order"
