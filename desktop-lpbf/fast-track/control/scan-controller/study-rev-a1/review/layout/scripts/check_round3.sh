#!/usr/bin/env bash
# An independent check of a round 3 board laid out on top of round 2. It uses nothing the layout script wrote
# except the board file itself.
#
#   bash check_round3.sh <round3.kicad_pcb> <work dir> [<dir to copy the results to>]
#
# 1. The reference: the round 3 netlist written from kicad/design.py and round3/circuit_a1.py alone
#    (round3_netlist.py), after proving that the same method reproduces rev A's schematic netlist.
# 2. KiCad DRC. Parity is run against rev A's schematic on purpose: the only issues it may report are round 3's own
#    changes (25 new parts, 9 pins on new nets, R33's value), and it must report all of them.
# 3. The board's pads against the reference, part by part and pad by pad, with a planted error to show it is caught.
#    Also what happened to round 2's copper: which tracks and vias were removed or moved, and on which nets.
# 4. The netlist rebuilt from freshly plotted Gerbers a second way (gerbv bitmaps), against the reference.
# 5. Isolation gaps, spacing, rings, holes and edge distances against round 2's.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); STUDY=$(cd "$HERE/../../.." && pwd); SC=$(cd "$STUDY/.." && pwd); K="$SC/kicad"
PCB=$(realpath "$1"); W=$(realpath -m "$2"); DEST=${3:-}
rm -rf "$W"; mkdir -p "$W/sch" "$W/ref" "$W/raster"
cp -r "$K"/*.kicad_sch "$K/scan-controller.kicad_pro" "$K/fp-lib-table" "$K/lib" "$W/sch/"
cp "$STUDY/round2/round2.kicad_dru" "$W/sch/scan-controller.kicad_dru"
kicad-cli sch export netlist --format kicadsexpr -o "$W/sch.net" "$W/sch/scan-controller.kicad_sch" > /dev/null 2>&1
{
echo "== 1. reference netlist (design.py + circuit_a1.py)"
python3 "$HERE/round3_netlist.py" "$SC" "$W/ref" "$W/sch.net" | cut -c1-600
python3 "$HERE/dump_board.py" "$STUDY/round2/round2.kicad_pcb" "$W/round2.json" > /dev/null 2>&1
echo "== 2. KiCad DRC (parity against rev A's schematic), Gerber netlist against the reference, via checks, differences from round 2"
bash "$HERE/check_board.sh" "$PCB" "$W/board" "$W/sch" "$W/ref/round3.net" "$W/round2.json" | cut -c1-300
D="$W/board/out/board.json"
echo "== 3. pads against the reference; the parity list; what happened to round 2's copper"
python3 "$HERE/round3_pad_nets.py" "$D" "$W/ref/round3_parts.json" "$W/pad_nets.json" | cut -c1-600
python3 - "$W" <<'PYEOF'
import json, sys
W = sys.argv[1]
ref = json.load(open(f"{W}/ref/round3_parts.json"))
ref["R70"]["pins"]["2"] = "GREQ_B"          # planted error: R70's second pin belongs on GREQ_A
json.dump(ref, open(f"{W}/ref/planted.json", "w"))
PYEOF
python3 - "$W" "$HERE" <<'PYEOF'
import json, subprocess, sys
W, HERE = sys.argv[1:3]
out = subprocess.run([sys.executable, f"{HERE}/round3_pad_nets.py", f"{W}/board/out/board.json", f"{W}/ref/planted.json", f"{W}/pad_nets_planted.json"], capture_output=True, text=True).stdout
d = json.load(open(f"{W}/pad_nets_planted.json"))
print("planted error (R70 pin 2 moved to GREQ_B in the reference): reported", len(d["pad_net_differs"]), d["pad_net_differs"])
# parity list against rev A's schematic must be exactly round 3's change list
drc = json.load(open(f"{W}/board/out/drc.json"))
ch = json.load(open(f"{W}/ref/round3_changes.json"))
extra = sorted(i["description"].replace("Footprint ", "") for p in drc.get("schematic_parity", []) if p["description"].startswith("Extra footprint") for i in p["items"])
padnet = sorted(f'{i["description"].split(" of ")[1].split(" ")[0]}.{i["description"].split("Pad ")[1].split(" ")[0]}' for p in drc.get("schematic_parity", []) if p["description"].startswith("Pad net") for i in p["items"])
other = [p["description"] for p in drc.get("schematic_parity", []) if not (p["description"].startswith("Extra footprint") or p["description"].startswith("Pad net"))]
print("parity against rev A's schematic:", len(drc.get("schematic_parity", [])), "issues | extra footprints", len(extra), "= the 25 new parts:", extra == sorted(ch["added_parts"]),
      "| pad nets", len(padnet), "= the 9 moved pins:", padnet == sorted(ch["changed_pins"]), "| other:", other)
# what happened to round 2's copper
c = json.load(open(f"{W}/board/out/compare.json"))
touched = set(ch["new_nets"]) | {v for pair in ch["changed_pins"].values() for v in pair}
import collections, math
rem = collections.Counter(t["net"] for t in c["tracks"]["removed_list"])
remv = collections.Counter(v["net"] for v in c["vias"]["removed"]); mov = collections.Counter(v["net"] for v in c["vias"]["moved"])
print("round 2's copper: tracks", c["tracks"]["a"], "of which unchanged", c["tracks"]["unchanged"], "removed", c["tracks"]["removed"], dict(rem),
      "| vias", c["vias"]["a"], "unchanged", c["vias"]["unchanged"], "removed", dict(remv), "moved", dict(mov))
outside = sorted((set(rem) | set(remv) | set(mov)) - touched)
print("   nets that lost or moved copper but are not re-netted by round 3:", outside or "none")
print("   footprints of round 2 moved, turned or changed:", [d for d in c["footprint_diffs"] if d.get("what") not in ("value", "fields")] or "none",
      "| value changes:", [(d["ref"], d["a"], d["b"]) for d in c["footprint_diffs"] if d.get("what") == "value"])
print("   added: tracks", c["tracks"]["added"], c["tracks"]["added_layers"], "| vias", len(c["vias"]["added"]))
PYEOF
echo "== 4. second way: netlist from gerbv bitmaps"
python3 "$HERE/raster_netlist.py" "$W/board/gerbers" scan-controller "$D" "$W/ref/round3.net" "$W/raster" "$W/raster_netlist.json" > "$W/raster_netlist.log" 2>&1 || true
python3 - "$W" <<'PYEOF'
import json, sys
W = sys.argv[1]
r = json.load(open(f"{W}/raster_netlist.json"))
print("bitmap netlist at", r["um_per_pixel"], "um per pixel:", r["schematic_nets"], "nets,", r["schematic_pins"], "pins | shorts", len(r["shorts"]) if isinstance(r["shorts"], list) else r["shorts"],
      "| opens", len(r["opens"]) if isinstance(r["opens"], list) else r["opens"], "| pins not found", len(r["schematic_pins_not_found"]) if isinstance(r["schematic_pins_not_found"], list) else r["schematic_pins_not_found"])
PYEOF
echo "== 5. isolation and spacing from the Gerbers, against round 2"
python3 "$HERE/copper_checks.py" "$W/board/gerbers" scan-controller "$D" "$W/ref/round3.net" "$K" "$W/copper_checks.json" > "$W/copper_checks.log" 2>&1 || true
python3 - "$W" "$HERE/../out/copper_checks_round2.json" <<'PYEOF'
import json, sys
c = json.load(open(f"{sys.argv[1]}/copper_checks.json")); a = json.load(open(sys.argv[2]))
diff = [(g["a"], g["b"], h["any_layer_to_any_layer"], g["any_layer_to_any_layer"]) for g, h in zip(c["domain_gaps_mm"], a["domain_gaps_mm"]) if g["any_layer_to_any_layer"] != h["any_layer_to_any_layer"]]
print("domain gaps differing from round 2:", diff or "none", "| smallest between isolated domains:", min(g["any_layer_to_any_layer"] for g in c["domain_gaps_mm"] if "CHASSIS" not in (g["a"], g["b"])), "mm")
print("nets with copper in two domains:", [x["net"] for x in c["copper_in_barrier_bands_or_two_domains"] if len(x.get("area_in", {})) > 1] or "none")
print("different-net spacing, smallest per layer:", {l: v["min_mm"] for l, v in c["different_net_spacing"].items()}, "| ring", min(c["annular_ring_min"].values()),
      "| holes", c["hole_to_hole"]["min_mm"], "| hole to other-net copper", c["hole_wall_to_other_net_copper"]["min_mm"], "| edge", min(c["copper_to_board_edge_mm"].values()))
PYEOF
} 2>&1 | tee "$W/SUMMARY.txt"
if [ -n "$DEST" ]; then
  mkdir -p "$DEST"
  cp "$W/SUMMARY.txt" "$DEST/SUMMARY.txt"
  cp "$W/board/out/drc.json" "$DEST/kicad_drc.json"; cp "$W/board/out/compare.json" "$DEST/against_round2.json"
  cp "$W/board/out/gerber_netlist.json" "$W/raster_netlist.json" "$W/pad_nets.json" "$W/copper_checks.json" "$DEST/"
  cp "$W/board/out/via_pad.json" "$W/board/out/via_other_net.json" "$W/board/out/vias_between_pads.json" "$DEST/"
  cp "$W/board/out/jlc_table.json" "$W/board/out/jlc_drc.json" "$W/board/out/mounting_holes.json" "$W/board/out/sharp_corners.json" "$W/board/out/refill_check.json" "$DEST/"
  cp "$W/ref/round3.net" "$W/ref/round3_parts.json" "$W/ref/round3_changes.json" "$DEST/"
  sed -i "s#$W/board/out/board.json#round3.kicad_pcb#g; s#$W/board/gerbers#gerbers plotted from round3.kicad_pcb#g; s#$W/#scratch/#g" "$DEST"/*.json "$DEST/SUMMARY.txt"
fi
