#!/bin/bash
# The two hopper cases (cases.txt lines 5 and 6: T3 hopper at 12 V and motor off) together on one GPU, through jobwrap.
#SBATCH --nodes=1
#SBATCH --ntasks=1
set -o pipefail
source ~/nobackup/archive/dal_hpc/runs/558-50184435306/code/orc/env.sh
export RUN_DIR=$ABL_RUN/dem
export DEM_MU_PP=0.38 DEM_MU_PW=0.39 DEM_ETA_SCALE=1.23
source "$RUN_DIR/repo/desktop-lpbf/analysis/spreading-3d/orc/env_s3d.sh"
echo "job $SLURM_JOB_ID on $(hostname -s): $(nvidia-smi --query-gpu=name,driver_version --format=csv,noheader); start $(date -u +%FT%TZ)"
export ABL_INPUTS="$RUN_DIR/cases.txt $RUN_DIR/hop2.sbatch $RUN_DIR/repo/desktop-lpbf/analysis/powder/deposit/dem.py"
ulimit -c 0
for ln in 5 6; do
  line=$(sed -n "${ln}p" "$RUN_DIR/cases.txt"); name=${line#* }
  DEME_WORK=$ABL_RUN/out/dem-cal/$name $ABL_TOOLS/jobwrap.sh dem-cal "hop_$name" -- bash -c "cd $GPU_DIR && python hopper_deme.py run --case '$name' --no-refill && python hopper_deme.py post --case '$name'" &
  sleep 5
done
wait
echo "end $(date -u +%FT%TZ)"
