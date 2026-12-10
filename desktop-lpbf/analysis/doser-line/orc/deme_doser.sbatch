#!/bin/bash
# One DEM-Engine case of the doser line (issue #347) on one GPU. orc_doser.sh submit sets CASE, OUT and ARGS.
#SBATCH --job-name=dal-doserline
#SBATCH --time=12:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --gpus=l40s:1
#SBATCH --output=logs/%x_%j.out

set -o pipefail
: "${CASE:?}" "${OUT:?}" "${HERE:?}"
echo "job $SLURM_JOB_ID on $(hostname): $CASE -> $OUT $ARGS"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader | head -1
module purge
module load miniforge3
eval "$(conda shell.bash hook)"
conda activate "${DEME_ENV:-dal-deme}" || { echo "no environment: bash orc_doser.sh setup"; exit 1; }
mkdir -p "$OUT"
# shellcheck disable=SC2086
python "$HERE/deme_doser.py" "$CASE" --out "$OUT" $ARGS
