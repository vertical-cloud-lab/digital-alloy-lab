#!/bin/bash
# laserbeamFoam bead-on-plate run for one meltpool_lbf row of ../cases.csv (issue 469). Ready; not submitted.
#
#   bash repo/custom-ded/sim/cluster/meltpool_lbf/build.sh              # once (shared install in ~/dal_hpc)
#   cd ~/dal_hpc/runs/<thread>-<run id>
#   sbatch --export=ALL,CASE_ID=M03,REPO=$PWD/repo repo/custom-ded/sim/cluster/meltpool_lbf/run.sbatch
#   sbatch --array=1-4 --export=ALL,REPO=$PWD/repo repo/custom-ded/sim/cluster/meltpool_lbf/run.sbatch
#
# CPU solver (no GPU). No --qos; add --constraint=zen3 for the m12 AMD nodes.
#SBATCH --job-name=ded-lbf
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --mem=32G
#SBATCH --time=12:00:00
#SBATCH --output=slurm-%x-%A_%a.out
set -euo pipefail
: "${REPO:?set REPO to the worktree of this run}"
HERE=$REPO/custom-ded/sim/cluster
source "$HERE/common/env.sh"
load_apptainer
PY=${PY:-python3}
if [ -z "${CASE_ID:-}" ]; then
    CASE_ID=$($PY "$HERE/meltpool_lbf/make_case.py" --list | sed -n "${SLURM_ARRAY_TASK_ID:?set CASE_ID or use --array}p")
fi
RUN=${RUN_DIR:-$PWD}
CASE=$RUN/$CASE_ID
$PY "$HERE/meltpool_lbf/make_case.py" "$CASE_ID" --tutorial "$LBF_HOME/src/tutorials/laserbeamFoam/Plate2D" \
    --out "$CASE" --ntasks "${SLURM_NTASKS:-1}"
cd "$CASE"
$PY "$HERE/common/provenance.py" start --job-dir . --repo "$REPO" --sif "$OF10_SIF" \
    --command "blockMesh; setFields; decomposePar; laserbeamFoam -parallel; reconstructPar (laserbeamFoam $(cat "$LBF_HOME/COMMIT"))"
cp -r initial 0
mv 0/alpha.metal.orig 0/alpha.metal 2>/dev/null || true
of10_exec "blockMesh > log.blockMesh 2>&1 && checkMesh > log.checkMesh 2>&1 && setFields > log.setFields 2>&1"
if [ "${SLURM_NTASKS:-1}" -gt 1 ]; then of10_exec "decomposePar -force > log.decomposePar 2>&1"; fi
of10_mpirun laserbeamFoam > log.laserbeamFoam 2>&1
if [ "${SLURM_NTASKS:-1}" -gt 1 ]; then of10_exec "reconstructPar -newTimes > log.reconstructPar 2>&1"; fi
# pool size on the last write: cells with alpha.metal > 0.5 and T above the liquidus (foamPostProcess, OF-10)
of10_exec "foamPostProcess -latestTime -func 'fieldMinMax(T)' > log.post 2>&1 || true"
$PY "$HERE/common/provenance.py" finish --job-dir . --manifest "$RUN/MANIFEST.csv"
