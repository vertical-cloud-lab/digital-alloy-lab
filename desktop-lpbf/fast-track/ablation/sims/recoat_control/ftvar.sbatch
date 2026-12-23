#!/bin/bash
# ftctl ablation array (issue 558, recoat_control): task i -> suite/seed from the table. CPU only.
#   sbatch -p physics2 --qos=standby --array=0-9 --time=02:00:00 --mem=4G --cpus-per-task=1 --job-name=abl558-control-ft \
#     --output=$ABL_RUN/control/logs/%x_%A_%a.out --chdir=$ABL_RUN/control ftvar.sbatch
source ~/nobackup/archive/dal_hpc/runs/558-50184435306/code/orc/env.sh
. $ABL_RUN/control/venv/bin/activate
SUITES=(build build build build build m5 m5 m5 twosided twosided)
SEEDS=(1 2 3 4 5 1 2 3 1 2)
i=${SLURM_ARRAY_TASK_ID:-0}; suite=${SUITES[$i]}; seed=${SEEDS[$i]}
export ABL_INPUTS="$ABL_RUN/control/ftvar.py $ABL_RUN/control/ftvar.sbatch"
$ABL_TOOLS/jobwrap.sh control-$suite seed$seed -- python $ABL_RUN/control/ftvar.py --suite $suite --seed $seed
