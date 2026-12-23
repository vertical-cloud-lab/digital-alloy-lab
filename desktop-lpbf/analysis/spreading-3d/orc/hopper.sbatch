#!/bin/bash
# One real-size hopper slice per array task (#346's hopper_deme.py; issue 502's vibration sweep). CASES_FILE: one
# hopper_deme case name per line. Results in $DEME_WORK/hopper/<case>/ (on scratch), then hopper_deme.py post.
#   RUN_DIR=... CASES_FILE=... sbatch -p m13l,m9g --gpus=1 --array=0-N --time=08:00:00 --output=$RUN_DIR/logs/%x_%A_%a.out hopper.sbatch
#SBATCH --job-name=s3d-hop
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
set -o pipefail
: "${CASES_FILE:?}" "${RUN_DIR:?}"
source "$RUN_DIR/repo/desktop-lpbf/analysis/spreading-3d/orc/env_s3d.sh"
CASE=$(sed -n "$(( ${SLURM_ARRAY_TASK_ID:-0} + 1 ))p" "$CASES_FILE")
echo "job $SLURM_JOB_ID task ${SLURM_ARRAY_TASK_ID:-0} case $CASE on $(hostname -s): $(nvidia-smi --query-gpu=name,driver_version --format=csv,noheader); start $(date -u +%FT%TZ)"
[ -z "$CASE" ] && exit 0
ulimit -c 0
cd "$GPU_DIR"
D="$DEME_WORK/hopper/$CASE"
if [ "${SLURM_RESTART_COUNT:-0}" -gt 0 ] && [ -e "$D" ]; then    # requeued after a preemption (gstandby): keep the stopped run
    k=1; while [ -e "$D.partial$k" ]; do k=$((k + 1)); done
    mv "$D" "$D.partial$k" && echo "requeued (restart ${SLURM_RESTART_COUNT}): kept the stopped run as $CASE.partial$k"
fi
/usr/bin/time -f "%e s wall, %M kB max RSS" python hopper_deme.py run --case "$CASE" --no-refill
rc=$?
python hopper_deme.py post --case "$CASE"
echo "run exit $rc, post exit $?, end $(date -u +%FT%TZ)"
