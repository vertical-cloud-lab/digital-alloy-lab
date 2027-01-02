#!/bin/bash
# One modal case of the structure stream (issue 558): run_case.sh <case> ; run under jobwrap.sh from sbatch.
# Writes into the cwd (jobwrap's task folder): struct-fixture.json (results), scratch in ./scratch.
set -e
CASE=$1
source ~/nobackup/archive/dal_hpc/runs/558-50184435306/code/orc/env.sh
mkdir -p bin scratch; ln -sf "$CCX_BIN" bin/ccx; export PATH=$PWD/bin:$PATH
export ABL_FEA=$ABL_CODE/desktop-lpbf/fast-track/analysis/fea
export ABL_OUT=$PWD/out FT_STRUCT_RUN=$PWD/scratch/struct
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-8} OMP_STACKSIZE=512M
export ABL_NMODES=${ABL_NMODES:-30}
$ABL_PY $ABL_RUN/structure/sims/abl_fixture.py run $CASE ${HMAX:-12} ${HBENCH:-25}
