#!/bin/bash
# rhoReactingBuoyantFoam O2 species run for one row of ../cases.csv (issue 469). Ready to run on BYU ORC; not submitted.
#
#   cd ~/dal_hpc/runs/<thread>-<run id>        # this run's folder, with its worktree in ./repo
#   sbatch --export=ALL,CASE_ID=O04,REPO=$PWD/repo repo/custom-ded/sim/cluster/stream_dpm/run.sbatch
#   # or all stream rows as an array (O01..O09 in cases.csv order):
#   sbatch --array=1-9 --export=ALL,REPO=$PWD/repo repo/custom-ded/sim/cluster/stream_dpm/run.sbatch
#
# No --qos (ORC picks). CPU jobs without a constraint land on m8 (Intel); add --constraint=zen3 for m12 (AMD).
# Set --ntasks/--mem/--time from the row's ntasks, mem_gb and wall_h in cases.csv (defaults: the medium mesh).
#SBATCH --job-name=ded-o2
#SBATCH --nodes=1
#SBATCH --ntasks=16
#SBATCH --mem=16G
#SBATCH --time=10:00:00
#SBATCH --output=slurm-%x-%A_%a.out
set -euo pipefail
: "${REPO:?set REPO to the worktree of this run}"
HERE=$REPO/custom-ded/sim/cluster
source "$HERE/common/env.sh"
load_apptainer
PY=${PY:-python3}
if [ -z "${CASE_ID:-}" ]; then
    CASE_ID=$($PY "$HERE/o2_species/make_case.py" --list | sed -n "${SLURM_ARRAY_TASK_ID:?set CASE_ID or use --array}p")
fi
RUN=${RUN_DIR:-$PWD}
CASE=$RUN/$CASE_ID
$PY "$HERE/o2_species/make_case.py" "$CASE_ID" --out "$CASE" --ntasks "${SLURM_NTASKS:-1}"
cd "$CASE"
$PY "$HERE/common/provenance.py" start --job-dir . --repo "$REPO" --sif "$OF_SIF" \
    --command "blockMesh; topoSet; createPatch -overwrite; decomposePar; rhoReactingBuoyantFoam -parallel; reconstructPar"
of_exec "blockMesh > log.blockMesh 2>&1 && topoSet > log.topoSet 2>&1 && createPatch -overwrite > log.createPatch 2>&1 \
         && checkMesh > log.checkMesh 2>&1"
grep -q "Mesh OK" log.checkMesh || { echo "checkMesh failed"; exit 1; }
if [ "${SLURM_NTASKS:-1}" -gt 1 ]; then of_exec "decomposePar -force > log.decomposePar 2>&1"; fi
of_mpirun rhoReactingBuoyantFoam > log.solver 2>&1
if [ "${SLURM_NTASKS:-1}" -gt 1 ]; then of_exec "reconstructPar -newTimes > log.reconstructPar 2>&1"; fi
$PY "$HERE/o2_species/post.py" . > post.json
$PY "$HERE/common/provenance.py" finish --job-dir . --manifest "$RUN/MANIFEST.csv"
