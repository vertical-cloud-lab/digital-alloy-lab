#!/bin/bash
#SBATCH --job-name=dal503-build-lbf
#SBATCH --constraint=zen3
#SBATCH --cpus-per-task=32
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --output=logs/build_lbf_%j.out
# Compile laserbeamFoam (branch OpenFoam_com_main, for OpenFOAM v2506) into the run folder, inside the v2506 image.
set -uo pipefail
source $HOME/dal_hpc/runs/503-49969237999/repo/desktop-lpbf/analysis/hifi/orc/common.sh
mkdir -p $R/apps/lbf/bin $R/apps/lbf/lib
cd $R/src/LaserbeamFoam
foam "export WM_NCOMPPROCS=32; ./Allwmake -j 32 > $R/logs/lbf_build.log 2>&1"
ls $R/apps/lbf/bin $R/apps/lbf/lib
