#!/bin/bash
# FT-1 ablation (issue 558): reliability v2, rerun for the variants whose cause changes were revised from the
# streams' results (G3 from the gas leak model, M5 narrowed to the stage thermocouple), with the baseline, 5 seeds each.
#   sbatch -p physics2 --qos=standby --array=0-14 --export=ALL,V2_VARS="baseline G3 M5" \
#          --output=<run>/reliability/logs/%x-%A_%a.out --chdir=<run>/reliability reliability_v2.sbatch
#SBATCH -J abl558-rel2
#SBATCH -c 1
#SBATCH --mem=4G
#SBATCH -t 00:30:00
set -uo pipefail
source "$HOME/nobackup/archive/dal_hpc/runs/558-50184435306/code/orc/env.sh"
M=$ABL_CODE/desktop-lpbf/fast-track/ablation/model
read -ra V <<< "${V2_VARS:-baseline G3 M5}"
NS=5
i=${SLURM_ARRAY_TASK_ID:-0}
var=${V[$((i / NS))]}
seed=$((448 + i % NS))
export ABL_INPUTS="$M/reliability_ablation.py $ABL_CODE/desktop-lpbf/reliability/availability_model.py $ABL_CODE/desktop-lpbf/reliability/model-inputs.csv"
exec "$ABL_TOOLS/jobwrap.sh" reliability-v2 "$var-s$seed" -- "$ABL_PY" "$M/reliability_ablation.py" --variant "$var" --seed "$seed" --years 200000
