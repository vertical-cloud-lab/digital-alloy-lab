#!/usr/bin/env bash
# Every board-level check on one scan controller board, run in scratch. Rows and sources: README.md.
#
#   run_checks.sh <label> <board.kicad_pcb> <source dir> <results dir>
#
# <source dir> holds what the board is checked against: scan-controller.kicad_sch with its sheets, the project file,
# design.py, lib/, the library tables, export.py and assembly_checks.py with their data files, and (if there) the
# order files in out/jlc/ and export.py's own order record in order/. Nothing is taken from rev A's part list: the
# netlist is exported fresh from that schematic and the domains come from that design.py. The rule file is the one
# beside the board (same name, .kicad_dru), else <source dir>/scan-controller.kicad_dru.
#
# Each step runs a review's own script in place (read-only; scripts that write beside themselves get scratch copies of
# their inputs). Raw results go to <results dir>/raw/, the flat table numbers to <results dir>/summary.json, and the
# time each step took to <results dir>/timings.tsv. A step that fails is named in summary.json with its reason.
#
# Environment (all optional):
#   ONLY="drc silk"        run only these steps (names below); the other steps' results are kept if the board, the
#                          rule file, the schematic, design.py, export.py and lib/ are the same as in the run before,
#                          and dropped otherwise. order_gate reads its other inputs (out/, order/) when it runs
#   SKIP="thermal si"      leave these out (their rows read NOT RUN)
#   JOBS=4                 steps run side by side
#   R6_SCRATCH=/tmp/r6checks
#   ORDER_PATCHES="a.patch b.patch"   patches applied to the scratch copy of the source folder before the order gate
#                          (paths inside them as in the repo, under .../scan-controller/kicad/)
#   PLACEMENT_RULES, PLACEMENT_BASELINE, STOCK_CSV   other files for the placement gate and the capacitor ratings
#                          (the rule file defaults to <source dir>/placement-rules.json when that file is there)
set -uo pipefail
[ $# -eq 4 ] || { sed -n '2,5p' "$0"; exit 2; }
LABEL=$1; PCB=$(realpath "$2"); SRC=$(realpath "$3"); RES=$(realpath -m "$4")
HERE=$(cd "$(dirname "$0")" && pwd)
ST=$(cd "$HERE/../.." && pwd); SC=$(cd "$ST/.." && pwd)
LS=$ST/review/layout/scripts; PS=$ST/review/placement/scripts
PY=/usr/bin/python3
export PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
W=${R6_SCRATCH:-/tmp/r6checks}/$LABEL
JOBS=${JOBS:-4}; ONLY=${ONLY:-}; SKIP=${SKIP:-}
# the source folder's own rule file if it has one (round 6: layout/placement_rules.py writes it, because six of the
# placement review's rules name round 4's gate nets), else the placement review's
RULES_DEFAULT=$ST/review/placement/rules/scan-controller.json
[ -f "$SRC/placement-rules.json" ] && RULES_DEFAULT=$SRC/placement-rules.json
RULES=$(realpath "${PLACEMENT_RULES:-$RULES_DEFAULT}")
BASELINE=$(realpath "${PLACEMENT_BASELINE:-$ST/review/placement/out/round2.json}")
STOCK=$(realpath "${STOCK_CSV:-$ST/review/layout/stock/bom_stock.csv}")
[ -f "$PCB" ] || { echo "no board at $PCB"; exit 2; }
[ -f "$SRC/scan-controller.kicad_sch" ] || { echo "no scan-controller.kicad_sch in $SRC"; exit 2; }
[ -f "$SRC/design.py" ] || { echo "no design.py in $SRC"; exit 2; }
DRU=$(dirname "$PCB")/$(basename "$PCB" .kicad_pcb).kicad_dru
[ -e "$DRU" ] || DRU=$SRC/scan-controller.kicad_dru
B=$W/proj/scan-controller.kicad_pcb          # the board under the schematic's name, beside the schematic
D=$W/out/board.json                          # dump_board.py's JSON of it
O=$W/out

wanted() {
  local n=$1
  if [ -n "$ONLY" ]; then case " $ONLY " in *" $n "*) ;; *) return 1 ;; esac; fi
  case " $SKIP " in *" $n "*) return 1 ;; esac
  return 0
}

