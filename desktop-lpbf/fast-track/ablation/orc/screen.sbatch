#!/bin/bash
# FT-1 ablation (issue 558): Morris and Saltelli-Sobol screening of the system model, one seed per task, plus the
# lean-FT-1 search and its availability-budget sensitivity in task 0.
#   sbatch -p physics2 --qos=standby --array=0-8 --output=<run>/screening/logs/%x-%A_%a.out \
#          --chdir=<run>/screening screen.sbatch
#SBATCH -J abl558-screen
#SBATCH -c 1
#SBATCH --mem=8G
#SBATCH -t 00:30:00
set -uo pipefail
source "$HOME/nobackup/archive/dal_hpc/runs/558-50184435306/code/orc/env.sh"
# A rerun can point at an exported copy of the inputs (SCREEN_CODE, laid out like the repo, with a COMMIT file) and
# write to its own campaign (SCREEN_CAMPAIGN), leaving the first run's outputs untouched.
ABL_CODE=${SCREEN_CODE:-$ABL_CODE}
C=${SCREEN_CAMPAIGN:-screening}
M=$ABL_CODE/desktop-lpbf/fast-track/ablation/model
R=$ABL_CODE/desktop-lpbf/fast-track/ablation/results
export ABL_INPUTS="$M/system_model.py $R/effects.csv $R/metrics.csv $R/lookups.csv $R/cost/cost_parts.csv $ABL_CODE/desktop-lpbf/fast-track/ablation/candidates.csv $(ls $ABL_CODE/COMMIT 2>/dev/null)"
i=${SLURM_ARRAY_TASK_ID:-0}
if [ "$i" -eq 0 ]; then
  exec "$ABL_TOOLS/jobwrap.sh" "$C" lean -- bash -c "
    '$ABL_PY' '$M/system_model.py' lean --out lean.json &&
    '$ABL_PY' '$M/system_model.py' lean --out lean_avail1.json --limit availability_pct=57.63 --limit lost_builds_per_year=64.05 &&
    '$ABL_PY' '$M/system_model.py' lean --out lean_avail4.json --limit availability_pct=54.63 --limit lost_builds_per_year=73.2"
fi
exec "$ABL_TOOLS/jobwrap.sh" "$C" "screen-s$i" -- "$ABL_PY" "$M/system_model.py" screen --seed "$i" --out "screen_s$i.json"
