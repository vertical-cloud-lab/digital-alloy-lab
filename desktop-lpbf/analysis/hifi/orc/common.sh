#!/bin/bash
# Shared setup for the issue 503 ORC jobs. Sourced by the job scripts; prints nothing beyond ~.
#   R     this session's run folder (cases, logs, the repo clone); DAL503_R overrides it. It is on ~/nobackup/autodelete
#         because ~ reached its 2,000,000-file quota (df -i), which is what killed the first session's purge jobs
#   APPS  the installs built by the first session (OpenFOAM v2506 image, laserbeamFoam, Kokkos/Cabana/Finch/ExaCA),
#         left where they are and used read-only
R=$(readlink -f "${DAL503_R:-$HOME/nobackup/autodelete/dal_hpc/runs/503-49981034681}")  # home hit its 2M-file limit on 2026-12-17
APPS=$(readlink -f "${DAL503_APPS:-$HOME/dal_hpc/runs/503-49969237999/apps}")
SRC=$(readlink -f "${DAL503_SRC:-$HOME/dal_hpc/runs/503-49969237999/src}")
# readlink -f: ~/nobackup is a symlink to a path the container does not see, so binds and the working directory must
# be physical paths (the first purge resubmission, jobs 16478094-104, all stopped on "failed to set working directory")
SIF=$APPS/of2506dev.sif
export REPO=$R/repo
PROV="python3 -I $R/repo/desktop-lpbf/fast-track/analysis/coupled/orc/provenance.py"
module load apptainer/1.4.5-hehrqcp >/dev/null 2>&1
export OMPI_MCA_btl_vader_single_copy_mechanism=none
lock() {  # $1 = lock file: apptainer, the image's sha256, OpenFOAM's version, modules, CPU and GPU
  {
    echo "apptainer: $(apptainer --version)"
    echo "image: of2506dev.sif = docker://opencfd/openfoam-dev:2506 sha256 $(sha256sum $SIF | cut -d' ' -f1)"
    apptainer exec $SIF bash -c 'source /usr/lib/openfoam/openfoam2506/etc/bashrc >/dev/null 2>&1; echo "openfoam: $WM_PROJECT_VERSION $(cat $WM_PROJECT_DIR/META-INFO/api-info 2>/dev/null | tr "\n" " ")"; mpirun --version | head -1'
    echo "laserbeamFoam: $(git -C $SRC/LaserbeamFoam rev-parse HEAD 2>/dev/null)"
    echo "repo: $(git -C $R/repo rev-parse HEAD 2>/dev/null)"
    echo "modules:"; module -t list 2>&1
    echo "cpu: $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2)"
    command -v nvidia-smi >/dev/null && nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
  } 2>&1 | sed -e "s#$HOME#~#g" -e "s#$R#<run>#g" -e "s#$APPS#<apps>#g" -e "s#$SRC#<src>#g" > "$1"
}
foam() {  # run a command line inside the image with OpenFOAM (and laserbeamFoam) on the path
  apptainer exec --bind $R --bind $APPS --pwd "$(pwd -P)" $SIF bash -c "source /usr/lib/openfoam/openfoam2506/etc/bashrc >/dev/null 2>&1; \
    export FOAM_USER_APPBIN=$APPS/lbf/bin FOAM_USER_LIBBIN=$APPS/lbf/lib; \
    export PATH=$APPS/lbf/bin:\$PATH LD_LIBRARY_PATH=$APPS/lbf/lib:\$LD_LIBRARY_PATH; $1"
}
MPI="mpirun --mca ras ^slurm --mca plm ^slurm --bind-to core --map-by core"
