#!/bin/bash
# Set-up for the DEME runs on BYU's ORC (issue #346), after byu-vcl's hpc/byu_rc/orc.sh.
#   bash env.sh setup     # once, on a login node (compute nodes have no internet): conda env, repo clone, folders
#   source env.sh         # in a job: paths and caches; then `activate`
# Paths, all overridable: VCL_HPC_DIR (default ~/dal_hpc, this repo's ORC work folder; byu-vcl uses ~/vcl_hpc), DAL_REPO (default
# ~/digital-alloy-lab), DEME_ENV (dal-deme), DEME_WORK (results, default $VCL_HPC_DIR/deme).
export WORK="${VCL_HPC_DIR:-$HOME/dal_hpc}"
export REPO="${DAL_REPO:-$HOME/digital-alloy-lab}"
export DEME_ENV="${DEME_ENV:-dal-deme}"
export DEME_WORK="${DEME_WORK:-$WORK/deme}"
export GPU_DIR="$REPO/desktop-lpbf/analysis/powder/deposit/gpu"
# DEME compiles its kernels at run time (NVRTC); a cold compile can take tens of minutes. Compiled kernels are kept
# here, shared by later jobs; the header cache is one file per job, on the node's own disk.
export DEME_JIT_CACHE_DIR="${DEME_JIT_CACHE_DIR:-$WORK/deme_jit_cache}"
export DEME_PERSISTENT_JITIFY_CACHE="${DEME_PERSISTENT_JITIFY_CACHE:-${TMPDIR:-/tmp}/deme_headers_${SLURM_JOB_ID:-$$}.bin}"
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-1}"
export PYTHONUNBUFFERED=1

activate() {
    module purge
    module load miniforge3
    eval "$(conda shell.bash hook)"
    conda activate "$DEME_ENV"
}

setup() {
    mkdir -p "$WORK/logs" "$DEME_WORK" "$DEME_JIT_CACHE_DIR"
    module load miniforge3
    eval "$(conda shell.bash hook)"
    if [ -d "$HOME/.conda/envs/$DEME_ENV" ]; then
        echo "environment $DEME_ENV exists; remove it to rebuild: conda env remove -n $DEME_ENV"
    else
        mamba create -y -q -n "$DEME_ENV" python=3.12
        conda activate "$DEME_ENV"
        # DEME 3.2.0's wheel for CUDA 12 (NVRTC and the CUDA runtime come as pip packages; driver >= CUDA 12.8 needed,
        # the L40S nodes' 580 driver is CUDA 13.0). mujoco for motor_mujoco's motion tables, scipy for the posts.
        PIP_TIMEOUT=600 PIP_RETRIES=2 python -m pip install -q "deme[cuda12]==3.2.0" numpy scipy mujoco matplotlib
        python -c 'import deme, numpy, mujoco; print("deme", deme.__version__)' \
            || echo "deme does not import on a login node without a GPU driver (libcuda.so.1): check it in a job"
        conda deactivate
    fi
    [ -d "$REPO/.git" ] || git clone -q --filter=blob:none https://github.com/vertical-cloud-lab/digital-alloy-lab.git "$REPO"
    echo "repo: ${REPO/#"$HOME"/\~} at $(git -C "$REPO" rev-parse --short HEAD); results: ${DEME_WORK/#"$HOME"/\~}"
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then
    case "${1:-}" in
        setup) setup ;;
        *) echo "usage: bash env.sh setup   (or: source env.sh; activate)"; exit 2 ;;
    esac
fi
