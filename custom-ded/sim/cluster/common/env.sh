#!/bin/bash
# Shared setup for the custom-DED cluster jobs (issue 469). Source it from a Slurm script or a login shell:
#
#     source "$REPO/custom-ded/sim/cluster/common/env.sh"
#
# ORC compute nodes have no Docker, so every solver runs from an Apptainer image (SIF) pulled once on the
# login node with `bash common/prepare.sh` (compute nodes may not reach Docker Hub). MPI runs inside the
# container on one node (mpirun from the image), which avoids matching the host's MPI.
#
# Layout (CLAUDE.md, "BYU supercomputer (ORC)"): shared installs under ~/dal_hpc, one folder per session
# and run under ~/dal_hpc/runs/<thread>-<run id>, each with its own worktree of this repo.

DAL_HPC=${DAL_HPC:-$HOME/dal_hpc}
SIF_DIR=${SIF_DIR:-$DAL_HPC/containers}
export APPTAINER_CACHEDIR=${APPTAINER_CACHEDIR:-$DAL_HPC/.apptainer-cache}

# OpenFOAM v2406 (ESI): DPMFoam, MPPICFoam, rhoReactingBuoyantFoam, reactingFoam (checked in the image).
OF_IMAGE=${OF_IMAGE:-docker://opencfd/openfoam-default:2406}
OF_SIF=${OF_SIF:-$SIF_DIR/openfoam-default_2406.sif}
OF_BASHRC=${OF_BASHRC:-/usr/lib/openfoam/openfoam2406/etc/bashrc}
# OpenFOAM-10 (Foundation) for laserbeamFoam; the compiled solver lives in $LBF_HOME (see meltpool_lbf/build.sh).
OF10_IMAGE=${OF10_IMAGE:-docker://openfoam/openfoam10-paraview56}
OF10_SIF=${OF10_SIF:-$SIF_DIR/openfoam10-paraview56.sif}
OF10_BASHRC=${OF10_BASHRC:-/opt/openfoam10/etc/bashrc}
LBF_HOME=${LBF_HOME:-$DAL_HPC/laserbeamfoam}

load_apptainer() {
    # `module avail apptainer` on the login node shows what exists; fall back to singularity.
    if ! command -v apptainer >/dev/null 2>&1 && ! command -v singularity >/dev/null 2>&1; then
        module load apptainer >/dev/null 2>&1 || module load singularity >/dev/null 2>&1 || true
    fi
    APPTAINER=$(command -v apptainer || command -v singularity || true)
    if [ -z "$APPTAINER" ]; then
        echo "env.sh: no apptainer or singularity on PATH (try: module avail apptainer)" >&2
        return 1
    fi
    export APPTAINER
}

ensure_sif() {
    # ensure_sif <docker://image> <file.sif>: pull once, record its sha256 next to it
    local image=$1 sif=$2
    if [ ! -s "$sif" ]; then
        mkdir -p "$(dirname "$sif")" "$APPTAINER_CACHEDIR"
        "$APPTAINER" pull "$sif" "$image"
    fi
    [ -s "$sif.sha256" ] || sha256sum "$sif" | awk '{print $1}' > "$sif.sha256"
}

of_exec() {
    # of_exec <command...>: run in the OpenFOAM v2406 image, in the current folder
    "$APPTAINER" exec --bind "$PWD" "$OF_SIF" bash -c "source $OF_BASHRC >/dev/null 2>&1; set -e; $*"
}

of_mpirun() {
    # of_mpirun <solver> [args]: decomposed case on one node, ranks = Slurm tasks
    local n=${SLURM_NTASKS:-1}
    if [ "$n" -le 1 ]; then
        of_exec "$*"
    else
        of_exec "mpirun --oversubscribe -np $n $* -parallel"
    fi
}

of10_exec() {
    # of10_exec <command...>: OpenFOAM-10 image with the laserbeamFoam build on PATH
    "$APPTAINER" exec --bind "$PWD" --bind "$LBF_HOME" "$OF10_SIF" bash -c \
        "source $OF10_BASHRC >/dev/null 2>&1; export FOAM_USER_APPBIN=$LBF_HOME/bin FOAM_USER_LIBBIN=$LBF_HOME/lib; \
         export PATH=$LBF_HOME/bin:\$PATH LD_LIBRARY_PATH=$LBF_HOME/lib:\$LD_LIBRARY_PATH; set -e; $*"
}

of10_mpirun() {
    local n=${SLURM_NTASKS:-1}
    if [ "$n" -le 1 ]; then of10_exec "$*"; else of10_exec "mpirun --oversubscribe -np $n $* -parallel"; fi
}

set_decompose() {
    # set_decompose <case dir> <n>: scotch decomposition for n ranks
    local dir=$1 n=$2
    sed -i "s/^numberOfSubdomains .*/numberOfSubdomains $n;/" "$dir/system/decomposeParDict"
}

run_dir() {
    # run_dir <thread> <run id>: the per-run folder (created), printed on stdout
    local d="$DAL_HPC/runs/$1-$2"
    mkdir -p "$d"
    echo "$d"
}
