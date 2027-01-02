#!/bin/bash
# One command of the refactor's equivalence check (PR 468, 2027-01-02): runs CMD from the run
# folder with the code snapshot CODE on PYTHONPATH, one torch thread, on zen3 like the stored runs.
# Environment: RUN, CODE, CMD, NAME (log name), OUTDIR (relative output folder, for the log).
#SBATCH --job-name=dal468-refac
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=05:00:00
set -uo pipefail
ulimit -c 0
cd "$RUN"
source "$RUN/venv/bin/activate"
export PYTHONPATH="$CODE" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=0
mkdir -p "$RUN/$OUTDIR/logs"
LOG="$RUN/$OUTDIR/logs/$NAME.log"
echo "== $(date -u +%Y-%m-%dT%H:%M:%SZ) job ${SLURM_JOB_ID:-} node-cpu $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2) code $(cat $CODE/COMMIT)" >> "$LOG"
echo "== $CMD" >> "$LOG"
/usr/bin/time -v $CMD >> "$LOG" 2>&1
code=$?
sed -i -e "s#$HOME#~#g" -e "s#\b$USER\b#<user>#g" -e "s#\b$(id -u)\b#<uid>#g" "$LOG"
echo "== $(date -u +%Y-%m-%dT%H:%M:%SZ) exit $code" >> "$LOG"
