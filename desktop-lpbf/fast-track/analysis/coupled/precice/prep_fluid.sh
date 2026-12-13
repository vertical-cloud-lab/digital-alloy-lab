#!/bin/bash
# Fluid half of a coupled bed case: copy an uncoupled, solved gas case and split the `bed` patch off `floor`.
#
#   bash prep_fluid.sh RUN_DIR SRC_GAS_CASE
#
# RUN_DIR/fluid-openfoam gets SRC's constant/ and system/ and the solved fields of SRC's latest time.
# cases/topoSetDict picks the floor faces with x <= 0.068 m and |y| <= 0.0325 m (the open bed between the
# nozzle and the collector); `createPatch -overwrite` moves them into patch `bed`. createPatch in OpenFOAM
# v2406 does not map fields, so split_floor.py splits every field's `floor` entry into `floor` + `bed` and
# checks the new face order against face centers written before and after (it stops on any mismatch).
#
# OpenFOAM commands run directly when OpenFOAM v2406 is loaded (topoSet on PATH), otherwise inside the
# dal-precice image: Apptainer with $PSIF (ORC, see orc/lib.sh), or Docker with ${PRECICE_IMAGE:-dal-precice:2406}.
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
RUN=$(mkdir -p "$1" && cd "$1" && pwd)
SRC=$(cd "$2" && pwd)
F=$RUN/fluid-openfoam
T=$(find "$SRC" -mindepth 1 -maxdepth 1 -type d -printf '%f\n' | grep -E '^[0-9]+(\.[0-9]+)?([eE][+-]?[0-9]+)?$' | sort -g | tail -1)
[ -n "$T" ] && [ "$T" != 0 ] || { echo "prep_fluid.sh: no solved time directory in $SRC" >&2; exit 1; }
echo "prep_fluid.sh: $SRC at time $T -> $F"

rm -rf "$F"; mkdir -p "$F/$T" "$F/prep"
cp -r "$SRC/constant" "$SRC/system" "$F/"
for f in T U alphat k nut omega p p_rgh phi; do cp "$SRC/$T/$f" "$F/$T/"; done
[ -d "$SRC/$T/uniform" ] && cp -r "$SRC/$T/uniform" "$F/$T/"
cp "$HERE/cases/topoSetDict" "$HERE/cases/createPatchDict" "$F/system/"
cp "$F/constant/polyMesh/boundary" "$F/prep/boundary.orig"

foam() {  # run a shell string with OpenFOAM v2406 loaded
    if command -v topoSet > /dev/null 2>&1; then
        bash -c "$1"
    elif [ -n "${PSIF:-}" ] && command -v apptainer > /dev/null 2>&1; then
        apptainer exec --cleanenv --bind "$RUN" "$PSIF" bash -c "source /usr/lib/openfoam/openfoam2406/etc/bashrc > /dev/null 2>&1; $1"
    elif command -v docker > /dev/null 2>&1; then
        ${DOCKER:-sudo -n docker} run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp --cpus="${PREP_CPUS:-1}" -v "$RUN:$RUN" \
            "${PRECICE_IMAGE:-dal-precice:2406}" -c "$1"
    else
        echo "prep_fluid.sh: needs OpenFOAM v2406 on PATH, \$PSIF + apptainer, or docker" >&2; return 1
    fi
}

foam "set -e; cd '$F'
  postProcess -func writeCellCentres -time $T > log.writeCellCentres.orig 2>&1
  mv $T/C prep/C.orig; rm -f $T/Cx $T/Cy $T/Cz
  topoSet > log.topoSet 2>&1
  cp \$(find constant $T -path '*polyMesh/sets/bedFaces' | head -1) prep/bedFaces
  createPatch -overwrite > log.createPatch 2>&1
  postProcess -func writeCellCentres -time $T > log.writeCellCentres 2>&1
  mv $T/C prep/C.new; rm -f $T/Cx $T/Cy $T/Cz"
python3 -I "$HERE/split_floor.py" "$F" "$T"