run_step() {
  local name=$1 t0 t1 rc
  t0=$(date +%s%N)
  ( set -e; "s_$name" ) > "$W/log/$name.log" 2>&1
  rc=$?
  t1=$(date +%s%N)
  local ds=$(( (t1 - t0) / 100000000 ))
  printf '%s\t%s\t%d.%d\n' "$name" "$rc" $((ds / 10)) $((ds % 10)) >> "$W/timings.tsv"
  printf '  %-18s %5d.%d s  %s\n' "$name" $((ds / 10)) $((ds % 10)) "$([ $rc -eq 0 ] && echo ok || echo "FAILED (exit $rc), see log/$name.log")"
}

pool() {
  local n
  for n in "$@"; do
    wanted "$n" || continue
    while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do wait -n || true; done
    run_step "$n" &
  done
  wait
}

# ---------------------------------------------------------------------------------------------------------------
# prep: the scratch project, a fresh netlist, the board dump, the order plots
# ---------------------------------------------------------------------------------------------------------------
s_prep() {
  rm -rf "$W/proj" "$W/gerbers" "$W/src" "$O"; mkdir -p "$W/proj" "$W/gerbers" "$W/src" "$O"
  cp "$SRC"/*.kicad_sch "$SRC/scan-controller.kicad_pro" "$W/proj/"
  for f in fp-lib-table sym-lib-table; do [ -e "$SRC/$f" ] && cp "$SRC/$f" "$W/proj/"; done
  [ -d "$SRC/lib" ] && cp -r "$SRC/lib" "$W/proj/"
  cp "$DRU" "$W/proj/scan-controller.kicad_dru"
  cp "$PCB" "$B"
  # the source folder's scripts and data, so that importing design.py leaves nothing behind in the source folder
  cp "$SRC"/*.py "$W/src/"; cp "$SRC"/*.json "$W/src/" 2>/dev/null || true
  # from here on every step reads this snapshot ($W/proj, $W/src), never the caller's folders again; the one exception
  # is order_gate, which reads its own inputs (the source folder's other scripts and data, out/, order/) when it runs
  kicad-cli sch export netlist --format kicadsexpr -o "$W/sch.net" "$W/proj/scan-controller.kicad_sch"
  [ -s "$W/sch.net" ]
  $PY "$LS/dump_board.py" "$B" "$D"
  local L="F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
  kicad-cli pcb export gerbers --layers "$L" --subtract-soldermask --no-x2 --no-netlist -o "$W/gerbers/" "$B"
  kicad-cli pcb export drill --format excellon --excellon-separate-th --excellon-units mm -o "$W/gerbers/" "$B"
  local own=$(dirname "$PCB")/$(basename "$PCB" .kicad_pcb).kicad_pro
  $PY - "$PCB" "$DRU" "$own" "$W" > "$O/inputs.json" <<'EOF'
import hashlib, json, os, re, sys
pcb, dru, own, W = sys.argv[1:5]                 # the hashes are of the snapshot the steps read
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
proj, src = W + "/proj", W + "/src"
txt = open(W + "/sch.net").read()
out = {"board": os.path.basename(pcb), "board_sha256": sha(proj + "/scan-controller.kicad_pcb"),
       "rule_file": os.path.basename(dru), "rule_file_sha256": sha(proj + "/scan-controller.kicad_dru"),
       "rule_file_is_the_boards_own": os.path.dirname(dru) == os.path.dirname(pcb),
       "project_file_sha256": sha(proj + "/scan-controller.kicad_pro"),
       "boards_own_project_file_differs_from_the_sources": (sha(own) != sha(proj + "/scan-controller.kicad_pro")) if os.path.exists(own) else None,
       "schematic_sha256": {f: sha(os.path.join(proj, f))[:16] for f in sorted(os.listdir(proj)) if f.endswith(".kicad_sch")},
       "design_py_sha256": sha(src + "/design.py"),
       "netlist_components": len(re.findall(r"\(comp \(ref ", txt)), "netlist_nets": len(re.findall(r"\(net \(code ", txt))}
json.dump(out, sys.stdout, indent=1)
EOF
}

# ---------------------------------------------------------------------------------------------------------------
# 1. KiCad DRC with schematic parity
# ---------------------------------------------------------------------------------------------------------------
s_drc() {
  kicad-cli pcb drc --schematic-parity --all-track-errors --severity-all --format json -o "$O/drc.json" "$B" || true
  [ -s "$O/drc.json" ]
}

# ---------------------------------------------------------------------------------------------------------------
# 2. the netlist rebuilt from the Gerbers, two ways
# ---------------------------------------------------------------------------------------------------------------
s_gerber_netlist() { $PY "$LS/gerber_netlist.py" "$W/gerbers" scan-controller "$D" "$W/sch.net" "$O/gerber_netlist.json"; }
s_raster_netlist() {
  rm -rf "$W/raster"; mkdir -p "$W/raster"
  $PY "$LS/raster_netlist.py" "$W/gerbers" scan-controller "$D" "$W/sch.net" "$W/raster" "$O/raster_netlist.json"
}

# ---------------------------------------------------------------------------------------------------------------
# 3. the order gate, from the board's own source folder, on a scratch copy
# ---------------------------------------------------------------------------------------------------------------
s_order_gate() {
  local G=$W/order K=$W/order/kicad f p
  rm -rf "$G"; mkdir -p "$K/out" "$G/design" "$G/filed" "$G/fresh_record"
  rm -f "$O"/order_gate*.json "$O"/ORDER-CHECKS_*.md "$O"/assembly_checks_*.json "$O"/cpl_vs_paste_*.json "$O"/order_zip_vs_fresh_plot.json
  # the gate's own scripts and data as they are now; design.py, export.py, the board and the schematic as prep saw them
  cp "$SRC"/*.py "$K/"; cp "$SRC"/*.json "$K/" 2>/dev/null || true
  cp "$W/src/design.py" "$W/src/export.py" "$K/"
  cp "$W/proj"/*.kicad_sch "$W/proj/scan-controller.kicad_pro" "$W/proj/scan-controller.kicad_dru" "$B" "$K/"
  for f in fp-lib-table sym-lib-table; do [ -e "$W/proj/$f" ] && cp "$W/proj/$f" "$K/"; done
  [ -d "$W/proj/lib" ] && cp -r "$W/proj/lib" "$K/"
  cp "$K/order-overrides.json" "$G/overrides_of_the_source_folder.json" 2>/dev/null || echo '{"overrides": []}' > "$G/overrides_of_the_source_folder.json"
  # LCSC numbers and JLC rotations that export.py reads from out/: only the source folder's own (never another board's)
  local own_data=yes
  for f in jlc_parts.json jlc_footprint_check/result.json; do
    if [ -e "$SRC/out/$f" ]; then mkdir -p "$(dirname "$K/out/$f")"; cp "$SRC/out/$f" "$K/out/$f"; else own_data=no; fi
  done
  local filed=no
  if [ -e "$SRC/out/jlc/scan-controller-bom.csv" ] && [ -e "$SRC/out/jlc/scan-controller-cpl.csv" ]; then
    filed=yes; mkdir -p "$K/out/jlc"; cp "$SRC/out/jlc/scan-controller-bom.csv" "$SRC/out/jlc/scan-controller-cpl.csv" "$K/out/jlc/"
  fi
  local applied=""
  for p in ${ORDER_PATCHES:-}; do
    patch -p6 -d "$K" --no-backup-if-mismatch < "$(realpath "$p")"; applied="$applied $(basename "$p")"
  done
  local rc_filed="" rc_fresh="" mode=none
  # (a) the order files filed in the source folder's out/jlc/, judged against this board (export.py check)
  if [ $filed = yes ]; then
    cp "$K/out/jlc/scan-controller-bom.csv" "$K/out/jlc/scan-controller-cpl.csv" "$G/filed/"
    set +e; ( cd "$K" && $PY export.py check ) > "$G/check_filed.log" 2>&1; rc_filed=$?; set -e
    cat "$G/check_filed.log"
    cp "$K/out/jlc/order-checks.json" "$O/order_gate_filed.json"
    cp "$K/out/jlc/ORDER-CHECKS.md" "$O/ORDER-CHECKS_filed.md"
    cp "$K/out/assembly_checks/assembly_checks.json" "$O/assembly_checks_filed.json"
  fi
  # (b) this board's own order files through the gate. If the source folder has an order/ folder with export.py's
  #     record (export.py gerbers jlc --dest order), that record is taken and nothing is exported again. It is read
  #     now, not in prep, so ONLY=order_gate picks up an export made after the other steps ran; order_gate_record.py
  #     refuses it if it was written for another state of the board. Without one, the files are exported in scratch,
  #     provided the source folder has its own out/jlc_parts.json and out/jlc_footprint_check/result.json.
  local R=$SRC/order
  if [ -e "$R/jlc/order-checks.json" ]; then
    mode=record
    cp "$R/jlc/order-checks.json" "$O/order_gate_fresh.json"
    if [ -e "$R/jlc/ORDER-CHECKS.md" ]; then cp "$R/jlc/ORDER-CHECKS.md" "$O/ORDER-CHECKS_fresh.md"; fi
    for f in jlc/scan-controller-bom.csv jlc/scan-controller-cpl.csv scan-controller-gerbers.zip; do
      if [ -e "$R/$f" ]; then cp "$R/$f" "$G/fresh_record/"; fi
    done
  elif [ $own_data = yes ]; then
    mode=export
    rm -rf "$K/out/assembly_checks"
    set +e; ( cd "$K" && $PY export.py gerbers jlc --dest "$G/fresh" ) > "$G/export_fresh.log" 2>&1; rc_fresh=$?; set -e
    cat "$G/export_fresh.log"
    local stage; stage=$(sed -n 's/.*the refused set is in \(.*\))$/\1/p' "$G/export_fresh.log" | tail -1)
    local where=$G/fresh; [ -n "$stage" ] && where=$stage
    if [ -e "$where/jlc/order-checks.json" ]; then
      cp "$where/jlc/order-checks.json" "$O/order_gate_fresh.json"; cp "$where/jlc/ORDER-CHECKS.md" "$O/ORDER-CHECKS_fresh.md"
      cp "$where/jlc/scan-controller-bom.csv" "$where/jlc/scan-controller-cpl.csv" "$G/fresh_record/" 2>/dev/null || true
      if [ -e "$where/scan-controller-gerbers.zip" ]; then cp "$where/scan-controller-gerbers.zip" "$G/fresh_record/"; fi
      if [ -e "$K/out/assembly_checks/assembly_checks.json" ]; then cp "$K/out/assembly_checks/assembly_checks.json" "$O/assembly_checks_fresh.json"; fi
    fi
    if [ -n "$stage" ]; then rm -rf "$stage"; fi
  fi
  echo "this board's own order files: $mode"
  # the order's Gerber zip against a fresh plot of this board, line by line (the layout review's test)
  if [ -e "$G/fresh_record/scan-controller-gerbers.zip" ]; then
    set +e; bash "$LS/zip_vs_fresh_plot.sh" "$B" "$G/fresh_record/scan-controller-gerbers.zip" "$G/zipcheck" "$O/order_zip_vs_fresh_plot.json"; set -e
  fi
  $PY "$HERE/tools/order_gate_record.py" "$G" "$filed" "$rc_filed" "$mode" "$rc_fresh" "$(sha256sum "$B" | cut -c1-64)" "$applied" "$O/order_gate.json"
  # the placement file against the paste layer plotted from this board, for whichever placement files there are
  for which in filed fresh_record; do
    if [ -e "$G/$which/scan-controller-cpl.csv" ] && [ -e "$G/$which/scan-controller-bom.csv" ]; then
      $PY "$LS/cpl_vs_paste.py" "$G/$which/scan-controller-cpl.csv" "$G/$which/scan-controller-bom.csv" \
          "$W/gerbers/scan-controller-F_Paste.gtp" "$O/cpl_vs_paste_${which%_record}.json"
    fi
  done
}

# ---------------------------------------------------------------------------------------------------------------
# 4. the placement gate, alone and against round 2's report
# ---------------------------------------------------------------------------------------------------------------
s_placement_gate() {
  local rc
  set +e
  $PY "$PS/placement_check.py" "$B" "$RULES" --json "$O/placement_gate.json" --md "$O/placement_gate.md"; rc=$?
  echo "exit $rc"; echo "$rc" > "$W/placement_gate.rc"
  $PY "$PS/placement_check.py" "$B" "$RULES" --baseline "$BASELINE" --json "$W/placement_gate_baseline_full.json" --md "$O/placement_gate_baseline.md"; rc=$?
  echo "exit $rc"; echo "$rc" > "$W/placement_gate_baseline.rc"
  set -e
  [ -s "$O/placement_gate.json" ] && [ -s "$W/placement_gate_baseline_full.json" ]
}

# ---------------------------------------------------------------------------------------------------------------
# 5. isolation distances
# ---------------------------------------------------------------------------------------------------------------
s_isolation() {
  $PY "$LS/through_board.py" "board=$D" "$W/src" "$O/through_board.json"
  $PY "$LS/creepage.py" "board=$D" "$W/src" "$O/creepage.json"
  $PY "$LS/copper_checks.py" "$W/gerbers" scan-controller "$D" "$W/sch.net" "$W/src" "$O/copper_checks.json"
}

# ---------------------------------------------------------------------------------------------------------------
# 6. the buck converter as routed
# ---------------------------------------------------------------------------------------------------------------
s_buck_sim() { $PY "$PS/sim_buck.py" "$B" "$O/sim_buck.json"; }
s_buck_rail() {
  $PY "$LS/rail_path.py" "$D" +5V L1.2 "$O/rail_5V.json"
  rm -rf "$W/buck_rail"; mkdir -p "$W/buck_rail"
  $PY "$HERE/tools/buck_rail_routed.py" "$D" "$LS" "$W/buck_rail" "$O/buck_rail_model.json"
}

# ---------------------------------------------------------------------------------------------------------------
# 7. crosstalk, ringing, the barrier: the repo's sim/si model in a scratch copy, with the source folder's design.py
# ---------------------------------------------------------------------------------------------------------------
s_si() {
  local T=$W/si/scan-controller
  rm -rf "$W/si"; mkdir -p "$T/sim" "$T/kicad" "$T/enclosure/out" "$W/si/scratch"
  cp "$SC/enclosure/out/enclosure.json" "$T/enclosure/out/"
  cp -r "$SC/sim/si" "$T/sim/si"; rm -rf "$T/sim/si/out"; mkdir -p "$T/sim/si/out"     # no committed result may be read back
  cp "$W/src"/* "$T/kicad/"
  cp "$B" "$W/si/board.kicad_pcb"
  ( cd "$T/sim/si" && export SCX_SI_SCRATCH=$W/si/scratch \
      && $PY extract_board.py "$W/si/board.kicad_pcb" && $PY routed_geometry.py && $PY crosstalk.py \
      && for s in pairs.py rs422_routed.py ringing.py barrier.py; do $PY $s; done )
  $PY "$LS/crosstalk_compare.py" "$SC/sim/si/out/crosstalk.json" "board=$T/sim/si/out/crosstalk.json=$W/si/scratch/board_geom.json" "$O/crosstalk_compare.json"
  $PY "$LS/si_compare.py" "$SC/sim/si/out" "board=$T/sim/si/out" "$O/si_compare.json"
  $PY - "$T/sim/si/out/crosstalk.json" "$O/crosstalk_pairs.json" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1]))
keep = ("aggressor", "victim", "ratio", "limit_V", "coupled_mm", "min_gap_mm")
json.dump({"what": "every pair of the sim/si crosstalk model on this board; ratio = peak on the victim / its limit",
           "pairs": [{k: p.get(k) for k in keep} for p in d["pairs"]]}, open(sys.argv[2], "w"), indent=0)
EOF
}

# ---------------------------------------------------------------------------------------------------------------
# 8. thermal: the repo's sim/thermal model in a scratch copy, part positions exported from this board
# ---------------------------------------------------------------------------------------------------------------
s_thermal() {
  local T=$W/thermal/scan-controller
  rm -rf "$W/thermal"; mkdir -p "$T/sim" "$T/kicad/out" "$T/enclosure/out" "$W/thermal/scratch"
  cp -r "$SC/sim/thermal" "$T/sim/thermal"; cp -r "$SC/sim/si" "$T/sim/si"
  rm -rf "$T/sim/thermal/out" "$T/sim/si/out"; mkdir -p "$T/sim/thermal/out" "$T/sim/si/out"
  cp "$W/src"/* "$T/kicad/"
  cp -r "$SC/design" "$T/design"; rm -f "$T/design/board_spec.json"
  cp "$SC/enclosure/out/enclosure.json" "$T/enclosure/out/"
  cp "$B" "$T/kicad/scan-controller.kicad_pcb"
  mkdir -p "$W/thermal/design"                            # this export.py (round 4's) writes the spec one folder higher than rev A's
  ( cd "$T/kicad" && $PY export.py spec )                 # board_spec.json from this board and this design.py
  if [ ! -s "$T/design/board_spec.json" ] && [ -s "$W/thermal/design/board_spec.json" ]; then
    mv "$W/thermal/design/board_spec.json" "$T/design/board_spec.json"
  fi
  [ -s "$T/design/board_spec.json" ]
  ( cd "$T/sim/thermal" && export SCX_SI_SCRATCH=$W/thermal/scratch && $PY copper_raster.py && $PY power_model.py && $PY board_thermal.py > "$W/thermal/board_thermal.log" 2>&1 )
  $PY "$LS/thermal_compare.py" "$SC/sim/thermal/out/thermal.json" "board=$T/sim/thermal/out/thermal.json" "$O/thermal_compare.json"
  $PY - "$T/sim/thermal/out/thermal.json" "$O/thermal_inputs.json" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1]))
out = {k: d.get(k) for k in ("label", "placement", "copper", "grid_mm", "configs", "power")}
cases = {}


def walk(x, path):
    if isinstance(x, dict):
        if "T_board_max_C" in x:
            cases[" / ".join(path)] = {"board_max_C": round(x["T_board_max_C"], 3), "worst_part": x.get("worst_part"),
                                       "worst_margin_K": None if x.get("worst_margin_K") is None else round(x["worst_margin_K"], 2)}
            return
        for k, v in x.items():
            walk(v, path + [str(k)])


walk(d["results"], [])
out["cases"] = cases
json.dump(out, open(sys.argv[2], "w"), indent=1)
EOF
}

# ---------------------------------------------------------------------------------------------------------------
# 9. the rest of check_board.sh: vias, JLCPCB's limits, corners, pours
# ---------------------------------------------------------------------------------------------------------------
s_vias() {
  $PY "$LS/via_pad_distance.py" "$W/gerbers" scan-controller "$D" "$O/via_pad.json"
  $PY "$LS/via_other_net.py" "$D" "$D" "$O/via_other_net.json" 0.30
  $PY "$LS/vias_between_pads.py" "$D" "$O/vias_between_pads.json"
  $PY "$LS/via_under_paste.py" "board=$D" "$O/via_under_paste.json"
  $PY "$LS/sharp_corners.py" "board=$D" "$O/sharp_corners.json"
}
s_jlc() {
  $PY "$LS/jlc_table.py" "board=$D" "$O/jlc_table.json"
  $PY "$LS/jlc_drc.py" "$LS/jlc_limits.kicad_dru" "board=$B" "$O/jlc_drc.json"
  $PY "$LS/jlc_drc.py" "$LS/track_angle.kicad_dru" "board=$B" "$O/track_angle_kicad.json"
}
s_refill() {
  rm -rf "$W/refill"; mkdir -p "$W/refill"
  cp "$B" "$W/refill/board.kicad_pcb"; cp "$W/proj/scan-controller.kicad_pro" "$W/refill/board.kicad_pro"
  $PY "$LS/refill_check.py" "$W/refill/board.kicad_pcb" "$O/refill_check.json"
}

# ---------------------------------------------------------------------------------------------------------------
# 10. mounting holes
# ---------------------------------------------------------------------------------------------------------------
s_mounting_holes() {
  $PY "$LS/mounting_holes.py" "$D" "$O/mounting_holes.json"
  $PY "$HERE/tools/mh_distance.py" "$B" "$O/mh_distance.json"
}

# ---------------------------------------------------------------------------------------------------------------
# 11. silkscreen
# ---------------------------------------------------------------------------------------------------------------
s_silk() {
  $PY "$LS/test_repair.py" "$B" "$O/test_repair.json"
  $PY "$LS/silk_overlap_kicad.py" "$B" "$W/proj/scan-controller.kicad_pro" "$O/silk_overlap_kicad.json"
  { echo "(version 1)"; cat "$ST/review/best-practices/fixes/silkscreen-text.kicad_dru"; } > "$W/silkscreen-text.kicad_dru"
  $PY "$LS/jlc_drc.py" "$W/silkscreen-text.kicad_dru" "board=$B" "$O/silk_text_drc.json"
  $PY "$HERE/tools/silk_checks.py" "$B" "$O/silk_checks.json"
}

# ---------------------------------------------------------------------------------------------------------------
# 12. courtyards, capacitor ratings (the placement file against paste is in the order gate step)
# ---------------------------------------------------------------------------------------------------------------
s_courtyards() { $PY "$LS/courtyards.py" "$B" "$O/courtyards.json"; }
s_cap_ratings() {
  $PY "$LS/cap_ratings.py" "$D" "$STOCK" "$O/cap_ratings.json"
  $PY "$HERE/tools/cap_ratings_new_parts.py" "$W/src" "$STOCK" "$O/cap_ratings.json"
  $PY "$HERE/tools/cap_ratings_parts.py" "$W/src" "$STOCK" "$O/cap_ratings.json" "$O/cap_ratings_parts.json"
}

# ---------------------------------------------------------------------------------------------------------------
# What the steps other than order_gate read from the caller, so that a partial rerun (ONLY=...) can tell whether the
# scratch is still this board's. The order gate's own inputs (the source folder's other scripts and data files, its
# out/ and its order/) are read by that step when it runs, so files exported later need only ONLY=order_gate.
fingerprint() {
  { sha256sum "$PCB" "$DRU" "$SRC/design.py" "$SRC/export.py" "$SRC"/*.kicad_sch "$SRC/scan-controller.kicad_pro" "$RULES" "$BASELINE" "$STOCK" 2>/dev/null
    for f in fp-lib-table sym-lib-table; do [ -e "$SRC/$f" ] && sha256sum "$SRC/$f"; done
    [ -d "$SRC/lib" ] && find "$SRC/lib" -type f -print0 | sort -z | xargs -0 sha256sum
  } | sha256sum | cut -c1-64
}

mkdir -p "$W/log" "$RES"
FP=$(fingerprint)
T0=$(date +%s)
echo "== $LABEL: $(basename "$PCB") against $(basename "$SRC")/ (rule file $(basename "$DRU")); scratch $W"
if [ -n "$ONLY" ] && ! wanted prep && [ -s "$D" ] && [ -s "$W/sch.net" ] && [ "$(cat "$W/fingerprint" 2>/dev/null)" = "$FP" ]; then
  # same board, source folder and options as the run that left this scratch: rerun the named steps, keep the others' results
  echo "   board, source folder and options unchanged since the last run: rerunning only: $ONLY"
  awk -F'\t' -v only=" $ONLY " 'index(only, " " $1 " ") == 0' "$W/timings.tsv" > "$W/timings.tmp" && mv "$W/timings.tmp" "$W/timings.tsv"
else
  [ -n "$ONLY" ] && [ -s "$D" ] && echo "   board, source folder or options changed since the last run: the other steps' results are dropped"
  : > "$W/timings.tsv"; rm -f "$W/fingerprint" "$W/total_seconds"
  run_step prep
  if ! [ -s "$D" ] || ! [ -s "$W/sch.net" ]; then echo "prep failed: see $W/log/prep.log"; tail -5 "$W/log/prep.log"; else echo "$FP" > "$W/fingerprint"; fi
fi
# the long ones first, so that the short ones fill the other cores
pool thermal buck_sim si order_gate raster_netlist drc gerber_netlist isolation placement_gate buck_rail vias jlc refill \
     mounting_holes silk courtyards cap_ratings
T1=$(date +%s)
echo "== $LABEL: steps of this run $((T1 - T0)) s"
if [ -z "$ONLY" ] && [ -z "$SKIP" ]; then echo "$((T1 - T0))" > "$W/total_seconds"; fi
$PY "$HERE/tools/summarize.py" "$LABEL" "$W" "$RES" "$(cat "$W/total_seconds" 2>/dev/null || echo "$((T1 - T0))")" "$ST"
