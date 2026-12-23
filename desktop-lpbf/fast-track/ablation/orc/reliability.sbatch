#!/bin/bash
# FT-1 ablation (issue 558): availability Monte Carlo for every ablation variant, 5 seeds each.
#   sbatch -p physics2 --qos=standby --array=0-139 --output=<run>/reliability/logs/%x-%A_%a.out \
#          --chdir=<run>/reliability reliability.sbatch
#SBATCH -J abl558-rel
#SBATCH -c 1
#SBATCH --mem=4G
#SBATCH -t 00:30:00
set -uo pipefail
source "$HOME/nobackup/archive/dal_hpc/runs/558-50184435306/code/orc/env.sh"
M=$ABL_CODE/desktop-lpbf/fast-track/ablation/model
read -ra V <<< "$($ABL_PY $M/reliability_ablation.py --list)"
NS=5
i=${SLURM_ARRAY_TASK_ID:-0}
var=${V[$((i / NS))]}
seed=$((448 + i % NS))
export ABL_INPUTS="$M/reliability_ablation.py $ABL_CODE/desktop-lpbf/reliability/availability_model.py $ABL_CODE/desktop-lpbf/reliability/model-inputs.csv"
exec "$ABL_TOOLS/jobwrap.sh" reliability-v1 "$var-s$seed" -- "$ABL_PY" "$M/reliability_ablation.py" --variant "$var" --seed "$seed" --years 200000
