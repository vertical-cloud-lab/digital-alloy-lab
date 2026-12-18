#!/bin/bash
# run_gas_case.sh <tag> <bed> <vent> <inlet> <lpm> <t_end> [res] [np]   (run inside jobwrap, cwd = task folder)
# Builds the case with make_variant.py, meshes and solves rhoReactingBuoyantFoam in the v2506 image.
set -uo pipefail
TAG=$1; BED=$2; VENT=$3; INLET=$4; LPM=$5; TEND=$6; RES=${7:-coarse}; NP=${8:-16}; CO=${9:-30}
module load apptainer 2>/dev/null
W=$(readlink -f .); CASE=$W/case
$ABL_PY $ABL_RUN/gas/make_variant.py --cfd $ABL_CODE/desktop-lpbf/fast-track/analysis/cfd --geom $ABL_RUN/gas/geom/$BED --out $CASE \
  --vent $VENT --inlet $INLET --lpm $LPM --res $RES --t-end $TEND --max-co $CO || exit 2
SOLVE='mpirun --oversubscribe -np '$NP' rhoReactingBuoyantFoam -parallel'
apptainer exec --bind $W:$W $OF_SIF bash -c '. /usr/lib/openfoam/openfoam2506/etc/bashrc; export TMPDIR=/tmp OMPI_MCA_btl_vader_single_copy_mechanism=none; set -x; cd '$CASE'
blockMesh > log.blockMesh 2>&1; surfaceFeatureExtract > log.surfaceFeatureExtract 2>&1
snappyHexMesh -overwrite > log.snappyHexMesh 2>&1; topoSet > log.topoSet 2>&1
createPatch -overwrite > log.createPatch 2>&1; checkMesh > log.checkMesh 2>&1
foamDictionary -entry numberOfSubdomains -set '$NP' system/decomposeParDict >/dev/null
decomposePar -force > log.decomposePar 2>&1
'"$SOLVE"' > log.solve 2>&1
reconstructPar > log.reconstructPar 2>&1; rm -rf processor*'
echo done rc=$?
