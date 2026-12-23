#!/bin/bash
# s3d.py cases on one GPU. CASES_FILE lists one case per line ("name --key value ..."); array task i runs lines
# i*PER_GPU+1 .. (i+1)*PER_GPU at once (MPS=1 shares the GPU through CUDA MPS). A case with wall.json is skipped; a
# case folder with a run.log but no wall.json (a run that stopped, e.g. a gstandby job preempted and requeued) is moved
# to <case>.partial<k> first, so a restart never overwrites it. The gpu QOS caps a user at 20 nodes; the preemptible
# gstandby QOS has no cap: add --qos=gstandby --requeue to sbatch to use it.
#   RUN_DIR=... CASES_FILE=... sbatch -p m13l,m9g --gpus=1 --array=0-N --time=... --output=$RUN_DIR/logs/%x_%A_%a.out s3d.sbatch
#SBATCH --job-name=s3d
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=6
#SBATCH --mem=24G
set -o pipefail
: "${CASES_FILE:?}" "${RUN_DIR:?}"
PER_GPU="${PER_GPU:-1}"
source "$RUN_DIR/repo/desktop-lpbf/analysis/spreading-3d/orc/env_s3d.sh"
cd "$RUN_DIR/repo/desktop-lpbf/analysis/spreading-3d"
echo "job ${SLURM_JOB_ID} task ${SLURM_ARRAY_TASK_ID:-0} on $(hostname -s): $(nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader); start $(date -u +%FT%TZ)"
echo "repo $(git -C "$RUN_DIR/repo" rev-parse --short HEAD 2>/dev/null) (+ files copied from the runner: see repo_overlay.txt in the run folder)"
ulimit -c 0
if [ "${MPS:-0}" = "1" ] && [ "$PER_GPU" -gt 1 ] && command -v nvidia-cuda-mps-control >/dev/null; then
    export CUDA_MPS_PIPE_DIRECTORY=${TMPDIR:-/tmp}/mps_pipe_$SLURM_JOB_ID CUDA_MPS_LOG_DIRECTORY=${TMPDIR:-/tmp}/mps_log_$SLURM_JOB_ID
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
    if [ -f "$S3D_WORK/$name/wall.json" ]; then echo "skip $name (done)"; continue; fi
    if [ -f "$S3D_WORK/$name/run.log" ]; then      # a run that stopped (preempted and requeued, or relaunched): keep it
        k=1; while [ -e "$S3D_WORK/$name.partial$k" ]; do k=$((k + 1)); done
        mv "$S3D_WORK/$name" "$S3D_WORK/$name.partial$k" && echo "kept the stopped run of $name as $name.partial$k"
    fi
    mkdir -p "$S3D_WORK/$name"
    ( /usr/bin/time -f "$name: %e s wall, %M kB max RSS" python s3d.py run --case "$name" $args > "$S3D_WORK/$name/run.log" 2>&1; rc=$?; echo "$name exit $rc"; tail -2 "$S3D_WORK/$name/run.log" ) &
    pids+=($!)
    sleep 1
done
for p in "${pids[@]}"; do wait $p; done
echo "all done $(date -u +%FT%TZ)"
