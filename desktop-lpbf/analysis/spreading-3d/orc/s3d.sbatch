#!/bin/bash
# One GPU, several s3d.py cases at once (they are small: the GPU is mostly idle with one). CASES_FILE lists one case
# per line ("name --key value ..."); SLURM_ARRAY_TASK_ID picks a block of PER_GPU lines.
#SBATCH --job-name=s3d
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --output=logs/%x_%A_%a.out
set -o pipefail
: "${CASES_FILE:?}" "${RUN_DIR:?}"
PER_GPU="${PER_GPU:-4}"
export VCL_HPC_DIR=$HOME/dal_hpc DAL_REPO=$RUN_DIR/repo
export DEME_JIT_CACHE_DIR="${DEME_JIT_CACHE_DIR:-$RUN_DIR/jit_cache_$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1 | tr -cd 'A-Za-z0-9')}"
export S3D_WORK="${S3D_WORK:-$RUN_DIR/s3d}"
mkdir -p "$DEME_JIT_CACHE_DIR" "$S3D_WORK"
source "$RUN_DIR/repo/desktop-lpbf/analysis/powder/deposit/gpu/orc/env.sh"
activate
cd "$RUN_DIR/repo/desktop-lpbf/analysis/spreading-3d"
echo "job ${SLURM_JOB_ID} task ${SLURM_ARRAY_TASK_ID:-0} on $(hostname): $(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader)"
echo "repo $(git -C "$RUN_DIR/repo" rev-parse --short HEAD 2>/dev/null)"
ulimit -c 0
if [ "${MPS:-0}" = "1" ] && command -v nvidia-cuda-mps-control >/dev/null; then
    # several processes on one GPU: without MPS they time-slice and each runs several times slower (12 Dec note)
    export CUDA_MPS_PIPE_DIRECTORY=$TMPDIR/mps_pipe_$SLURM_JOB_ID CUDA_MPS_LOG_DIRECTORY=$TMPDIR/mps_log_$SLURM_JOB_ID
    mkdir -p $CUDA_MPS_PIPE_DIRECTORY $CUDA_MPS_LOG_DIRECTORY
    nvidia-cuda-mps-control -d && echo "MPS daemon started"
    trap 'echo quit | nvidia-cuda-mps-control' EXIT
fi
i0=$(( ${SLURM_ARRAY_TASK_ID:-0} * PER_GPU ))
pids=()
for j in $(seq 0 $((PER_GPU - 1))); do
    line=$(sed -n "$((i0 + j + 1))p" "$CASES_FILE")
    [ -z "$line" ] && continue
    name=${line%% *}; args=${line#"$name"}
    [ "$args" = "$line" ] && args=""
    mkdir -p "$S3D_WORK/$name"
    if [ -f "$S3D_WORK/$name/wall.json" ]; then echo "skip $name (done)"; continue; fi
    ( python s3d.py run --case "$name" $args > "$S3D_WORK/$name/run.log" 2>&1; echo "$name exit $?" ) &
    pids+=($!)
    sleep 2
done
for p in "${pids[@]}"; do wait $p; done
echo "all done"
