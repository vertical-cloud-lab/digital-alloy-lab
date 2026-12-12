#!/bin/bash
#SBATCH --job-name=ft-cpl-cht
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --time=08:00:00
#SBATCH --output=logs/%x_%A_%a.out
# The coupled FT-1T3 chamber model's gas cases on ORC: one row of cases.csv per array task (groups A, B, C, E; group D,
# the preCICE bed, is precice_bed.sbatch). Submit from the campaign folder (BRIEF.md, "Submit"):
#   sbatch --array=1-6 cht_sweep.sbatch                  # group A, the mesh ladder (rows 1-6 of cases.csv)
#   sbatch --array=7-44%12 cht_sweep.sbatch              # groups B and B_provo
#   sbatch --array=45-47 --mem=8G cht_sweep.sbatch       # group C (the hold flows with the hot walls)
#   sbatch --array=54-57 cht_sweep.sbatch                # group E (box walls <-> gas, two passes)
# xfine rows want --mem=16G. Set no QOS; CONSTRAINT=zen3 (exported, and --constraint=zen3) for the AMD nodes.
set -euo pipefail
REPO=${REPO:?export REPO=<campaign>/repo (the worktree, BRIEF.md)}
source "$REPO/desktop-lpbf/fast-track/analysis/coupled/orc/lib.sh"; cpl_paths
module load miniforge3 > /dev/null 2>&1 || true
eval "$(conda shell.bash hook 2> /dev/null)" && conda activate "$W/env" 2> /dev/null || true
CSV=$CPL/orc/cases.csv
read -r GROUP NAME COUPLED RES < <(python3 -I - "$CSV" "$SLURM_ARRAY_TASK_ID" << 'PY'
import csv, sys
r = list(csv.DictReader(open(sys.argv[1])))[int(sys.argv[2]) - 1]
print(r["group"], r["case"], r["coupled"], r["res"])
PY
)
RUN=$C/runs/$NAME
LOCK=$C/logs/env_lock_${SLURM_JOB_ID}.txt
env_lock "$LOCK"
case "$GROUP" in
  A_mesh|B_sweep|B_provo|C_hold) CMD=(python3 "$CPL/q3_gas/runs.py" row "$CSV" "$NAME") ;;
  E_box)
    A=${COUPLED#box_A}; A=${A%%_*}
    FAN=0; DUTY=1.0                                   # box_A<A>_bound_2pass: no box fan, the planned duty
    if [[ $COUPLED == *_fan9_dwell_* ]]; then          # box_A<A>_fan9_dwell_2pass: the design point
      FAN=9
      DUTY=$(python3 -c "import sys; sys.path[:0] = ['$CPL/q4_structure', '$CPL']; import box; print(box.DWELL_DUTY[$A])")
    fi
    # the box exchange starts from the matching fine gas case (group B's REF86_200_fine)
    ln -sfn "$C/runs/REF86_200_fine" "$C/runs/heat_fine"
    CMD=(env CPL_RES="$RES" python3 "$CPL/q4_structure/box_cfd.py" "$A" 0.35 0.2 2 heat_fine "$FAN" "$DUTY") ;;
  *) echo "group $GROUP runs from precice_bed.sbatch"; exit 2 ;;
esac
"${PROV[@]}" begin "$RUN" --job "$NAME" --lock "$LOCK" --script "$0" --input "$CSV" --command "${CMD[@]}"
T0=$(date +%s)
set +e
"${CMD[@]}" > "$RUN.driver.log" 2>&1
RC=$?
set -e
mv "$RUN.driver.log" "$RUN/driver.log" 2> /dev/null || true
echo "wall_s $(($(date +%s) - T0)) exit $RC" >> "$RUN/driver.log"
keep_checkpoints "$RUN"
cp "$CPL/out/q3/$NAME.json" "$RUN/" 2> /dev/null || true
"${PROV[@]}" scrub "$RUN"/log.* "$RUN"/driver.log "$RUN"/*.json > /dev/null
"${PROV[@]}" end "$RUN" --exit "$RC" --dropped "processor*/: reconstructed into the case, then removed by frun.sh"
exit "$RC"
