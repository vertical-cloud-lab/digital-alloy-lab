#!/bin/bash
# One hopper slice at real particle size (hopper_deme.py) on one L40S. submit_all.sh passes CASE (a hopper_dem.py
# case, overrides allowed: t3_12V__W=2e-3) and, for a quick check, SMOKE=1. Prep (motion table, fill) runs here too
# if the case has none yet; EXTRA adds run options (--no-refill). Results: $DEME_WORK/hopper/<case>/.
#SBATCH --job-name=dal-hopper
#SBATCH --time=24:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --gpus=l40s:1
#SBATCH --output=logs/%x_%j.out

set -eo pipefail
: "${CASE:?submit_all.sh sets CASE}" "${ORC_HERE:?submit_all.sh sets ORC_HERE}"
source "$ORC_HERE/env.sh"
activate
echo "job $SLURM_JOB_ID, case $CASE, $(nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader)"
echo "repo $(git -C "$REPO" rev-parse --short HEAD), deme $(python -c 'import deme; print(deme.__version__)')"
ulimit -c 0                                     # no core files on a DEME abort
python "$GPU_DIR/hopper_deme.py" run --case "$CASE" ${SMOKE:+--smoke} ${EXTRA:-}     # EXTRA: e.g. --no-refill
