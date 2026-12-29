#!/usr/bin/env bash
# Adversarial pass 2 (board): the order zip against a fresh plot of the board (all 16 files, drill maps and job file
# included), the zip against order/gerbers/, SHA256SUMS, and KiCad DRC with schematic parity. Works in a scratch copy
# under /tmp/advD (or $ADV_SCRATCH); writes nothing in the repo. Usage: bash zip_and_drc.sh > results/zip_and_drc.txt
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
R6=$(cd "$HERE/../../.." && pwd)
T=${ADV_SCRATCH:-/tmp/advD}/zipdrc
rm -rf "$T" && mkdir -p "$T/proj" "$T/plot" "$T/zip"
cp "$R6"/scan-controller.kicad_{pcb,pro,dru} "$R6"/*.kicad_sch "$R6"/fp-lib-table "$R6"/sym-lib-table "$T/proj/"
cp -r "$R6/lib" "$T/proj/"
cd "$T/proj"
# the same options as round6/export.py gerbers()
kicad-cli pcb export gerbers --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts \
  --subtract-soldermask --no-x2 --no-netlist -o "$T/plot/" scan-controller.kicad_pcb >/dev/null 2>&1
kicad-cli pcb export drill --format excellon --excellon-separate-th --excellon-units mm --generate-map \
  --map-format gerberx2 -o "$T/plot/" scan-controller.kicad_pcb >/dev/null 2>&1
(cd "$T/zip" && unzip -q "$R6/order/scan-controller-gerbers.zip")
echo "board sha256: $(sha256sum "$R6/scan-controller.kicad_pcb" | cut -c1-64)"
echo "zip members: $(ls "$T/zip" | wc -l); fresh plot files: $(ls "$T/plot" | wc -l)"
for f in $(ls "$T/zip"); do
  n=$(diff <(grep -v -i 'date' "$T/zip/$f") <(grep -v -i 'date' "$T/plot/$f") | grep -c '^[<>]' || true)
  same=$(cmp -s "$T/zip/$f" "$R6/order/gerbers/$f" && echo "byte-identical to order/gerbers" || echo "DIFFERS from order/gerbers")
  echo "  $f: lines differing from the fresh plot, date lines left out: $n; $same"
done
echo "lines that differ at all (first file shown): "; diff "$T/zip/scan-controller-F_Cu.gtl" "$T/plot/scan-controller-F_Cu.gtl" | grep "^[<>]" | sed "s/^/    /" || true
echo "SHA256SUMS:"; (cd "$R6/order" && sha256sum -c SHA256SUMS | awk '{print $NF}' | sort | uniq -c | sed 's/^/  /')
kicad-cli pcb drc --schematic-parity --all-track-errors --severity-all --format json -o "$T/drc.json" scan-controller.kicad_pcb >/dev/null 2>&1 || true
python3 - "$T/drc.json" <<'EOF'
import json, sys
from collections import Counter
d = json.load(open(sys.argv[1]))
v = d.get("violations", [])
print("DRC: errors", sum(1 for x in v if x["severity"] == "error"), "| warnings", sum(1 for x in v if x["severity"] == "warning"),
      dict(Counter(x["type"] for x in v if x["severity"] == "warning")), "| unconnected", len(d.get("unconnected_items", [])),
      "| parity", len(d.get("schematic_parity", [])))
EOF
