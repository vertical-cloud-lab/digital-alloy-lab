#!/bin/bash
# sbatch --array=1-11 ... purge_array.sh : one row of purge_tasks.txt per array task
source ~/nobackup/archive/dal_hpc/runs/558-50184435306/code/orc/env.sh
export ABL_KEEP=$ABL_RUN/gas/keep
read T BED VENT INLET LPM TEND RES NP CO < <(grep -v '^#' $ABL_RUN/gas/purge_tasks.txt | sed -n "${SLURM_ARRAY_TASK_ID}p")
export ABL_INPUTS="$ABL_RUN/gas/make_variant.py $ABL_RUN/gas/run_gas_case.sh $ABL_RUN/gas/geom/$BED/geom.json $ABL_RUN/gas/geom/$BED/ft.stl"
$ABL_TOOLS/jobwrap.sh gas-purge $T -- bash $ABL_RUN/gas/run_gas_case.sh $T $BED $VENT $INLET $LPM $TEND $RES $NP ${CO:-30}
