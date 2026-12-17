#!/bin/bash
# post.py on finished (or partly finished) s3d.py cases, on CPU nodes. CASES_FILE: one case name per line (only the
# first word is used); array task i takes lines i*PER_TASK+1 .. (i+1)*PER_TASK. Writes <case>/post.json.
#   RUN_DIR=... CASES_FILE=... sbatch -p m12 --constraint=zen3 --array=0-N --time=01:00:00 --output=$RUN_DIR/logs/%x_%A_%a.out post.sbatch
#SBATCH --job-name=s3d-post
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
set -o pipefail
: "${CASES_FILE:?}" "${RUN_DIR:?}"
PER_TASK="${PER_TASK:-4}"
source "$RUN_DIR/repo/desktop-lpbf/analysis/spreading-3d/orc/env_s3d.sh"
cd "$RUN_DIR/repo/desktop-lpbf/analysis/spreading-3d"
i0=$(( ${SLURM_ARRAY_TASK_ID:-0} * PER_TASK ))
for j in $(seq 1 "$PER_TASK"); do
    name=$(sed -n "$((i0 + j))p" "$CASES_FILE" | awk '{print $1}')
    [ -z "$name" ] && continue
    [ -d "$S3D_WORK/$name" ] || { echo "$name: no folder"; continue; }
    python post.py ${POST_ARGS:-} "$S3D_WORK/$name"
done
