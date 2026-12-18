#!/bin/bash
# sbatch --array=0-N job.sbatch ; CASES file lists one case a line
source ~/nobackup/archive/dal_hpc/runs/558-50184435306/code/orc/env.sh
CASE=$(sed -n "$((SLURM_ARRAY_TASK_ID+1))p" $ABL_RUN/structure/sims/cases.txt)
export ABL_INPUTS="$ABL_RUN/structure/sims/abl_fixture.py $ABL_RUN/structure/sims/run_case.sh"
$ABL_TOOLS/jobwrap.sh structure-modal $CASE -- bash $ABL_RUN/structure/sims/run_case.sh $CASE
