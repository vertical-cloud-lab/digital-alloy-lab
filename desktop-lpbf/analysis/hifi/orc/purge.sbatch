#!/bin/bash
#SBATCH --job-name=dal503-purge
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --output=logs/purge_%j.out
# Full-fidelity buoyant purge (issue 503). Usage, from the run folder:
#   sbatch --cpus-per-task=NP --mem=..G --time=.. orc/purge.sbatch CASE NP
# Meshes in parallel (blockMesh, decomposePar of the background mesh, snappyHexMesh, topoSet, createPatch), copies
# the uniform 0 fields into every processor folder (they include setConstraintTypes), checks the mesh in parallel,
# then runs rhoReactingBuoyantFoam with WALE LES. The first session's version reconstructed the mesh and decomposed
# it again, and that second decomposePar is where its L2 and L3 jobs died (processorN/0 could not be created right
# after the processor folders were deleted on the shared filesystem). Restartable: with a mesh in the processor
# folders it resumes from the latest written time (startFrom latestTime); every write is kept (purgeWrite 0).
set -o pipefail
source ${DAL503_R:-$HOME/nobackup/autodelete/dal_hpc/runs/503-49981034681}/repo/desktop-lpbf/analysis/hifi/orc/common.sh
CASE=$1; NP=$2
cd $R/cases/purge/$CASE || exit 2
lock env_lock.txt
$PROV begin . --job "purge-$CASE" --lock env_lock.txt --script $R/repo/desktop-lpbf/analysis/hifi/orc/purge.sbatch \
  --input $(find system constant/triSurface 0 -type f) case_meta.json --command "purge.sbatch $CASE $NP" > /dev/null 2>&1
if [ ! -f processor0/constant/polyMesh/owner ] || [ ! -f log.createPatch ]; then
  rm -rf processor* 0.orig && cp -r 0 0.orig
  foam "set -e; foamDictionary -entry numberOfSubdomains -set $NP system/decomposeParDict > /dev/null; \
    blockMesh > log.blockMesh 2>&1; surfaceFeatureExtract > log.surfaceFeatureExtract 2>&1; \
    decomposePar -force -noZero > log.decomposePar.mesh 2>&1 || decomposePar -force > log.decomposePar.mesh 2>&1; \
    $MPI -np $NP snappyHexMesh -parallel -overwrite > log.snappyHexMesh 2>&1; \
    $MPI -np $NP topoSet -parallel > log.topoSet 2>&1; \
    $MPI -np $NP createPatch -parallel -overwrite > log.createPatch 2>&1"
  rc=$?
  [ $rc -ne 0 ] && { echo "mesh failed rc=$rc"; $PROV end . --exit $rc > /dev/null 2>&1; exit $rc; }
  for d in processor*; do rm -rf $d/0; cp -r 0.orig $d/0; done
  foam "$MPI -np $NP checkMesh -parallel -constant > log.checkMesh 2>&1" || true
fi
grep -E "cells:|Mesh OK|Failed" log.checkMesh | head -3
foam "$MPI -np $NP rhoReactingBuoyantFoam -parallel >> log.rhoReactingBuoyantFoam 2>&1"
rc=$?
$PROV end . --exit $rc > /dev/null 2>&1
echo "done rc=$rc"
