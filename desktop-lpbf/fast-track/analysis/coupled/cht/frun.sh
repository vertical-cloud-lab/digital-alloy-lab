#!/bin/bash
# Run one step of a coupled-model gas case in the OpenCFD v2406 image (as pareto/gas-cfd/grun.sh and
# analysis/cfd/run_case.sh). Cases stay under /tmp; logs go to <case>/log.*.
#
#   frun.sh <case> mesh                 # blockMesh, checkMesh
#   frun.sh <case> solve [solver]       # solver (default simpleFoam) on NP ranks, reconstruct the last time
#   frun.sh <case> post                 # writeCellCentres on the last time
# Env: NP (default 2), MEM (default 4g), IMG (default opencfd/openfoam-dev:2406, a superset of openfoam-run:2406).
set -euo pipefail
CASE=$(realpath "$1"); shift
NP=${NP:-2}
MEM=${MEM:-4g}
IMG=${IMG:-opencfd/openfoam-dev:2406}
CMD='set -e; cd /case; '
while [ $# -gt 0 ]; do
  case "$1" in
    mesh) CMD+='blockMesh > log.blockMesh 2>&1; checkMesh > log.checkMesh 2>&1 || true; '; shift ;;
    solve)
      S=${2:-simpleFoam}; [ $# -ge 2 ] && shift
      if [ "$NP" -le 1 ]; then CMD+="$S > log.$S 2>&1 || true; "
      else
        CMD+="foamDictionary -entry numberOfSubdomains -set $NP system/decomposeParDict > /dev/null; "
        CMD+='rm -rf processor*; decomposePar -force > log.decomposePar 2>&1; '
        CMD+="mpirun -np $NP $S -parallel > log.$S 2>&1 || true; "
        CMD+='reconstructPar -latestTime > log.reconstructPar 2>&1; rm -rf processor*; '
      fi
      shift ;;
    post) CMD+='postProcess -func writeCellCentres -latestTime > log.cellCentres 2>&1 || true; '; shift ;;
    *) echo "unknown step $1"; exit 2 ;;
  esac
done
docker run --rm --memory="$MEM" --cpus="$NP" --shm-size=256m --user "$(id -u):$(id -g)" -e HOME=/tmp -e OMP_NUM_THREADS=1 \
  -e OMPI_MCA_btl_vader_single_copy_mechanism=none -e OMPI_MCA_rmaps_base_oversubscribe=1 \
  -v "$CASE":/case -w /case "$IMG" bash -c "$CMD"
