#!/bin/bash
# Paths for issue 502's runs on ORC, sourced by the sbatch scripts here. Everything a job writes goes under RUN_DIR,
# on scratch (~/nobackup/archive/...): on 17 Dec 2026 the home folder was at its 2,000,000-file quota, so a job
# could not create even a folder there. Caches that would default to home (CUDA's, matplotlib's) go there too.
: "${RUN_DIR:?set RUN_DIR to the run folder}"
export DAL_REPO="$RUN_DIR/repo" VCL_HPC_DIR="$RUN_DIR"
export S3D_WORK="${S3D_WORK:-$RUN_DIR/s3d}" DEME_WORK="${DEME_WORK:-$RUN_DIR/deme}"
GPUNAME=$(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null | head -1 | tr -cd 'A-Za-z0-9')
export GPUNAME="${GPUNAME:-cpu}"
export DEME_JIT_CACHE_DIR="$RUN_DIR/cache/jit_$GPUNAME"
export CUDA_CACHE_PATH="$RUN_DIR/cache/cuda_$GPUNAME" MPLCONFIGDIR="$RUN_DIR/cache/mpl" XDG_CACHE_HOME="$RUN_DIR/cache/xdg"
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$DEME_JIT_CACHE_DIR" "$CUDA_CACHE_PATH" "$MPLCONFIGDIR" "$XDG_CACHE_HOME" "$S3D_WORK" "$DEME_WORK"
source "$DAL_REPO/desktop-lpbf/analysis/powder/deposit/gpu/orc/env.sh"
activate
