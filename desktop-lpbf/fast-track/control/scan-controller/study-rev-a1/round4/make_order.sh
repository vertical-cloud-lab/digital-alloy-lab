#!/usr/bin/env bash
# Round 4's order files, written by round 4's own export through its order gate.
#
#   bash make_order.sh [--stock] [<cache of JLC library records>]
#
# Nothing is ordered and nothing is signed in to: the steps read this folder and, with --stock, JLCPCB's and LCSC's
# public part pages.
#
#   1. export.py jlc into a scratch folder: a BOM and placement file straight from the board, for the fit to read.
#      (The gate may refuse this pass. That is expected when a part was moved or turned since the last fit.)
#   2. jlc_footprint_check.py: each part's JLCPCB footprint is fitted to the board's pads, which gives the rotation
#      and origin of each placement row. It needs JLCPCB's library record of every part number in the BOM in the
#      cache (default /tmp/dl/easyeda; fetch the missing ones with its --fetch option). The records themselves are
#      not kept in the repository; out/jlc_footprint_check/ holds what was derived from them.
#   3. assembly_checks.py --update-bodies: jlc_bodies.json (pads and body outline of each part) from the same cache,
#      so the gate checks every part with its own record.
#   4. export.py gerbers jlc --dest order: the Gerber zip, BOM and placement file, written only if the gate passes.
#   5. order/SHA256SUMS.
#   6. With --stock: order/stock.csv (part-checks/stock_read.py: live stock of every BOM line).
#   7. order_form.py: order/ORDER-FORM.md, what to enter on JLCPCB's form, with the three upload files' hashes.
set -euo pipefail
cd "$(dirname "$0")"
STOCK=0; CACHE=/tmp/dl/easyeda
for a in "$@"; do
  if [ "$a" = --stock ]; then STOCK=1; else CACHE=$a; fi
done
HERE=$(pwd)
STAGE=$(mktemp -d)
trap 'rm -rf "$STAGE"' EXIT
quiet() { grep -v "Debug: Adding duplicate" || true; }

echo "1. BOM and placement file straight from the board"
python3 export.py jlc --dest "$STAGE/dry" > "$STAGE/dry.log" 2>&1 || true
REFUSED=$(sed -n 's/.*the refused set is in \(.*\))$/\1/p' "$STAGE/dry.log")
if [ -n "$REFUSED" ]; then SRC="$REFUSED/jlc"; else SRC="$STAGE/dry/jlc"; fi
mkdir -p "$STAGE/in"
cp "$SRC/scan-controller-bom.csv" "$SRC/scan-controller-cpl.csv" "$STAGE/in/"
[ -n "$REFUSED" ] && rm -rf "$REFUSED"

echo "2. footprint fit"
MISSING=$(python3 - "$STAGE/in/scan-controller-bom.csv" "$CACHE" <<'PY'
import csv, os, sys
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")))
key = next(k for k in rows[0] if "LCSC" in k.upper())
print(" ".join(sorted({r[key].strip() for r in rows if r[key].strip()
                       and not os.path.exists(os.path.join(sys.argv[2], r[key].strip() + ".json"))})))
PY
)
if [ -n "$MISSING" ]; then
  echo "   no library record in $CACHE for: $MISSING"
  echo "   fetch them first: python3 -I jlc_footprint_check.py scan-controller.kicad_pcb <bom> <out> --cpl <cpl> --cache $CACHE --sch-dir . --fetch"
  exit 3
fi
python3 -I jlc_footprint_check.py scan-controller.kicad_pcb "$STAGE/in/scan-controller-bom.csv" out/jlc_footprint_check \
    --cpl "$STAGE/in/scan-controller-cpl.csv" --cache "$CACHE" --sch-dir . 2>&1 | tail -1

echo "3. body records"
python3 -I assembly_checks.py scan-controller.kicad_pcb --update-bodies --bom "$STAGE/in/scan-controller-bom.csv" \
    --cache "$CACHE" 2>&1 | tail -1

echo "4. order files through the gate"
rm -rf order
set +e
python3 export.py gerbers jlc --dest order > "$STAGE/export.log" 2>&1; RC=$?
set -e
quiet < "$STAGE/export.log" | sed -n '/kicad_drc/,$p' | cut -c1-300
# scratch paths out of the records that are kept
for f in out/jlc_footprint_check/SUMMARY.md out/jlc_footprint_check/result.json out/assembly_checks/SUMMARY.md \
         out/assembly_checks/assembly_checks.json order/jlc/ORDER-CHECKS.md order/jlc/order-checks.json; do
  [ -e "$f" ] && sed -i -e "s#$HERE/##g" -e "s#$STAGE/in/#<staged>/#g" -e "s#/tmp/scan-controller-order-[A-Za-z0-9_]*/#<staged>/#g" "$f"
done
if [ $RC -ne 0 ]; then echo "no order files written (export.py returned $RC)"; exit $RC; fi

echo "5. checksums"
(cd order && find . -type f ! -name SHA256SUMS ! -name stock.csv ! -name ORDER-FORM.md | sort | sed 's#^\./##' | xargs sha256sum > SHA256SUMS)
wc -l < order/SHA256SUMS | xargs echo "   files listed in order/SHA256SUMS:"
if [ $STOCK = 1 ]; then
  echo "6. live stock of every BOM line (about 5 minutes)"
  set +e
  python3 part-checks/stock_read.py order/jlc/scan-controller-bom.csv order/stock.csv --pages > "$STAGE/stock.log" 2>&1; SRC_RC=$?
  set -e
  tail -4 "$STAGE/stock.log"
  echo "   stock_read.py returned $SRC_RC (0: every line in stock for 5 boards; 2: a line is short; 3: the site refused the runner)"
  [ $SRC_RC -eq 0 ] || exit $SRC_RC
fi
echo "7. order-form notes"
/usr/bin/python3 order_form.py
echo "order files: $HERE/order"
