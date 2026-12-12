#!/bin/bash
# Mesh and solve one case of the gas mesh study (gas_cases.py) in the OpenCFD v2406 Docker image.
# The steps are those of analysis/cfd/run_case.sh (blockMesh, surfaceFeatureExtract, snappyHexMesh, topoSet,
# createPatch, checkMesh; mapFields from another mesh; simpleFoam), but each container is held to NP cores
# (default 1, serial simpleFoam) so that two cases can run side by side on a 2-core share.
#
#   gas_run_case.sh <case> mesh solve                 # from rest
#   gas_run_case.sh <case> mesh mapfrom <src> solve   # start from <src>'s last solution on another mesh
#   NP=2 MEM=4g gas_run_case.sh <case> solve          # 2 ranks (scotch), as run_case.sh
# Logs go to <case>/log.*; cases stay under /tmp.
set -euo pipefail
CASE=$(realpath "$1"); shift
NP=${NP:-1}
MEM=${MEM:-3g}
IMG=opencfd/openfoam-run:2406
MOUNTS=(-v "$CASE":/case)
CMD='set -e; cd /case; '
while [ $# -gt 0 ]; do
  case "$1" in
    mesh)
      CMD+='blockMesh > log.blockMesh 2>&1; surfaceFeatureExtract > log.surfaceFeatureExtract 2>&1; '
      if [ "$NP" -le 1 ]; then
        CMD+='snappyHexMesh -overwrite > log.snappyHexMesh 2>&1; '
      else   # same dictionaries, snappyHexMesh on NP ranks, then one mesh again
        CMD+="foamDictionary -entry numberOfSubdomains -set $NP system/decomposeParDict > /dev/null; "
        CMD+='rm -rf processor*; decomposePar -force > log.decomposePar.mesh 2>&1; '
        CMD+="mpirun -np $NP snappyHexMesh -parallel -overwrite > log.snappyHexMesh 2>&1; "
        CMD+='reconstructParMesh -constant > log.reconstructParMesh 2>&1; rm -rf processor*; '
      fi
      CMD+='topoSet > log.topoSet 2>&1; '
      CMD+='createPatch -overwrite > log.createPatch 2>&1; checkMesh > log.checkMesh 2>&1 || true; '
      shift ;;
    mapfrom)
      SRC=$(realpath "$2"); MOUNTS+=(-v "$SRC":/src:ro)
      CMD+='{ mapFields /src -consistent -sourceTime latestTime > log.mapFields 2>&1 || '
      CMD+='mapFields /src -sourceTime latestTime >> log.mapFields 2>&1; }; '
      CMD+='rm -f 0/*Mean* 0/wallShearStress* 0/yPlus*; '
      shift 2 ;;
    solve)
      if [ "$NP" -le 1 ]; then
        CMD+='simpleFoam > log.simpleFoam 2>&1 || true; '
      else
        CMD+="foamDictionary -entry numberOfSubdomains -set $NP system/decomposeParDict > /dev/null; "
        CMD+='rm -rf processor*; decomposePar -force > log.decomposePar 2>&1; '
        CMD+="mpirun -np $NP simpleFoam -parallel > log.simpleFoam 2>&1 || true; "
        CMD+='reconstructPar > log.reconstructPar 2>&1; rm -rf processor*; '
      fi
      shift ;;
    *) echo "unknown step $1"; exit 2 ;;
  esac
done
docker run --rm --memory="$MEM" --cpus="$NP" --shm-size=256m --user "$(id -u):$(id -g)" -e HOME=/tmp -e OMP_NUM_THREADS=1 \
  -e OMPI_MCA_btl_vader_single_copy_mechanism=none -e OMPI_MCA_rmaps_base_oversubscribe=1 \
  "${MOUNTS[@]}" -w /case "$IMG" bash -c "$CMD"
