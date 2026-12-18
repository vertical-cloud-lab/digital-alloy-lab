#!/bin/bash
# mesh check: the baseline at 9 / 18 mm (the repo's finer mesh), one task
source ~/nobackup/archive/dal_hpc/runs/558-50184435306/code/orc/env.sh
export HMAX=9 HBENCH=18
export ABL_INPUTS="$ABL_RUN/structure/sims/abl_fixture.py $ABL_RUN/structure/sims/run_case.sh"
$ABL_TOOLS/jobwrap.sh structure-mesh baseline_h9_18 -- bash $ABL_RUN/structure/sims/run_case.sh baseline
