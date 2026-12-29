#!/usr/bin/env bash
# Every check of this review that applies to a changed board, run on round2b/ against round 2.
#
#   bash check_round2b.sh <work dir>        (scratch; results are copied to round2b/checks/)
#
# 1. ../scripts/check_board.sh: KiCad DRC with schematic parity (rule at 0.20 mm), the netlist rebuilt from freshly
#    plotted Gerbers, via distances, every difference from round 2's board file, JLCPCB's published limits (measured,
#    and by KiCad's rule engine), copper near the mounting holes, sharp corners, and whether the pours are current.
# 2. On the files inside round2b's order zip: the netlist rebuilt two ways (vector, and gerbv bitmaps), and a
#    picture comparison with round 2's order zip, layer by layer.
# 3. Isolation, spacing, rings, holes and edge distances from the zip's Gerbers.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); S="$HERE/../scripts"; STUDY=$(cd "$HERE/../../.." && pwd); K=$(cd "$STUDY/../kicad" && pwd)
W=$(realpath -m "$1"); rm -rf "$W"; mkdir -p "$W/sch" "$W/r2zip" "$W/r2bzip" "$W/raster" "$W/img"
cp -r "$K"/*.kicad_sch "$K/scan-controller.kicad_pro" "$K/fp-lib-table" "$K/lib" "$W/sch/"
cp "$HERE/round2b/round2b.kicad_dru" "$W/sch/scan-controller.kicad_dru"
kicad-cli sch export netlist --format kicadsexpr -o "$W/sch.net" "$W/sch/scan-controller.kicad_sch" > /dev/null 2>&1
python3 "$S/dump_board.py" "$STUDY/round2/round2.kicad_pcb" "$W/round2.json" > /dev/null 2>&1
bash "$S/check_board.sh" "$HERE/round2b/round2b.kicad_pcb" "$W/board" "$W/sch" "$W/sch.net" "$W/round2.json" | cut -c1-260 | tee "$W/summary.txt"
(cd "$W/r2zip" && unzip -q "$STUDY/round2/rev-a1-round2-gerbers.zip"); (cd "$W/r2bzip" && unzip -q "$HERE/round2b/rev-a1-round2b-gerbers.zip")
D="$W/board/out/board.json"
python3 "$S/gerber_netlist.py" "$W/r2bzip" round2b "$D" "$W/sch.net" "$W/zip_gerber_netlist.json" > "$W/zip_gerber_netlist.log" 2>&1
python3 "$S/raster_netlist.py" "$W/r2bzip" round2b "$D" "$W/sch.net" "$W/raster" "$W/zip_raster_netlist.json" > "$W/zip_raster_netlist.log" 2>&1
python3 "$S/gerber_image_diff.py" "$W/r2zip" round2 "$W/r2bzip" round2b "$W/board/out/compare.json" "$W/img" "$W/zip_image_diff.json" 20 "$W/zip_image_diff.png" "$D" > "$W/zip_image_diff.log" 2>&1
python3 "$S/copper_checks.py" "$W/r2bzip" round2b "$D" "$W/sch.net" "$K" "$W/zip_copper_checks.json" > "$W/zip_copper_checks.log" 2>&1
python3 - "$W" "$HERE/../out/copper_checks_round2.json" <<'PYEOF' | tee -a "$W/summary.txt"
import json, sys
W = sys.argv[1]
g = json.load(open(f"{W}/zip_gerber_netlist.json")); r = json.load(open(f"{W}/zip_raster_netlist.json"))
print("order zip, vector netlist:", g["schematic_nets"], "nets,", g["schematic_pins"], "pins | shorts", len(g["shorts"]), "| opens", len(g["opens"]),
      "| pins missing", len(g["schematic_pins_missing_on_board"]), "| plated holes", g["plated_holes"])
print("order zip, bitmap netlist at", r["um_per_pixel"], "um per pixel: shorts", r["shorts"], "| opens", r["opens"], "| pins not found", r["schematic_pins_not_found"])
print("order zip against round 2's order zip, pictures at 20 um per pixel:")
for line in open(f"{W}/zip_image_diff.log"):
    if "differing" in line:
        print("   ", line.rstrip())
c = json.load(open(f"{W}/zip_copper_checks.json")); a = json.load(open(sys.argv[2]))
same = lambda k: "same as round 2" if c[k] == a[k] else "DIFFERS from round 2"
gaps = [g["any_layer_to_any_layer"] for g in c["domain_gaps_mm"] if "CHASSIS" not in (g["a"], g["b"])]
print("order zip, copper checks:")
print("    smallest copper gap between two isolated domains, any layer to any layer:", min(gaps), "mm;", same("domain_gaps_mm"))
print("    different-net spacing, smallest per layer:", {l: v["min_mm"] for l, v in c["different_net_spacing"].items()},
      "(round 2:", {l: v["min_mm"] for l, v in a["different_net_spacing"].items()}, ")")
print("    smallest ring:", min(c["annular_ring_min"].values()), "mm;", same("annular_ring_min"))
print("    holes: closest pair", c["hole_to_hole"]["min_mm"], "mm (round 2", a["hole_to_hole"]["min_mm"], "); hole wall to other-net copper",
      c["hole_wall_to_other_net_copper"]["min_mm"], "mm (round 2", a["hole_wall_to_other_net_copper"]["min_mm"], ")")
print("    copper to board edge:", c["copper_to_board_edge_mm"], ";", same("copper_to_board_edge_mm"))
PYEOF
mkdir -p "$HERE/round2b/checks"
cp "$W/summary.txt" "$HERE/round2b/checks/SUMMARY.txt"
cp "$W/board/out/drc.json" "$HERE/round2b/checks/kicad_drc.json"
cp "$W/board/out/compare.json" "$HERE/round2b/checks/against_round2.json"
cp "$W/board/out/via_pad.json" "$W/board/out/via_other_net.json" "$W/board/out/vias_between_pads.json" "$HERE/round2b/checks/"
cp "$W/board/out/jlc_table.json" "$W/board/out/jlc_drc.json" "$W/board/out/mounting_holes.json" "$W/board/out/sharp_corners.json" "$W/board/out/refill_check.json" "$HERE/round2b/checks/"
cp "$W/zip_gerber_netlist.json" "$W/zip_raster_netlist.json" "$W/zip_image_diff.json" "$W/zip_copper_checks.json" "$HERE/round2b/checks/"
# name the inputs by what they are, not by the scratch folder
sed -i "s#$W/board/out/board.json#round2b.kicad_pcb#g; s#$W/r2bzip#rev-a1-round2b-gerbers.zip#g; s#$W/r2zip#rev-a1-round2-gerbers.zip#g; s#$W/#scratch/#g" "$HERE"/round2b/checks/*.json "$HERE"/round2b/checks/SUMMARY.txt
