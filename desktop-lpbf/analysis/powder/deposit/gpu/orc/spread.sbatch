#!/bin/bash
# One spreading stroke at real particle size (spread_deme.py) on one L40S, then spread_dem.post on it. submit_all.sh
# passes CASE (a spread_dem.py case) and WIDTH (m; 0.0004 the LAMMPS strip, 0.112 the whole FT-1T3 plate).
# Results: $DEME_WORK/spread/deme_<case>[_w<mm>]/ and its spread_deme_*.json in the repo's out/powder/deposit.
#SBATCH --job-name=dal-spread
#SBATCH --time=08:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=64G
#SBATCH --gpus=l40s:1
#SBATCH --output=logs/%x_%j.out

set -eo pipefail
: "${CASE:?submit_all.sh sets CASE}" "${ORC_HERE:?submit_all.sh sets ORC_HERE}"
source "$ORC_HERE/env.sh"
activate
echo "job $SLURM_JOB_ID, case $CASE, width ${WIDTH:-0.0004} m, $(nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader)"
echo "repo $(git -C "$REPO" rev-parse --short HEAD), deme $(python -c 'import deme; print(deme.__version__)')"
ulimit -c 0
python "$GPU_DIR/spread_deme.py" run --case "$CASE" --width "${WIDTH:-0.0004}" --parts "${PARTS:-1}" --part "${PART:-0}"
