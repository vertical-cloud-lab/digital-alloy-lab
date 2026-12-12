#!/bin/bash
# Mesh and solve one gcfd.py case in the OpenCFD v2406 Docker image (the repo's image, as analysis/cfd/run_case.sh).
#
#   grun.sh <case>                    # blockMesh, checkMesh, simpleFoam, cell centres
#   NP=2 MEM=4g grun.sh <case>        # simpleFoam on NP ranks (scotch)
#   MAPFROM=<src> grun.sh <case>      # start from <src>'s last solution (mapFields, same geometry, other mesh)
# Logs go to <case>/log.*; cases stay under /tmp.
set -euo pipefail
CASE=$(realpath "$1")
NP=${NP:-1}
MEM=${MEM:-3g}
IMG=opencfd/openfoam-run:2406
MOUNTS=(-v "$CASE":/case)
CMD='set -e; cd /case; blockMesh > log.blockMesh 2>&1; checkMesh > log.checkMesh 2>&1 || true; '
if [ -n "${MAPFROM:-}" ]; then
  SRC=$(realpath "$MAPFROM"); MOUNTS+=(-v "$SRC":/src:ro)
  CMD+='mapFields /src -consistent -sourceTime latestTime > log.mapFields 2>&1 || true; '
  CMD+='rm -f 0/*Mean* 0/wallShearStress* 0/yPlus*; '
fi
if [ "$NP" -le 1 ]; then
  CMD+='simpleFoam > log.simpleFoam 2>&1 || true; '
else
  CMD+="foamDictionary -entry numberOfSubdomains -set $NP system/decomposeParDict > /dev/null; "
  CMD+='rm -rf processor*; decomposePar -force > log.decomposePar 2>&1; '
  CMD+="mpirun -np $NP simpleFoam -parallel > log.simpleFoam 2>&1 || true; "
  CMD+='reconstructPar -latestTime > log.reconstructPar 2>&1; rm -rf processor*; '
fi
CMD+='postProcess -func writeCellCentres -latestTime > log.cellCentres 2>&1 || true; '
docker run --rm --memory="$MEM" --cpus="$NP" --cpu-shares="${CPUSHARES:-1024}" --shm-size=256m --user "$(id -u):$(id -g)" -e HOME=/tmp -e OMP_NUM_THREADS=1 \
  -e OMPI_MCA_btl_vader_single_copy_mechanism=none -e OMPI_MCA_rmaps_base_oversubscribe=1 \
  "${MOUNTS[@]}" -w /case "$IMG" bash -c "$CMD"
