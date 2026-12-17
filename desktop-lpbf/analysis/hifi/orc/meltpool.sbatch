#!/bin/bash
#SBATCH --job-name=dal503-melt
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --time=4-00:00:00
#SBATCH --output=logs/melt_%j.out
# Powder-resolved melt pool (issue 503): laserbeamFoam on a DEM-made bed. Usage:
#   sbatch --cpus-per-task=NP --mem=..G meltpool.sbatch CASE_DIR NP
set -uo pipefail
source $HOME/dal_hpc/runs/503-49969237999/repo/desktop-lpbf/analysis/hifi/orc/common.sh
C=$1; NP=$2
cd $C
lock env_lock.txt
$PROV begin . --job "melt-$(basename $C)" --lock env_lock.txt --script $R/repo/desktop-lpbf/analysis/hifi/orc/meltpool.sbatch \
  --input $(find system constant initial -type f) case_meta.json --command "meltpool.sbatch $(basename $C) $NP" > /dev/null
if [ ! -d processor0 ]; then
  foam "set -e; rm -rf 0; cp -r initial 0; blockMesh > log.blockMesh 2>&1; \
    setSolidFraction -subDivisions 6 > log.setSolidFraction 2>&1; \
    transformPoints -rotate '((0 1 0) (0 0 1))' > log.transformPoints 2>&1; \
    checkMesh > log.checkMesh 2>&1; decomposePar -force > log.decomposePar 2>&1"
  rc=$?; [ $rc -ne 0 ] && { echo "setup failed rc=$rc"; $PROV end . --exit $rc > /dev/null; exit $rc; }
fi
foam "$MPI -np $NP laserbeamFoam -parallel >> log.laserbeamFoam 2>&1"
rc=$?
foam "reconstructPar > log.reconstructPar 2>&1" || true
$PROV end . --exit $rc > /dev/null
echo "done rc=$rc"
