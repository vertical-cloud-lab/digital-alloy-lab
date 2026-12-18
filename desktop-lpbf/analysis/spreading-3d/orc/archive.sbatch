#!/bin/bash
# Provenance records and bundles for issue 502's run folder (archive.py), on a CPU node.
#   RUN_DIR=... TAG=b1 sbatch -p m12 --constraint=zen3 --output=$RUN_DIR/logs/%x_%j.out archive.sbatch
# TAG names the batch (b1, b2, ...): each tag bundles the stopped cases and hopper runs no earlier tag holds, plus
# all the records. ARGS adds archive.py options (for example --groups records, or --scan to only list what it scrubs).
#SBATCH --job-name=s3d-archive
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=04:00:00
set -euo pipefail
: "${RUN_DIR:?}"
echo "job ${SLURM_JOB_ID} on $(hostname -s): start $(date -u +%FT%TZ)"
python3 "$RUN_DIR/repo/desktop-lpbf/analysis/spreading-3d/orc/archive.py" "$RUN_DIR" --bundle --tag "${TAG:-b1}" \
    --threads 8 ${ARGS:-}
echo "end $(date -u +%FT%TZ)"
