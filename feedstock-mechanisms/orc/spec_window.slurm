#!/bin/bash
# Spec-window Scheil sweep (issue 456): 3 alloys x 500 Latin-hypercube compositions, 10 chunks each.
# Submit from the run folder:  sbatch --export=ALL,RUN_DIR=$PWD repo/feedstock-mechanisms/orc/spec_window.slurm
#SBATCH --job-name=fm-spec-window
#SBATCH --array=0-29
#SBATCH --time=01:15:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --output=logs/%x_%A_%a.out
set -euo pipefail
ALLOYS=(al4047 al6063 nab)
N=500
CHUNK=50
alloy=${ALLOYS[$((SLURM_ARRAY_TASK_ID / 10))]}
start=$(( (SLURM_ARRAY_TASK_ID % 10) * CHUNK ))
stop=$(( start + CHUNK ))
export FM_TDB_CACHE="$HOME/dal_hpc/tdb"   # filled once on the login node; compute nodes need no internet
source "$HOME/dal_hpc/envs/fm/bin/activate"
mkdir -p "$RUN_DIR/out"
cd "$RUN_DIR/repo/feedstock-mechanisms/scripts"
python spec_window_scheil.py run --alloy "$alloy" --n "$N" --start "$start" --stop "$stop" --out "$RUN_DIR/out"
