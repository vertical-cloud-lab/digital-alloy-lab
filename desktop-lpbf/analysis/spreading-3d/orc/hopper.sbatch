#!/bin/bash
# One real-size hopper slice per array task (#346's hopper_deme.py, issue 502's vibration sweep). CASES_FILE: one
# hopper_deme case name per line; results in $DEME_WORK/hopper/<case>/, then hopper_deme.py post.
#SBATCH --job-name=s3d-hop
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --output=logs/%x_%A_%a.out
set -o pipefail
: "${CASES_FILE:?}" "${RUN_DIR:?}"
export VCL_HPC_DIR=$HOME/dal_hpc DAL_REPO=$RUN_DIR/repo DEME_WORK=$RUN_DIR/deme
GPUNAME=$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1 | tr -cd 'A-Za-z0-9')
export DEME_JIT_CACHE_DIR="$RUN_DIR/jit_cache_hop_$GPUNAME"
[ -d "$DEME_JIT_CACHE_DIR" ] || { [ "$GPUNAME" = "TeslaP100PCIE16GB" ] && cp -a "$RUN_DIR/jit_cache" "$DEME_JIT_CACHE_DIR" || mkdir -p "$DEME_JIT_CACHE_DIR"; }
source "$RUN_DIR/repo/desktop-lpbf/analysis/powder/deposit/gpu/orc/env.sh"
activate
CASE=$(sed -n "$(( ${SLURM_ARRAY_TASK_ID:-0} + 1 ))p" "$CASES_FILE")
echo "job $SLURM_JOB_ID task ${SLURM_ARRAY_TASK_ID:-0} case $CASE on $(hostname): $(nvidia-smi --query-gpu=name --format=csv,noheader)"
[ -z "$CASE" ] && exit 0
ulimit -c 0
cd "$GPU_DIR"
python hopper_deme.py run --case "$CASE" --no-refill && python hopper_deme.py post --case "$CASE"
echo "exit $?"
