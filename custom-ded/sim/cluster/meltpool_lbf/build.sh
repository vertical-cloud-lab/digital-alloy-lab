#!/bin/bash
# Build laserbeamFoam (Flint et al. 2023, SoftwareX 21:101299, doi:10.1016/j.softx.2022.101299; GPL-3.0) against
# OpenFOAM-10 inside the Apptainer image, into ~/dal_hpc/laserbeamfoam (shared install). Run once, on the login
# node (it needs network for the clone) or in a short CPU job after the clone:
#
#   bash custom-ded/sim/cluster/common/prepare.sh of10
#   bash custom-ded/sim/cluster/meltpool_lbf/build.sh
#
# Pinned to the OpenFOAM-10 branch (OpenFoam_Org_main) at the commit read on 2026-12-16. Upstream's default
# branch (OpenFoam_com_main) targets ESI OpenFOAM v2506 instead; switching to it means a v2506 image and
# re-checking the dictionaries make_case.py writes.
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/../common/env.sh"
load_apptainer
ensure_sif "$OF10_IMAGE" "$OF10_SIF"
LBF_COMMIT=${LBF_COMMIT:-38dd5fb967f1fd661dd914b45f6915d95c8a32e5}
mkdir -p "$LBF_HOME"/{bin,lib}
if [ ! -d "$LBF_HOME/src/.git" ]; then
    git clone https://github.com/laserbeamfoam/LaserbeamFoam.git "$LBF_HOME/src"
fi
git -C "$LBF_HOME/src" fetch -q origin OpenFoam_Org_main || true
git -C "$LBF_HOME/src" checkout -q "$LBF_COMMIT"
cd "$LBF_HOME/src"
"$APPTAINER" exec --bind "$LBF_HOME" "$OF10_SIF" bash -c "source $OF10_BASHRC >/dev/null 2>&1; \
    export FOAM_USER_APPBIN=$LBF_HOME/bin FOAM_USER_LIBBIN=$LBF_HOME/lib; ./Allwmake -j ${SLURM_NTASKS:-4}" \
    > "$LBF_HOME/build.log" 2>&1
ls "$LBF_HOME/bin"
git -C "$LBF_HOME/src" rev-parse HEAD > "$LBF_HOME/COMMIT"
echo "laserbeamFoam built at $(cat "$LBF_HOME/COMMIT")"
