#!/bin/bash
# Ablation DEM (issue 558, recoat_control): one line of cases.txt per array task, on one GPU, through jobwrap.
#   ABL_RUN=... CASES_FILE=cases.txt sbatch -p m13l --gpus=1 --array=0-5%4 --time=03:30:00 --mem=32G --cpus-per-task=6 \
#     --job-name=abl558-dem-cal --output=$ABL_RUN/dem/logs/%x_%A_%a.out --chdir=$ABL_RUN/dem dem_abl.sbatch
#SBATCH --nodes=1
#SBATCH --ntasks=1
set -o pipefail
source ~/nobackup/archive/dal_hpc/runs/558-50184435306/code/orc/env.sh
export RUN_DIR=$ABL_RUN/dem
export DEM_MU_PP=0.38 DEM_MU_PW=0.39 DEM_ETA_SCALE=1.23     # issue 501 medians; eta scale: e 0.57 -> 0.47 (model)
source "$RUN_DIR/repo/desktop-lpbf/analysis/spreading-3d/orc/env_s3d.sh"
line=$(sed -n "$(( ${SLURM_ARRAY_TASK_ID:-0} + 1 ))p" "$RUN_DIR/cases.txt")
kind=${line%% *}; rest=${line#* }; name=${rest%% *}; args=${rest#"$name"}
echo "job $SLURM_JOB_ID task ${SLURM_ARRAY_TASK_ID:-0} $kind $name on $(hostname -s): $(nvidia-smi --query-gpu=name,driver_version --format=csv,noheader); start $(date -u +%FT%TZ)"
export ABL_INPUTS="$RUN_DIR/cases.txt $RUN_DIR/dem_abl.sbatch $RUN_DIR/repo/desktop-lpbf/analysis/powder/deposit/dem.py"
ulimit -c 0
if [ "$kind" = s3d ]; then
  ABS=$RUN_DIR/repo/desktop-lpbf/analysis/spreading-3d
  S3D_WORK=$ABL_RUN/out/dem-cal/$name $ABL_TOOLS/jobwrap.sh dem-cal $name -- bash -c "cd $ABS && S3D_WORK=$ABL_RUN/out/dem-cal/$name python s3d.py run --case $name $args"
else
  name=${rest%% *}
  DEME_WORK=$ABL_RUN/out/dem-cal/$name $ABL_TOOLS/jobwrap.sh dem-cal "hop_$name" -- bash -c "cd $GPU_DIR && python hopper_deme.py run --case '$name' --no-refill && python hopper_deme.py post --case '$name'"
fi
echo "end $(date -u +%FT%TZ)"
