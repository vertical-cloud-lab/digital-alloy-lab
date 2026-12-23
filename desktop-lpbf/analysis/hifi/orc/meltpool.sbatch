#!/bin/bash
#SBATCH --job-name=dal503-melt
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --output=logs/melt_%j.out
# Powder-resolved melt pool (issue 503): laserbeamFoam on a DEM-made bed. Usage, from the run folder:
#   sbatch --cpus-per-task=NP --mem=..G --time=.. orc/meltpool.sbatch CASE NP      (CASE under $R/cases/melt)
# Setup as laserbeamFoam's LPBF_small tutorial: blockMesh, setSolidFraction (substrate + DEM spheres -> alpha.metal),
# transformPoints (up becomes -y), decomposePar; then laserbeamFoam in parallel. Restartable from the latest write.
set -o pipefail
source ${DAL503_R:-$HOME/nobackup/autodelete/dal_hpc/runs/503-49981034681}/repo/desktop-lpbf/analysis/hifi/orc/common.sh
CASE=$1; NP=$2
cd $R/cases/melt/$CASE || exit 2
lock env_lock.txt
$PROV begin . --job "melt-$CASE" --lock env_lock.txt --script $R/repo/desktop-lpbf/analysis/hifi/orc/meltpool.sbatch \
  --input $(find system constant initial -type f) case_meta.json --command "meltpool.sbatch $CASE $NP" > /dev/null 2>&1
if [ ! -f processor0/constant/polyMesh/owner ]; then
  foam "set -e; rm -rf 0 processor*; cp -r initial 0; blockMesh > log.blockMesh 2>&1; \
    setSolidFraction -subDivisions 6 > log.setSolidFraction 2>&1; \
    transformPoints -rotate '((0 1 0) (0 0 1))' > log.transformPoints 2>&1; \
    checkMesh > log.checkMesh 2>&1; decomposePar -force > log.decomposePar 2>&1"
  rc=$?; [ $rc -ne 0 ] && { echo "setup failed rc=$rc"; $PROV end . --exit $rc > /dev/null 2>&1; exit $rc; }
fi
foam "$MPI -np $NP laserbeamFoam -parallel >> log.laserbeamFoam 2>&1"
rc=$?
$PROV end . --exit $rc > /dev/null 2>&1
echo "done rc=$rc"
