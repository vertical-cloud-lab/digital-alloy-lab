#!/bin/bash
source ~/nobackup/archive/dal_hpc/runs/558-50184435306/code/orc/env.sh
export ABL_KEEP=$ABL_RUN/gas/keep
read T SRC FROM END CO NP < <(grep -v '^#' $ABL_RUN/gas/restart_tasks.txt | sed -n "${SLURM_ARRAY_TASK_ID}p")
export ABL_INPUTS="$ABL_RUN/gas/restart_case.sh"
$ABL_TOOLS/jobwrap.sh gas-purge $T -- bash $ABL_RUN/gas/restart_case.sh $SRC $FROM $END $CO $NP
