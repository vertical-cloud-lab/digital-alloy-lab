#!/bin/bash
#SBATCH --job-name=dal503-crossflow
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --output=logs/crossflow_%j.out
# Cross-flow LES over the bed (issue 503, audit item 4): pimpleFoam + WALE on a make_crossflow.py case. Usage, from
# the run folder:  sbatch --cpus-per-task=NP --mem=..G --time=.. orc/crossflow.sbatch CASE NP   (CASE under cases/crossflow)
# Same steps as purge.sbatch: a parallel mesh (blockMesh, decomposePar of the background, snappyHexMesh, topoSet,
# createPatch), the uniform 0 fields copied into every processor folder, checkMesh, then the solver. Restartable from
# the latest write; every write is kept (purgeWrite 0).
set -o pipefail
source ${DAL503_R:-$HOME/nobackup/autodelete/dal_hpc/runs/503-49981034681}/repo/desktop-lpbf/analysis/hifi/orc/common.sh
CASE=$1; NP=$2
cd $R/cases/crossflow/$CASE || exit 2
lock env_lock.txt
$PROV begin . --job "crossflow-$CASE" --lock env_lock.txt --script $R/repo/desktop-lpbf/analysis/hifi/orc/crossflow.sbatch \
  --input $(find system constant/triSurface 0 -type f) case_meta.json --command "crossflow.sbatch $CASE $NP" > /dev/null 2>&1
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
foam "$MPI -np $NP pimpleFoam -parallel >> log.pimpleFoam 2>&1"
rc=$?
$PROV end . --exit $rc > /dev/null 2>&1
echo "done rc=$rc"
